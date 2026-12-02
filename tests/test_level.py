"""Unit tests for pacman.engine.level."""

import pytest

from pacman.engine.constants import GHOST_COUNT, WALL_SOLID
from pacman.engine.level import (
    LevelBuildError,
    build_level,
    build_level_from_maze,
)
from pacman.engine.maze import MazeData
from pacman.engine.parse import GameConfig, LevelConfig


def _make_config(pacgum: int = 42, seed: int = 42) -> GameConfig:
    levels = tuple(LevelConfig(width=21, height=15) for _ in range(10))
    return GameConfig(
        highscore_filename="highscores.json",
        levels=levels,
        lives=3,
        pacgum=pacgum,
        points_per_pacgum=10,
        points_per_super_pacgum=50,
        points_per_ghost=200,
        seed=seed,
        level_max_time=90,
    )


def test_build_level_real_maze_layout() -> None:
    config = _make_config(pacgum=42, seed=42)
    layout = build_level(config, level_index=0)

    assert layout.level_index == 0
    assert len(layout.ghost_spawns) == GHOST_COUNT
    assert len(layout.super_pacgums) == GHOST_COUNT
    assert set(layout.ghost_spawns) == layout.super_pacgums
    assert not layout.maze.is_solid(*layout.player_spawn)
    assert layout.player_spawn not in layout.super_pacgums
    assert layout.player_spawn not in layout.pacgums
    assert layout.pacgums.isdisjoint(layout.super_pacgums)
    assert len(layout.pacgums) == 42


def test_build_level_fills_all_available_corridors_when_high_limit() -> None:
    config = _make_config(pacgum=800, seed=42)
    layout = build_level(config, level_index=0)

    corridors = set(layout.maze.corridor_cells())
    expected_max = corridors - layout.super_pacgums - {layout.player_spawn}
    assert layout.pacgums == expected_max


def test_level_1_deterministic_pacgums() -> None:
    config = _make_config(pacgum=42, seed=42)
    a = build_level(config, level_index=0)
    b = build_level(config, level_index=0)

    assert a.player_spawn == b.player_spawn
    assert a.ghost_spawns == b.ghost_spawns
    assert a.pacgums == b.pacgums


def test_player_spawn_avoids_solid_center_and_isolated_pocket() -> None:
    # 5x5 open grid, except center (2, 2) is solid '42' and (1, 2) is trapped
    grid = (
        (9, 1, 1, 1, 3),
        (8, 0, 0, 0, 2),
        (8, 15, 15, 0, 2),
        (8, 0, 0, 0, 2),
        (12, 4, 4, 4, 6),
    )
    maze = MazeData(width=5, height=5, seed=1, grid=grid)
    layout = build_level_from_maze(maze, level_index=0, pacgum_limit=100)

    assert layout.maze.grid[2][2] == WALL_SOLID
    assert not layout.maze.is_solid(*layout.player_spawn)
    assert layout.player_spawn != (1, 2)
    assert layout.player_spawn in {(3, 2), (2, 1), (2, 3)}
    assert (1, 2) not in layout.pacgums


def test_invalid_level_index_and_limits() -> None:
    config = _make_config()
    with pytest.raises(LevelBuildError):
        build_level(config, level_index=-1)
    with pytest.raises(LevelBuildError):
        build_level(config, level_index=len(config.levels))

    tiny = MazeData(width=2, height=2, seed=1, grid=((9, 3), (12, 6)))
    with pytest.raises(LevelBuildError):
        build_level_from_maze(tiny, level_index=0, pacgum_limit=10)


def test_tall_maze_corners_use_height_not_width() -> None:
    tall_levels = tuple(LevelConfig(width=14, height=30) for _ in range(10))
    config = GameConfig(
        highscore_filename="highscores.json",
        levels=tall_levels,
        lives=3,
        pacgum=42,
        points_per_pacgum=10,
        points_per_super_pacgum=50,
        points_per_ghost=200,
        seed=42,
        level_max_time=90,
    )
    layout = build_level(config, level_index=0)

    expected_corners = {(0, 0), (13, 0), (0, 29), (13, 29)}
    assert set(layout.ghost_spawns) == expected_corners
    assert layout.super_pacgums == frozenset(expected_corners)
