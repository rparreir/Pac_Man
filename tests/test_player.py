"""Unit tests for pacman.engine.player."""

import pytest

from pacman.engine.maze import Direction, MazeData
from pacman.engine.player import Player


def _cross_maze() -> MazeData:
    """Return a 3x3 cross-corridor maze with solid corners."""
    grid = (
        (15, 11, 15),
        (13, 0, 7),
        (15, 14, 15),
    )
    return MazeData(width=3, height=3, seed=1, grid=grid)


def test_player_fps_independent_100ms_steps_and_wall_stop() -> None:
    maze = _cross_maze()
    p_60fps = Player(spawn=(1, 1), lives=3, step_interval=0.10)
    p_low = Player(spawn=(1, 1), lives=3, step_interval=0.10)

    p_60fps.set_desired_direction(Direction.EAST)
    p_low.set_desired_direction(Direction.EAST)

    # 0.10s split in small frames vs 1 step
    for _ in range(5):
        p_60fps.update(0.02, maze, set(), set(), 10, 50)
    p_low.update(0.10, maze, set(), set(), 10, 50)

    assert p_60fps.cell == (2, 1)
    assert p_low.cell == (2, 1)
    assert p_low.prev_cell == (1, 1)

    # Large dt must stop cleanly at east wall (2, 1)
    p_low.update(2.0, maze, set(), set(), 10, 50)
    assert p_low.cell == (2, 1)
    assert p_low.direction is None


def test_two_direction_vars_turn_when_opening_arrives() -> None:
    # 4-cell horizontal corridor with a north branch at (2, 1)
    grid = (
        (15, 15, 11, 15),
        (9, 5, 4, 7),
        (15, 15, 15, 15),
    )
    maze = MazeData(width=4, height=3, seed=1, grid=grid)
    player = Player(spawn=(0, 1), step_interval=0.10)

    player.set_desired_direction(Direction.EAST)
    player.update(0.10, maze, set(), set(), 10, 50)  # moves to (1, 1)
    assert player.cell == (1, 1)

    # Request NORTH while still blocked at (1, 1): keeps going EAST
    player.set_desired_direction(Direction.NORTH)
    player.update(0.10, maze, set(), set(), 10, 50)  # steps to (2, 1)
    assert player.cell == (2, 1)

    # At (2, 1), NORTH is open -> turns NORTH to (2, 0)
    player.update(0.10, maze, set(), set(), 10, 50)
    assert player.cell == (2, 0)
    assert player.direction == Direction.NORTH
    assert player.desired_direction is None


def test_eating_pacgums_super_pacgums_and_scoring() -> None:
    maze = _cross_maze()
    pacgums = {(2, 1)}
    super_pacgums = {(1, 0)}
    player = Player(spawn=(1, 1), step_interval=0.10)

    player.set_desired_direction(Direction.EAST)
    res1 = player.update(0.10, maze, pacgums, super_pacgums, 10, 50)
    assert res1.moved is True
    assert res1.ate_pacgum is True
    assert res1.ate_super_pacgum is False
    assert res1.points_gained == 10
    assert player.score == 10
    assert not pacgums

    player.set_desired_direction(Direction.WEST)
    player.update(0.10, maze, pacgums, super_pacgums, 10, 50)  # back to (1, 1)
    player.set_desired_direction(Direction.NORTH)
    res2 = player.update(0.10, maze, pacgums, super_pacgums, 10, 50)  # (1, 0)

    assert res2.ate_super_pacgum is True
    assert res2.points_gained == 50
    assert player.score == 60
    assert not super_pacgums


def test_lives_respawn_and_speed_multiplier() -> None:
    maze = _cross_maze()
    player = Player(spawn=(1, 1), lives=3, step_interval=0.10)
    player.set_speed_multiplier(2.0)  # 50ms per step
    player.set_desired_direction(Direction.EAST)
    player.update(0.05, maze, set(), set(), 10, 50)
    assert player.cell == (2, 1)

    assert player.lose_life() is True
    assert player.lives == 2
    assert player.cell == (1, 1)
    assert player.prev_cell == (1, 1)
    assert player.direction is None

    assert player.lose_life() is True
    assert player.lose_life() is False
    assert player.lives == 0
    assert player.is_alive is False


def test_invalid_init_params() -> None:
    with pytest.raises(ValueError):
        Player(spawn=(0, 0), lives=0)
    with pytest.raises(ValueError):
        Player(spawn=(0, 0), step_interval=0.0)


def test_player_keeps_facing_direction_when_stopped_at_wall() -> None:
    maze = _cross_maze()
    player = Player(spawn=(1, 1), step_interval=0.10)
    player.set_desired_direction(Direction.NORTH)

    # Move para (1, 0) e depois tenta continuar contra a parede norte
    player.update(0.20, maze, set(), set(), 10, 50)
    assert player.cell == (1, 0)
    assert player.direction is None
    assert player.facing == Direction.NORTH
