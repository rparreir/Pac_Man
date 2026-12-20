from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

from .constants import (
    CHEAT_SPEED_MULTIPLIER,
    DEFAULT_EDIBLE_DURATION,
)
from .ghosts import Ghost, GhostMode, create_ghosts
from .level import LevelLayout, build_level
from .maze import Direction, MazeData
from .parse import GameConfig
from .player import Player


class GameStatus(Enum):
    """Life circle of a pac-man match"""
    RUNNING = "running"
    PAUSED = "paused"
    LEVEL_WON = "level_won"
    VICTORY = "victory"
    GAME_OVER = "game_over"


class CheatType(Enum):
    """Cheat actions and toggles available for peer evaluation."""

    INVINCIBILITY = "invincibility"
    SKIP_LEVEL = "skip_level"
    FREEZE_GHOSTS = "freeze_ghosts"
    EXTRA_LIFE = "extra_life"
    SPEED_BOOST = "speed_boost"
    EDIBLE_GHOSTS = "edible_ghosts"


@dataclass(frozen=True)
class GhostSnapshot:
    """Ghost Snapshot status.

    Attributtes:
        ghost_id: integer %id ghost (Blinky, Pinky, Inki, Clyde)
        cell: The current '(x, y)' maze cell.
        prev_cell Previous '(x, y)' maze cell.
        move_progress: Normalized progress (0.0..1.0) toward the next step.
        direcition: Directions mapped to maze wall bitmask flags
        mode: Behavior state of the ghosts.
        edible_timer: Edible time for the ghosts."""
    ghost_id: int
    cell: tuple[int, int]
    prev_cell: tuple[int, int]
    move_progress: float
    direction: Direction | None
    mode: GhostMode
    edible_timer: float


@dataclass(frozen=True)
class GameState:
    """full frame snapshot exposed by GameEngine to the UI.

    Attributes:
        level_index: Zero-based active level index.
        level_number: One-based level number for HUD display.
        total_levels: Total number of levels in the match.
        maze: Active MazeData grid.
        pacgums: Remaining regular pacgum coordinates.
        super_pacgums: Remaining super-pacgum coordinates.
        player_cell: Current integer (x, y) cell of the player.
        player_prev_cell: Previous integer (x, y) cell of the player.
        player_direction: Current player movement direction.
        player_move_progress: Player interpolation factor (0.0..1.0).
        ghosts: Tuple of GhostSnapshot instances.
        score: Current cumulative score.
        lives: Remaining player lives.
        time_remaining: Countdown timer for the current level in seconds.
        status: Current GameStatus.
        player_facing: Last non-idle facing direction of the player
    """
    level_index: int
    level_number: int
    total_levels: int
    maze: MazeData
    pacgums: frozenset[tuple[int, int]]
    super_pacgums: frozenset[tuple[int, int]]
    player_cell: tuple[int, int]
    player_prev_cell: tuple[int, int]
    player_direction: Direction | None
    player_move_progress: float
    ghosts: tuple[GhostSnapshot, ...]
    score: int
    lives: int
    time_remaining: float
    status: GameStatus
    invincible: bool
    ghosts_frozen: bool
    speed_boost: bool
    player_facing: Direction


class GameEngine:
    """Orchestratir for Pac-man levels, times and rules."""
    def __init__(
        self,
        config: GameConfig,
        generator_factory: Callable[..., object] | None = None,
    ) -> None:
        """Initialize a new match from validated 'config'.

        Args:
            config: Validated immutable GameConfig.
            generator_factory: Optional callable overriding MazeGenerator.
        """
        self.config: GameConfig = config
        self._generator_factory: Callable[..., object] | None = (
            generator_factory
        )

        self._level_index: int = 0
        self._layout: LevelLayout
        self._player: Player
        self._ghosts: tuple[Ghost, ...]
        self._pacgums: set[tuple[int, int]]
        self._super_pacgums: set[tuple[int, int]]
        self._time_remaining: float = 0.0
        self._status: GameStatus = GameStatus.RUNNING

        self._invincible: bool = False
        self._ghosts_frozen: bool = False
        self._speed_boost: bool = False

        self.start_new_game()

    @property
    def layout(self) -> LevelLayout:
        """Return the immutable initial layout of the active level."""
        return self._layout

    def start_new_game(self) -> None:
        """Reset all progression, score, lives, and start from level 1"""
        self._level_index = 0
        self._invincible = False
        self._ghosts_frozen = False
        self._speed_boost = False

        self._layout = build_level(
            self.config,
            level_index=0,
            generator_factory=self._generator_factory
        )
        self._player = Player(
            spawn=self._layout.player_spawn,
            lives=self.config.lives,
        )
        self._ghosts = create_ghosts(
            self._layout.ghost_spawns,
            seed=self.config.seed
        )
        self._pacgums = set(self._layout.pacgums)
        self._super_pacgums = set(self._layout.super_pacgums)
        self._time_remaining = float(self.config.level_max_time)
        self._status = GameStatus.RUNNING

    def move(self, direction: Direction | None) -> None:
        """Send player directional input to the engine."""
        if self._status == GameStatus.RUNNING:
            self._player.set_desired_direction(direction)

    def pause(self) -> None:
        """Pause simulation when is currently running."""
        if self._status == GameStatus.RUNNING:
            self._status = GameStatus.PAUSED

    def resume(self) -> None:
        """Runs simulation when is paused."""
        if self._status == GameStatus.PAUSED:
            self._status = GameStatus.RUNNING

    def toggle_pause(self) -> None:
        """Toggle between 'RUNNING' and 'PAUSED' states"""
        if self._status == GameStatus.PAUSED:
            self.resume()
        elif self._status == GameStatus.RUNNING:
            self.pause()

    def cheat(self, cheat_type: CheatType) -> None:
        """Cheat feature for peer evaluation"""
        if self._status in (GameStatus.VICTORY, GameStatus.GAME_OVER):
            return

        if cheat_type == CheatType.INVINCIBILITY:
            self._invincible = not self._invincible
        elif cheat_type == CheatType.FREEZE_GHOSTS:
            self._ghosts_frozen = not self._ghosts_frozen
        elif cheat_type == CheatType.SPEED_BOOST:
            self._speed_boost = not self._speed_boost
            multiplier = (
                CHEAT_SPEED_MULTIPLIER if self._speed_boost else 1.0
            )
            self._player.set_speed_multiplier(multiplier)
        elif cheat_type == CheatType.EXTRA_LIFE:
            self._player.add_life(1)
        elif cheat_type == CheatType.EDIBLE_GHOSTS:
            for ghost in self._ghosts:
                ghost.make_edible(DEFAULT_EDIBLE_DURATION)
        elif cheat_type == CheatType.SKIP_LEVEL:
            if self._status == GameStatus.LEVEL_WON:
                self.next_level()
            else:
                self._handle_level_cleared()

    def next_level(self) -> None:
        """Advance from 'LEVEL WON' to the next level, preserving stats"""
        if self._status != GameStatus.LEVEL_WON:
            return

        next_index = self._level_index + 1
        if next_index >= len(self.config.levels):
            self._status = GameStatus.VICTORY
            return

        self._level_index = next_index
        self._layout = build_level(
            self.config,
            level_index=next_index,
            generator_factory=self._generator_factory
        )
        self._player.spawn = self._layout.player_spawn
        self._player.respawn()

        self._ghosts = create_ghosts(self._layout.ghost_spawns)
        self._pacgums = set(self._layout.pacgums)
        self._super_pacgums = set(self._layout.super_pacgums)
        self._time_remaining = float(self.config.level_max_time)
        self._status = GameStatus.RUNNING

    def _handle_level_cleared(self) -> None:
        """Displays Level won or change levels when the level is cleared."""
        if self._level_index + 1 >= len(self.config.levels):
            self._status = GameStatus.VICTORY
        else:
            self._status = GameStatus.LEVEL_WON

    def _handle_timeout(self) -> None:
        """Lose one life on level timeout, resetting spawns and timer"""
        if self._invincible:
            self._time_remaining = float(self.config.level_max_time)
            return

        if not self._player.lose_life():
            self._time_remaining = 0.0
            self._status = GameStatus.GAME_OVER
            return

        for ghost in self._ghosts:
            ghost.reset()
        self._time_remaining = float(self.config.level_max_time)

    def _resolve_ghost_collisions(self) -> None:
        """Handle interactions between the player and all active ghosts."""
        player_pos = self._player.visual_pos
        for ghost in self._ghosts:
            if not ghost.overlaps_player(player_pos):
                continue

            if ghost.is_edible:
                ghost.mark_eaten()
                self._player.add_score(self.config.points_per_ghost)
                continue

            if not self._invincible:
                if not self._player.lose_life():
                    self._status = GameStatus.GAME_OVER
                else:
                    for active_ghost in self._ghosts:
                        active_ghost.reset()
                break

    def update(self, dt: float) -> GameState:
        """Advance game rules, timer, player, and ghosts by 'dt' seconds.

        Args:
            dt: Elapsed time in seconds since the previous frame.

        Returns:
            Immutable GameState snapshot for the UI to render.
        """
        if self._status != GameStatus.RUNNING:
            return self.get_state()

        elapsed = max(0.0, dt)
        self._time_remaining -= elapsed
        if self._time_remaining <= 0.0:
            self._handle_timeout()
            return self.get_state()

        step = self._player.update(
            dt=elapsed,
            maze=self._layout.maze,
            pacgums=self._pacgums,
            super_pacgums=self._super_pacgums,
            points_per_pacgum=self.config.points_per_pacgum,
            points_per_super_pacgum=self.config.points_per_super_pacgum,
        )

        if step.ate_super_pacgum:
            for ghost in self._ghosts:
                ghost.make_edible(DEFAULT_EDIBLE_DURATION)

        if not self._pacgums and not self._super_pacgums:
            self._handle_level_cleared()
            return self.get_state()

        for ghost in self._ghosts:
            ghost.update(
                dt=elapsed,
                maze=self._layout.maze,
                player_cell=self._player.cell,
                player_direction=self._player.direction,
                frozen=self._ghosts_frozen,
            )

        self._resolve_ghost_collisions()
        return self.get_state()

    def get_state(self) -> GameState:
        """Return an immutable snapshot of the current game state."""
        ghost_snapshots = tuple(
            GhostSnapshot(
                ghost_id=g.ghost_id,
                cell=g.cell,
                prev_cell=g.prev_cell,
                move_progress=g.move_progress,
                direction=g.direction,
                mode=g.mode,
                edible_timer=g.edible_timer,
            )
            for g in self._ghosts
        )
        return GameState(
            level_index=self._level_index,
            level_number=self._level_index + 1,
            total_levels=len(self.config.levels),
            maze=self._layout.maze,
            pacgums=frozenset(self._pacgums),
            super_pacgums=frozenset(self._super_pacgums),
            player_cell=self._player.cell,
            player_prev_cell=self._player.prev_cell,
            player_direction=self._player.direction,
            player_facing=self._player.facing,
            player_move_progress=self._player.move_progress,
            ghosts=ghost_snapshots,
            score=self._player.score,
            lives=self._player.lives,
            time_remaining=self._time_remaining,
            status=self._status,
            invincible=self._invincible,
            ghosts_frozen=self._ghosts_frozen,
            speed_boost=self._speed_boost,
        )
