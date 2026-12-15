"""Unit tests for cheat mode features in pacman.engine.game."""

import pytest

from pacman.engine.constants import CHEAT_SPEED_MULTIPLIER
from pacman.engine.game import CheatType, GameEngine, GameStatus
from pacman.engine.ghosts import GhostMode
from pacman.engine.parse import GameConfig, LevelConfig


def _make_config(
    num_levels: int = 10,
    max_time: int = 30,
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


def test_invincibility_prevents_life_loss_from_ghosts_and_timeout() -> None:
    engine = GameEngine(_make_config(max_time=5, lives=1))
    engine.cheat(CheatType.INVINCIBILITY)
    assert engine.get_state().invincible is True

    # Ghost collision does not kill player
    ghost = engine._ghosts[0]
    ghost.x, ghost.y = engine._player.cell
    ghost.prev_x, ghost.prev_y = engine._player.cell
    engine._resolve_ghost_collisions()
    assert engine.get_state().lives == 1
    assert engine.get_state().status == GameStatus.RUNNING

    # Timeout resets timer instead of taking a life
    state = engine.update(6.0)
    assert state.lives == 1
    assert state.time_remaining == 5.0
    assert state.status == GameStatus.RUNNING

    # Toggle off restores normal vulnerability
    engine.cheat(CheatType.INVINCIBILITY)
    assert engine.get_state().invincible is False


def test_freeze_ghosts_and_edible_ghosts_cheats() -> None:
    engine = GameEngine(_make_config())
    initial_cells = [g.cell for g in engine._ghosts]

    engine.cheat(CheatType.FREEZE_GHOSTS)
    assert engine.get_state().ghosts_frozen is True
    engine.update(2.0)
    assert [g.cell for g in engine._ghosts] == initial_cells

    engine.cheat(CheatType.EDIBLE_GHOSTS)
    assert all(g.mode == GhostMode.EDIBLE for g in engine._ghosts)

    engine.cheat(CheatType.FREEZE_GHOSTS)
    assert engine.get_state().ghosts_frozen is False


def test_extra_life_and_speed_boost_persist_across_levels() -> None:
    engine = GameEngine(_make_config(lives=3))
    engine.cheat(CheatType.EXTRA_LIFE)
    assert engine.get_state().lives == 4

    engine.cheat(CheatType.SPEED_BOOST)
    assert engine.get_state().speed_boost is True
    assert engine._player.speed_multiplier == pytest.approx(
        CHEAT_SPEED_MULTIPLIER
    )

    # Skip to level 2: toggles and extra life must persist
    engine.cheat(CheatType.SKIP_LEVEL)
    assert engine.get_state().status == GameStatus.LEVEL_WON
    engine.next_level()
    state = engine.get_state()
    assert state.level_number == 2
    assert state.lives == 4
    assert state.speed_boost is True
    assert engine._player.speed_multiplier == pytest.approx(
        CHEAT_SPEED_MULTIPLIER
    )


def test_skip_level_reaches_victory_and_new_game_resets_cheats() -> None:
    engine = GameEngine(_make_config(num_levels=10))
    engine.cheat(CheatType.INVINCIBILITY)
    engine.cheat(CheatType.FREEZE_GHOSTS)
    engine.cheat(CheatType.SPEED_BOOST)

    for _ in range(9):
        engine.cheat(CheatType.SKIP_LEVEL)
        assert engine.get_state().status == GameStatus.LEVEL_WON
        engine.cheat(CheatType.SKIP_LEVEL)

    # Level 10 skip leads straight to VICTORY
    engine.cheat(CheatType.SKIP_LEVEL)
    assert engine.get_state().status == GameStatus.VICTORY

    # Cheats ignored once finished
    engine.cheat(CheatType.EXTRA_LIFE)
    assert engine.get_state().lives == 3

    # start_new_game resets all cheats cleanly
    engine.start_new_game()
    reset_state = engine.get_state()
    assert reset_state.status == GameStatus.RUNNING
    assert reset_state.invincible is False
    assert reset_state.ghosts_frozen is False
    assert reset_state.speed_boost is False
    assert engine._player.speed_multiplier == 1.0
