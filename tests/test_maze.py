"""Unit tests for pacman.engine.maze."""

import pytest

from pacman.engine.constants import WALL_SOLID
from pacman.engine.maze import (
    Direction,
    MazeAdapterError,
    generate_level_maze,
    generate_maze,
)
from pacman.engine.parse import LevelConfig


def test_generate_maze_real_package_and_42_present() -> None:
    maze = generate_maze(width=21, height=15, seed=42)

    assert maze.width == 21
    assert maze.height == 15
    assert maze.seed == 42
    assert len(maze.grid) == 15
    assert all(len(row) == 21 for row in maze.grid)
    assert any(cell == WALL_SOLID for row in maze.grid for cell in row)
    assert len(maze.corridor_cells()) > 0


def test_level_seed_policy_fixed_then_random() -> None:
    lvl = LevelConfig(width=21, height=15)

    lvl1_a = generate_level_maze(lvl, level_index=0, base_seed=42)
    lvl1_b = generate_level_maze(lvl, level_index=0, base_seed=42)
    lvl2 = generate_level_maze(lvl, level_index=1, base_seed=42)

    assert lvl1_a.seed == 42
    assert lvl1_a.grid == lvl1_b.grid
    assert lvl2.seed == 0


def test_movement_and_wall_queries_consistent() -> None:
    maze = generate_maze(width=15, height=11, seed=42)

    assert maze.has_wall(0, 0, Direction.NORTH)
    assert maze.has_wall(0, 0, Direction.WEST)
    assert not maze.can_move(0, 0, Direction.NORTH)
    assert not maze.can_move(-1, 0, Direction.EAST)
    assert maze.is_solid(-1, -1)

    for x, y in maze.corridor_cells():
        for direction in Direction:
            if maze.can_move(x, y, direction):
                assert not maze.has_wall(x, y, direction)


def test_invalid_dimensions_and_level_index() -> None:
    with pytest.raises(MazeAdapterError):
        generate_maze(width=1, height=10, seed=42)

    with pytest.raises(MazeAdapterError):
        generate_level_maze(LevelConfig(), level_index=-1, base_seed=42)


def test_generator_exception_wrapped_cleanly() -> None:
    def broken_factory(**_kwargs: object) -> object:
        raise RuntimeError("generator exploded")

    with pytest.raises(MazeAdapterError, match="Maze generator failed"):
        generate_maze(15, 11, seed=42, generator_factory=broken_factory)


@pytest.mark.parametrize(
    "bad_grid",
    [
        None,
        [[0, 0]],
        [[0, 0], [0]],
        [[0, True], [0, 0]],
        [[0, 99], [0, 0]],
        [[15, 15], [15, 15]],
    ],
)
def test_invalid_generator_output_rejected(bad_grid: object) -> None:
    class FakeGen:
        def __init__(self, **_kwargs: object) -> None:
            self.maze = bad_grid

    with pytest.raises(MazeAdapterError):
        generate_maze(2, 2, seed=1, generator_factory=FakeGen)
