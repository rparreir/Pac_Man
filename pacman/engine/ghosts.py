from enum import Enum
import random

from .constants import (
    CLYDE_SCATTER_DISTANCE,
    DEFAULT_EDIBLE_DURATION,
    DEFAULT_GHOST_EDIBLE,
    DEFAULT_GHOST_RESPAWN_TIME,
    DEFAULT_GHOST_STEP,
    PINKY_AMBUSH_OFFSET,
    INKY_RANDOM_CHANCE
)
from .maze import DIRECTION_DELTAS, Direction, MazeData

_OPPOSITE_DIRECTION: dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST
}


class GhostMode(Enum):
    """Behavior state of a ghost."""
    CHASE = "chase"
    EDIBLE = "edible"
    EATEN = "eaten"


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    """Return the grid Manhattan distance between cells 'a' and 'b'."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Ghost:
    """Autonomous ghost with Manhattan-based, edible flee, and respawn."""
    def __init__(
        self,
        ghost_id: int,
        spawn: tuple[int, int],
        normal_interval: float = DEFAULT_GHOST_STEP,
        edible_interval: float = DEFAULT_GHOST_EDIBLE,
        respawn_duration: float = DEFAULT_GHOST_RESPAWN_TIME,
        rng_seed: int | None = None
    ) -> None:
        """Initialize a ghost at its corner 'spawn' cell.

        Args:
            ghost_id: Index '0..3' defining the ghost's chase personality.
            spawn: Starting '(x, y)' corner cell.
            normal_interval: Seconds per step in 'CHASE' mode (> 0).
            edible_interval: Seconds per step in 'EDIBLE' mode (> 0).
            respawn_duration: Seconds spent waiting after being eaten (>= 0).
            rng_seed: Optional seed for an isolated random generator.

        Raises:
            ValueError: If step intervals are <= 0 or respawn_duration < 0.
        """
        if normal_interval <= 0.0 or edible_interval <= 0.0:
            raise ValueError("Ghost step intervals must be > 0.")
        if respawn_duration < 0.0:
            raise ValueError("respawn_duration must be >= 0.")

        self.ghost_id: int = ghost_id
        self.spawn: tuple[int, int] = spawn
        self.x: int = spawn[0]
        self.y: int = spawn[1]
        self.prev_x: int = spawn[0]
        self.prev_y: int = spawn[1]
        self.direction: Direction | None = None
        self.mode: GhostMode = GhostMode.CHASE
        self.edible_timer: float = 0.0
        self.respawn_timer: float = 0.0
        self.normal_interval: float = normal_interval
        self.edible_interval: float = edible_interval
        self.respawn_duration: float = respawn_duration
        self._move_timer: float = 0.0
        self._rng: random.Random = random.Random(rng_seed)

    @property
    def cell(self) -> tuple[int, int]:
        """Return the current '(x, y)' maze cell."""
        return (self.x, self.y)

    @property
    def prev_cell(self) -> tuple[int, int]:
        """Return the previous '(x, y)' maze cell."""
        return (self.prev_x, self.prev_y)

    @property
    def is_edible(self) -> bool:
        """Return True while the ghost can be eaten by the player."""
        return self.mode == GhostMode.EDIBLE

    @property
    def is_eaten(self) -> bool:
        """Return True while the ghost is waiting to respawn."""
        return self.mode == GhostMode.EATEN

    @property
    def active_step_interval(self) -> float:
        """Return seconds per cell step for the ghost's current mode."""
        if self.mode == GhostMode.EDIBLE:
            return self.edible_interval
        return self.normal_interval

    @property
    def move_progress(self) -> float:
        """Return normalized progress (0.0..1.0) toward the next step."""
        if self.mode == GhostMode.EATEN:
            return 0.0
        return min(1.0, self._move_timer / self.active_step_interval)

    @property
    def visual_pos(self) -> tuple[float, float]:
        """Return interpolated (x, y) position in cell units."""
        t = self.move_progress
        return (
            self.prev_x + (self.x - self.prev_x) * t,
            self.prev_y + (self.y - self.prev_y) * t,
        )

    def overlaps_player(
        self,
        player_visual_pos: tuple[float, float],
        threshold: float = 0.45,
    ) -> bool:
        """Return True when ghost and player sprites visually overlap."""
        if self.mode == GhostMode.EATEN:
            return False
        gx, gy = self.visual_pos
        px, py = player_visual_pos
        return abs(gx - px) < threshold and abs(gy - py) < threshold

    def reset(self) -> None:
        """Return ghost to its corner spawn in 'CHASE' mode."""
        self.x = self.spawn[0]
        self.y = self.spawn[1]
        self.prev_x = self.spawn[0]
        self.prev_y = self.spawn[1]
        self.direction = None
        self.mode = GhostMode.CHASE
        self.edible_timer = 0.0
        self.respawn_timer = 0.0
        self._move_timer = 0.0

    def make_edible(self, duration: float = DEFAULT_EDIBLE_DURATION) -> None:
        """Switch ghost into 'EDIBLE' mode unless currently respawning."""
        if self.mode == GhostMode.EATEN:
            return
        self.mode = GhostMode.EDIBLE
        self.edible_timer = max(0.0, duration)
        if self.direction is not None:
            self.direction = _OPPOSITE_DIRECTION[self.direction]

    def mark_eaten(self) -> None:
        """Send an eaten ghost back to its corner for the respawn cooldown."""
        self.mode = GhostMode.EATEN
        self.edible_timer = 0.0
        self.respawn_timer = self.respawn_duration
        self.x = self.spawn[0]
        self.y = self.spawn[1]
        self.prev_x = self.spawn[0]
        self.prev_y = self.spawn[1]
        self.direction = None
        self._move_timer = 0.0

    def catch_player(
            self,
            player_cell: tuple[int, int],
            player_prev_cell: tuple[int, int]
    ) -> bool:
        """Return True if ghost shares or swapped cells with the player."""
        if self.mode == GhostMode.EATEN:
            return False
        if self.cell == player_cell:
            return True
        return (
            self.cell == player_prev_cell
            and self.prev_cell == player_cell
        )

    def _valid_directions(self, maze: MazeData) -> list[Direction]:
        """Return open directions, turns when is possible."""
        valid = [
            direction
            for direction in Direction
            if maze.can_move(self.x, self.y, direction)
        ]
        if len(valid) > 1 and self.direction is not None:
            reverse = _OPPOSITE_DIRECTION[self.direction]
            if reverse in valid:
                return [d for d in valid if d != reverse]
        return valid

    def _pick_by_distance(
            self,
            valid_dirs: list[Direction],
            target: tuple[int, int],
            minimize: bool,
    ) -> Direction:
        """Pick a direction minimizing or maximizing Manhattan distance."""
        scored = [
            (
                manhattan_distance(
                    (
                        self.x + DIRECTION_DELTAS[d][0],
                        self.y + DIRECTION_DELTAS[d][1],
                    ),
                    target,
                ),
                d,
            )
            for d in valid_dirs
        ]
        best_score = (
            min(score for score, _ in scored)
            if minimize
            else max(score for score, _ in scored)
        )
        best_dirs = [d for score, d in scored if score == best_score]
        return self._rng.choice(best_dirs)

    def _pick_closest(
            self,
            valid_dirs: list[Direction],
            target: tuple[int, int],
    ) -> Direction:
        """Return the direction whose next cell is closest to 'target'."""
        return self._pick_by_distance(valid_dirs, target, minimize=True)

    def _pick_farthest(
            self,
            valid_dirs: list[Direction],
            target: tuple[int, int],
    ) -> Direction:
        """Return the direction whose next cell is farthest from 'target'."""
        return self._pick_by_distance(valid_dirs, target, minimize=False)

    def choose_chase_direction(
            self,
            valid_dirs: list[Direction],
            player_cell: tuple[int, int],
            player_direction: Direction | None
    ) -> Direction:
        """Choose direction in 'chase' mode"""
        _ = player_direction
        return self._pick_closest(valid_dirs, player_cell)

    def _step_once(
        self,
        maze: MazeData,
        player_cell: tuple[int, int],
        player_direction: Direction | None,
    ) -> None:
        """Move one cell according to current mode and ghost personality."""
        self.prev_x = self.x
        self.prev_y = self.y
        valid_dirs = self._valid_directions(maze)
        if not valid_dirs:
            self.direction = None
            return

        if self.mode == GhostMode.EDIBLE:
            chosen = self._pick_farthest(valid_dirs, player_cell)
        else:
            chosen = self.choose_chase_direction(
                valid_dirs, player_cell, player_direction
            )

        dx, dy = DIRECTION_DELTAS[chosen]
        self.x += dx
        self.y += dy
        self.direction = chosen

    def update(
            self,
            dt: float,
            maze: MazeData,
            player_cell: tuple[int, int],
            player_direction: Direction | None = None,
            frozen: bool = False
    ) -> None:
        """Advance ghost timers and autonomous movement by 'dt' seconds.

        Args:
            dt: Elapsed time in seconds since the previous frame.
            maze: Active level maze for corridor navigation.
            player_cell: Current player '(x, y)' cell.
            player_direction: Current player heading for ambush targeting.
            frozen: When True, pauses ghost movement (cheat mode).
        """
        elapsed = max(0.0, dt)
        if frozen:
            return

        if self.mode == GhostMode.EATEN:
            self.respawn_timer -= elapsed
            if self.respawn_timer <= 0.0:
                self.respawn_timer = 0.0
                self.mode = GhostMode.CHASE
                self._move_timer = 0.0
            return

        if self.mode == GhostMode.EDIBLE:
            self.edible_timer -= elapsed
            if self.edible_timer <= 0.0:
                self.edible_timer = 0.0
                self.mode = GhostMode.CHASE

        self._move_timer += elapsed
        while self._move_timer >= self.active_step_interval:
            self._move_timer -= self.active_step_interval
            self._step_once(maze, player_cell, player_direction)


class Blinky(Ghost):
    """Red ghost: chaser targeting players cell"""
    def choose_chase_direction(
            self,
            valid_dirs: list[Direction],
            player_cell: tuple[int, int],
            player_direction: Direction | None
    ) -> Direction:
        return super().choose_chase_direction(
            valid_dirs,
            player_cell,
            player_direction)


class Pinky(Ghost):
    """Pink ghost: ambusher targeting ahead of the players direction"""
    def choose_chase_direction(
        self,
        valid_dirs: list[Direction],
        player_cell: tuple[int, int],
        player_direction: Direction | None,
    ) -> Direction:
        """Target 3 cells ahead of the players heading when moving."""
        if player_direction is None:
            return self._pick_closest(valid_dirs, player_cell)
        dx, dy = DIRECTION_DELTAS[player_direction]
        ambush_target = (
            player_cell[0] + dx * PINKY_AMBUSH_OFFSET,
            player_cell[1] + dy * PINKY_AMBUSH_OFFSET,
        )
        return self._pick_closest(valid_dirs, ambush_target)


class Inky(Ghost):
    """Blue ghost: unpredictable"""
    def choose_chase_direction(
        self,
        valid_dirs: list[Direction],
        player_cell: tuple[int, int],
        player_direction: Direction | None,
    ) -> Direction:
        """Choose randomly with 40% probability, otherwise chase player"""
        _ = player_direction
        if self._rng.random() < INKY_RANDOM_CHANCE:
            return self._rng.choice(valid_dirs)
        return self._pick_closest(valid_dirs, player_cell)


class Clyde(Ghost):
    """Orange ghost: clyde is just weird,
    chases from far, retreats to its corner when close."""

    def choose_chase_direction(
        self,
        valid_dirs: list[Direction],
        player_cell: tuple[int, int],
        player_direction: Direction | None,
    ) -> Direction:
        """Chase when farther than a limit, scatter to spawn when near."""
        _ = player_direction
        if manhattan_distance(self.cell, player_cell) <= (
            CLYDE_SCATTER_DISTANCE
        ):
            return self._pick_closest(valid_dirs, self.spawn)
        return self._pick_closest(valid_dirs, player_cell)


_GHOST_CLASSES: tuple[type[Ghost], ...] = (Blinky, Pinky, Inky, Clyde)


def create_ghosts(
        spawns: tuple[tuple[int, int], ...],
        seed: int | None = None
) -> tuple[Ghost, ...]:
    """Instantiate blinky, pinkym inky and clyde on the corner spawns."""
    return tuple(
        _GHOST_CLASSES[idx % len(_GHOST_CLASSES)](
            ghost_id=idx,
            spawn=spawn,
            rng_seed=None if seed is None else seed + idx
        )
        for idx, spawn in enumerate(spawns)
    )
