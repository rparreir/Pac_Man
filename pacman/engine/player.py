from dataclasses import dataclass

from .constants import DEFAULT_LIVES, DEFAULT_STEP_INTERVAL
from .maze import DIRECTION_DELTAS, Direction, MazeData


@dataclass(frozen=True)
class PlayerStepResult:
    moved: bool
    ate_pacgum: bool
    points_gained: int


class Player:
    """Represents pacman on int grid with fix interval delta time stepping
    Coordinates (x, y) and (prev_x, prev_y) are always grid integers."""
    def __init__(
            self,
            spawn: tuple[int, int],
            lives: int = DEFAULT_LIVES,
            step_interval: float = DEFAULT_STEP_INTERVAL
    ) -> None:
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
        self.step_interval: float = step_interval
        self.lives: int = lives
        self.speed_multiplayer: float = 1.0
        self._move_timer: float = 0.0
        self.desired_direction: Direction | None
        self.direction: Direction | None
        self.score: int = 0

    @property
    def cell(self) -> tuple[int, int]:
        """Return the current x, y maze cell"""
        return (self.x, self.y)

    @property
    def prev_cell(self) -> tuple[int, int]:
        """previus coordinate maze cell"""
        return (self.prev_x, self.prev_y)

    @property
    def is_alive(self) -> bool:
        return self.lives > 0

    @property
    def sec_step_interval(self) -> float:
        return self.step_interval / self.speed_multiplayer

    @property
    def move_progress(self) -> float:
        interval = self.sec_step_interval
        return min(1.0, self._move_timer / interval)

    def set_desired_direction(self, direction: Direction | None) -> None:
        self.desired_direction = direction

    def set_speed_multiplier(self, multiplier: float) -> None:
        self.speed_multiplayer = max(0.1, multiplier)

    def add_score(self, points: int) -> None:
        if points > 0:
            self.score += points

    def add_life(self, amount: int = 1) -> None:
        """Extra life for cheat mode"""
        if amount > 0:
            self.lives += amount

    def respawn(self) -> None:
        self.x = self.spawn[0]
        self.y = self.spawn[1]
        self.prev_x = self.spawn[0]
        self.prev_y = self.spawn[1]
        self.direction = None
        self.desired_direction = None
        self._move_timer = 0.0

    def lose_life(self) -> bool:
        if self.lives > 0:
            self.lives -= 1
        if self.lives > 0:
            self.respawn()
            return True
        self.direction = None
        self.desired_direction = None
        self._move_timer = 0.0
        return False
    
    # TODO: pontos de pacgum, steps e tempo de movimento e docstrings
