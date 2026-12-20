from dataclasses import dataclass

from .constants import DEFAULT_LIVES, DEFAULT_STEP_INTERVAL
from .maze import DIRECTION_DELTAS, Direction, MazeData


@dataclass(frozen=True)
class PlayerStepResult:
    """Events produced during a single player update call.

    Attributes:
        moved: True if the player changed grid cell in this update.
        ate_pacgum: True if at least one regular pacgum was eaten.
        ate_super_pacgum: True if at least one super-pacgum was eaten.
        points_gained: Total points added to score in this update.
    """

    moved: bool
    ate_pacgum: bool
    ate_super_pacgum: bool
    points_gained: int


class Player:
    """Represents Pac-Man on an integer grid with fixed-interval dt stepping.

    Coordinates ``(x, y)`` and ``(prev_x, prev_y)`` are always exact grid
    integers so wall collisions and item collection never suffer from float
    rounding issues, while ``move_progress`` (0.0..1.0) exposes timing for
    smooth UI interpolation.
    """

    def __init__(
        self,
        spawn: tuple[int, int],
        lives: int = DEFAULT_LIVES,
        step_interval: float = DEFAULT_STEP_INTERVAL,
    ) -> None:
        """Initialize the player at ``spawn`` with starting lives.

        Args:
            spawn: Starting ``(x, y)`` maze cell.
            lives: Initial number of lives (must be >= 1).
            step_interval: Seconds per 1-cell movement step (> 0).

        Raises:
            ValueError: If ``lives < 1`` or ``step_interval <= 0``.
        """
        if lives < 1:
            raise ValueError(f"lives must be >= 1, got {lives}.")
        if step_interval <= 0.0:
            raise ValueError(
                f"step_interval must be > 0, got {step_interval}."
            )

        self.spawn: tuple[int, int] = spawn
        self.x: int = spawn[0]
        self.y: int = spawn[1]
        self.prev_x: int = spawn[0]
        self.prev_y: int = spawn[1]
        self.direction: Direction | None = None
        self.desired_direction: Direction | None = None
        self.lives: int = lives
        self.score: int = 0
        self.step_interval: float = step_interval
        self.speed_multiplier: float = 1.0
        self._move_timer: float = 0.0
        self.facing: Direction = Direction.EAST

    @property
    def cell(self) -> tuple[int, int]:
        """Return the current (x, y) maze cell."""
        return (self.x, self.y)

    @property
    def prev_cell(self) -> tuple[int, int]:
        """Return the previous (x, y) maze cell."""
        return (self.prev_x, self.prev_y)

    @property
    def is_alive(self) -> bool:
        """Return True while the player still has remaining lives."""
        return self.lives > 0

    @property
    def effective_step_interval(self) -> float:
        """Return current seconds per step adjusted by speed multiplier."""
        return self.step_interval / self.speed_multiplier

    @property
    def move_progress(self) -> float:
        """Return normalized progress (0.0..1.0) toward the next step."""
        interval = self.effective_step_interval
        return min(1.0, self._move_timer / interval)

    @property
    def visual_pos(self) -> tuple[float, float]:
        """Return interpolated (x, y) position in cell units."""
        t = self.move_progress
        return (
            self.prev_x + (self.x - self.prev_x) * t,
            self.prev_y + (self.y - self.prev_y) * t,
        )

    def set_desired_direction(self, direction: Direction | None) -> None:
        """Store the next requested movement direction from player input."""
        self.desired_direction = direction

    def set_speed_multiplier(self, multiplier: float) -> None:
        """Set movement speed multiplier (used by cheat mode)."""
        self.speed_multiplier = max(0.1, multiplier)

    def add_score(self, points: int) -> None:
        """Increase player score without ever decreasing it."""
        if points > 0:
            self.score += points

    def add_life(self, amount: int = 1) -> None:
        """Grant extra lives (used by cheat mode)."""
        if amount > 0:
            self.lives += amount

    def respawn(self) -> None:
        """Return the player to the center spawn and reset movement state."""
        self.x = self.spawn[0]
        self.y = self.spawn[1]
        self.prev_x = self.spawn[0]
        self.prev_y = self.spawn[1]
        self.direction = None
        self.desired_direction = None
        self._move_timer = 0.0
        self.facing = Direction.EAST

    def lose_life(self) -> bool:
        """Decrement one life and respawn if lives remain.

        Returns:
            True if the player is still alive after losing a life, False if
            all lives are lost (game over).
        """
        if self.lives > 0:
            self.lives -= 1
        if self.lives > 0:
            self.respawn()
            return True
        self.direction = None
        self.desired_direction = None
        self._move_timer = 0.0
        return False

    def _consume_at_cell(
        self,
        pacgums: set[tuple[int, int]],
        super_pacgums: set[tuple[int, int]],
        points_per_pacgum: int,
        points_per_super_pacgum: int,
    ) -> tuple[bool, bool, int]:
        """Collect any pacgum or super-pacgum at the player's current cell."""
        pos = (self.x, self.y)
        ate_pacgum = False
        ate_super = False
        gained = 0

        if pos in pacgums:
            pacgums.remove(pos)
            ate_pacgum = True
            gained += max(0, points_per_pacgum)

        if pos in super_pacgums:
            super_pacgums.remove(pos)
            ate_super = True
            gained += max(0, points_per_super_pacgum)

        self.add_score(gained)
        return (ate_pacgum, ate_super, gained)

    def _step_once(self, maze: MazeData) -> bool:
        """Advance one discrete grid cell using current/desired directions."""
        self.prev_x = self.x
        self.prev_y = self.y

        if (
            self.desired_direction is not None
            and maze.can_move(self.x, self.y, self.desired_direction)
        ):
            self.direction = self.desired_direction
            self.desired_direction = None

        if (
            self.direction is not None
            and maze.can_move(self.x, self.y, self.direction)
        ):
            dx, dy = DIRECTION_DELTAS[self.direction]
            self.x += dx
            self.y += dy
            self.facing = self.direction
            return True

        self.direction = None
        if (
            self.desired_direction is not None
            and not maze.can_move(self.x, self.y, self.desired_direction)
        ):
            self.desired_direction = None
        return False

    def update(
        self,
        dt: float,
        maze: MazeData,
        pacgums: set[tuple[int, int]],
        super_pacgums: set[tuple[int, int]],
        points_per_pacgum: int,
        points_per_super_pacgum: int,
    ) -> PlayerStepResult:
        """Advance the step timer by ``dt``, move cells, and collect items.

        Args:
            dt: Elapsed time in seconds since the previous frame.
            maze: Active level maze for wall collision checks.
            pacgums: Mutable set of remaining regular pacgums.
            super_pacgums: Mutable set of remaining super-pacgums.
            points_per_pacgum: Score awarded per regular pacgum.
            points_per_super_pacgum: Score awarded per super-pacgum.

        Returns:
            PlayerStepResult summarizing movement and eaten items.
        """
        if not self.is_alive:
            return PlayerStepResult(False, False, False, 0)

        if self.direction is None and self.desired_direction is None:
            self._move_timer = 0.0
            return PlayerStepResult(False, False, False, 0)

        self._move_timer += max(0.0, dt)
        interval = self.effective_step_interval
        moved = False
        ate_pacgum = False
        ate_super = False
        total_gained = 0

        while self._move_timer >= interval:
            self._move_timer -= interval
            stepped = self._step_once(maze)
            if not stepped:
                self._move_timer = 0.0
                break
            moved = True
            got_p, got_sp, pts = self._consume_at_cell(
                pacgums,
                super_pacgums,
                points_per_pacgum,
                points_per_super_pacgum,
            )
            ate_pacgum = ate_pacgum or got_p
            ate_super = ate_super or got_sp
            total_gained += pts

        return PlayerStepResult(
            moved=moved,
            ate_pacgum=ate_pacgum,
            ate_super_pacgum=ate_super,
            points_gained=total_gained,
        )
