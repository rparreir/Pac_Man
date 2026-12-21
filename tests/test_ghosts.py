"""Unit tests for pacman.engine.ghosts (pure Python, no UI dependency)."""

import pytest

from pacman.engine.ghosts import (
    Blinky,
    Clyde,
    Ghost,
    GhostMode,
    Inky,
    Pinky,
    create_ghosts,
    manhattan_distance,
)
from pacman.engine.maze import Direction, MazeData, generate_maze


def _corridor_maze() -> MazeData:
    """Return a 5x1 open horizontal corridor for deterministic AI tests."""
    grid = ((9, 5, 5, 5, 3),)
    return MazeData(width=5, height=1, seed=1, grid=grid)


def _open_box_maze() -> MazeData:
    """Return a 5x5 open grid surrounded by outer walls."""
    grid = (
        (9, 1, 1, 1, 3),
        (8, 0, 0, 0, 2),
        (8, 0, 0, 0, 2),
        (8, 0, 0, 0, 2),
        (12, 4, 4, 4, 6),
    )
    return MazeData(width=5, height=5, seed=1, grid=grid)


def test_manhattan_distance() -> None:
    assert manhattan_distance((2, 3), (5, 7)) == 7
    assert manhattan_distance((0, 0), (0, 0)) == 0


def test_blinky_chase_and_edible_flee() -> None:
    maze = _corridor_maze()
    blinky = Blinky(
        ghost_id=0,
        spawn=(0, 0),
        normal_interval=0.10,
        edible_interval=0.20,
        rng_seed=42,
    )

    # Chases player at (4, 0) -> steps east from (0, 0) to (1, 0)
    blinky.update(0.10, maze, player_cell=(4, 0))
    assert blinky.cell == (1, 0)
    assert blinky.mode == GhostMode.CHASE

    # Becomes edible -> reverses and flees away from (4, 0) back to (0, 0)
    blinky.make_edible(duration=4.0)
    assert blinky.is_edible is True
    blinky.update(0.20, maze, player_cell=(4, 0))
    assert blinky.cell == (0, 0)


def test_pinky_ambushes_ahead_of_player_direction() -> None:
    maze = _open_box_maze()
    pinky = Pinky(ghost_id=1, spawn=(2, 0), normal_interval=0.10, rng_seed=1)

    # Player at (1, 2) heading EAST -> Pinky targets (4, 2) instead of (1, 2)
    # From (2, 0), east (3, 0) is closer to (4, 2) than west (1, 0)
    pinky.update(
        0.10,
        maze,
        player_cell=(1, 2),
        player_direction=Direction.EAST,
    )
    assert pinky.cell in {(3, 0), (2, 1)}
    assert pinky.cell != (1, 0)


def test_clyde_chases_far_and_scatters_when_close() -> None:
    maze = _open_box_maze()
    clyde = Clyde(ghost_id=3, spawn=(4, 4), normal_interval=0.10, rng_seed=1)

    # Place Clyde at (4, 0) with player close at (2, 0) (distance = 2 <= 5)
    clyde.x, clyde.y = 4, 0
    clyde.update(0.10, maze, player_cell=(2, 0))
    # Retreats south toward corner (4, 4) instead of west toward (2, 0)
    assert clyde.cell == (4, 1)


def test_edible_expires_and_eaten_respawns_at_corner() -> None:
    maze = _corridor_maze()
    ghost = Blinky(
        ghost_id=0,
        spawn=(0, 0),
        normal_interval=0.10,
        edible_interval=0.20,
        respawn_duration=5.0,
        rng_seed=1,
    )
    ghost.x = 3
    ghost.make_edible(duration=1.0)
    ghost.mark_eaten()

    assert ghost.is_eaten is True
    assert ghost.cell == (0, 0)
    assert ghost.catch_player((0, 0), (0, 0)) is False

    # Still waiting to respawn at 3.0s
    ghost.update(3.0, maze, player_cell=(4, 0))
    assert ghost.is_eaten is True

    # Respawns at corner back to CHASE after 5.0s
    ghost.update(2.1, maze, player_cell=(4, 0))
    assert ghost.mode == GhostMode.CHASE
    assert ghost.cell == (0, 0)


def test_swap_collision_and_freeze_cheat() -> None:
    maze = _corridor_maze()
    ghost = Ghost(ghost_id=0, spawn=(2, 0), normal_interval=0.10, rng_seed=1)

    # Simulate cell swap: ghost (2,0)->(1,0) while player (1,0)->(2,0)
    ghost.prev_x, ghost.prev_y = 2, 0
    ghost.x, ghost.y = 1, 0
    assert ghost.catch_player(player_cell=(2, 0), player_prev_cell=(1, 0))

    # Frozen cheat stops all movement
    ghost.update(1.0, maze, player_cell=(4, 0), frozen=True)
    assert ghost.cell == (1, 0)


def test_create_ghosts_classes_and_real_maze_navigation() -> None:
    maze = generate_maze(width=21, height=15, seed=42)
    spawns = ((0, 0), (20, 0), (0, 14), (20, 14))
    ghosts = create_ghosts(spawns, seed=42)

    assert isinstance(ghosts[0], Blinky)
    assert isinstance(ghosts[1], Pinky)
    assert isinstance(ghosts[2], Inky)
    assert isinstance(ghosts[3], Clyde)

    for _ in range(50):
        for ghost in ghosts:
            ghost.update(0.14, maze, (10, 7), Direction.EAST)
            assert maze.in_bounds(*ghost.cell)
            assert not maze.is_solid(*ghost.cell)


def test_invalid_ghost_parameters() -> None:
    with pytest.raises(ValueError):
        Ghost(ghost_id=0, spawn=(0, 0), normal_interval=0.0)
    with pytest.raises(ValueError):
        Ghost(ghost_id=0, spawn=(0, 0), edible_interval=-1.0)
    with pytest.raises(ValueError):
        Ghost(ghost_id=0, spawn=(0, 0), respawn_duration=-0.5)


def test_overlaps_player_requires_visual_same_cell() -> None:
    ghost = Blinky(ghost_id=0, spawn=(6, 2), normal_interval=0.10, rng_seed=1)
    ghost.prev_x, ghost.prev_y = 6, 2
    ghost.x, ghost.y = 5, 2

    # Com move_progress = 0.0, visual ainda esta em (6, 2): nao pega em (5, 2)
    assert ghost.overlaps_player((5.0, 2.0)) is False

    # Quando avanca > 55% para dentro da celula (5, 2), sprites colidem
    ghost._move_timer = 0.06
    assert ghost.overlaps_player((5.0, 2.0)) is True
