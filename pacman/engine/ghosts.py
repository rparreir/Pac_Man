from enum import Enum
import random

from .constants import (
    CLYDE_SCATTER_DISTANCE,
    DEFAULT_EDIBLE_DURATION,
    DEFAULT_GHOST_EDIBLE,
    DEFAULT_GHOST_RESPAWN_TIME,
    DEFAULT_GHOST_STEP,
    PINKY_AMBUSH_OFFSET
)
from .maze import DIRECTION_DELTAS, Direction, MazeData

_OPPOSITE_DIRECTION: dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST
}


class GhostMode(Enum):
    CHASE = "chase"
    EDIBLE = "edible"
    EATEN = "eaten"


def manhattan_distance(a: tuple[int, int], b: tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class Ghost:
    def __init__(
        self,
        ghost_id: int,
        spawn: tuple[int, int],
        normal_interval: float = DEFAULT_GHOST_STEP,
        edible_interval: float = DEFAULT_GHOST_EDIBLE,
        respawn_duration: float = DEFAULT_GHOST_RESPAWN_TIME,
        rng_seed: int | None = None
    ) -> None:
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
        self.mode: Ghost = GhostMode.CHASE
        self.edible_timer: float = 0.0
        self.respawn_timer: float = 0.0
        self.normal_interval: float = normal_interval
        self.edible_interval: float = edible_interval
        self.respawn_duration: float = respawn_duration
        self._move_timer: float = 0.0
        self._rng: random.Random = random.Random(rng_seed)

    @property
    def cell(self) -> tuple[int, int]:
        return (self.x, self.y)

    @property
    def prev_cell(self) -> tuple[int, int]:
        return (self.prev_x, self.prev_y)

    @property
    def is_eaten(self) -> bool:
        return self.mode == GhostMode.EATEN

    @property
    def active_step_interval(self) -> float:
        if self.mode == GhostMode.EDIBLE:
            return self.edible_interval
        return self.edible_interval

    # TODO: mesma implementacao de player para ghost + chase mode + direction