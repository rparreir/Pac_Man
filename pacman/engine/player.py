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

    @property
    def cell(self) -> tuple[int, int]:
        """Return the current x, y maze cell"""
        return (self.x, self.y)

    @property
    def prev_cell(self) -> tuple[int, int]:
        """previus coordinate maze cell"""
        return (self.prev_x, self.prev_y)

    # TODO: score, vidas, direcao, direcao desejada, tempo de movimento e respawn apos morte
