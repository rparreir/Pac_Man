"""Unit tests for pacman.engine.game (level progression, timer, pause)."""

import pytest

from pacman.engine.game import GameEngine, GameStatus
from pacman.engine.ghosts import GhostMode
from pacman.engine.maze import Direction
from pacman.engine.parse import GameConfig, LevelConfig


def _make_config(
    num_levels: int = 10,
    max_time: int = 90,
    lives: int = 3,
) -> GameConfig:
    levels = tuple(LevelConfig(width=15, height=11) for _ in range(num_levels))
    return GameConfig(
        highscore_filename="highscores.json",
        levels=levels,
        lives=lives,
        pacgum=42,
        points_per_pacgum=10,
        points_per_super_pacgum=50,
        points_per_ghost=200,
        seed=42,
        level_max_time=max_time,
    )


def test_timeout_loses_life_resets_timer_then_game_over() -> None:
    engine = GameEngine(_make_config(max_time=10, lives=2))
    state = engine.get_state()

    assert state.status == GameStatus.RUNNING
    assert state.level_number == 1
    assert state.total_levels == 10
    assert state.lives == 2
    assert state.time_remaining == 10.0

    # First timeout: loses 1 life, resets timer and spawns, keeps running
    state = engine.update(10.5)
    assert state.lives == 1
    assert state.time_remaining == 10.0
    assert state.status == GameStatus.RUNNING
    assert state.player_cell == engine._layout.player_spawn

    # Second timeout (last life lost): GAME_OVER
    state = engine.update(10.5)
    assert state.lives == 0
    assert state.time_remaining == 0.0
    assert state.status == GameStatus.GAME_OVER


def test_pause_and_resume_freeze_timer_and_entities() -> None:
    engine = GameEngine(_make_config(max_time=30))
    engine.move(Direction.EAST)
    engine.pause()

    paused_state = engine.update(5.0)
    assert paused_state.status == GameStatus.PAUSED
    assert paused_state.time_remaining == 30.0

    engine.resume()
    resumed_state = engine.update(1.0)
    assert resumed_state.status == GameStatus.RUNNING
    assert resumed_state.time_remaining == pytest.approx(29.0)


def test_level_won_freezes_until_next_level_and_preserves_stats() -> None:
    engine = GameEngine(_make_config(num_levels=10, max_time=60, lives=3))

    engine._player.lives = 2
    engine._player.add_score(350)
    engine._pacgums.clear()
    engine._super_pacgums.clear()

    won_state = engine.update(0.05)
    assert won_state.status == GameStatus.LEVEL_WON
    assert won_state.level_number == 1

    # While LEVEL_WON, update and pause do nothing
    frozen_state = engine.update(5.0)
    assert frozen_state.status == GameStatus.LEVEL_WON
    assert frozen_state.time_remaining == won_state.time_remaining

    # UI calls next_level() when player presses SPACE
    engine.next_level()
    next_state = engine.get_state()
    assert next_state.status == GameStatus.RUNNING
    assert next_state.level_number == 2
    assert next_state.score == 350
    assert next_state.lives == 2
    assert next_state.time_remaining == 60.0


def test_completing_all_10_levels_triggers_victory() -> None:
    engine = GameEngine(_make_config(num_levels=10))
    for expected_lvl in range(1, 10):
        engine._pacgums.clear()
        engine._super_pacgums.clear()
        state = engine.update(0.01)
        assert state.status == GameStatus.LEVEL_WON
        engine.next_level()
        assert engine.get_state().level_number == expected_lvl + 1

    engine._pacgums.clear()
    engine._super_pacgums.clear()
    final_state = engine.update(0.01)
    assert final_state.status == GameStatus.VICTORY


def test_ghost_collision_edible_vs_lethal() -> None:
    engine = GameEngine(_make_config(lives=2))
    ghost = engine._ghosts[0]

    ghost.make_edible(5.0)
    ghost.x, ghost.y = engine._player.cell
    ghost.prev_x, ghost.prev_y = engine._player.cell
    engine._resolve_ghost_collisions()

    assert ghost.mode == GhostMode.EATEN
    assert engine.get_state().score == 200
    assert engine.get_state().lives == 2

    ghost.mode = GhostMode.CHASE
    ghost.x, ghost.y = engine._player.cell
    ghost.prev_x, ghost.prev_y = engine._player.cell
    engine._resolve_ghost_collisions()
    assert engine.get_state().lives == 1
    assert engine.get_state().status == GameStatus.RUNNING

    ghost.x, ghost.y = engine._player.cell
    ghost.prev_x, ghost.prev_y = engine._player.cell
    engine._resolve_ghost_collisions()
    assert engine.get_state().lives == 0
    assert engine.get_state().status == GameStatus.GAME_OVER
