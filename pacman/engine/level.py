"""Lvevel layout builder for Pac-Man (spawns, pacgums, and super-pacgums)."""

import random
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass

from .constants import GHOST_COUNT
from .maze import (
    DIRECTION_DELTAS,
    Direction,
    MazeData,
    generate_level_maze,
)
from .parse import GameConfig


class LevelBuildError(Exception):
    """Raised when a valid playable level layout cannot be constructed."""


@dataclass(frozen=True)
class LevelLayout:
    """Immutable initial layout of a generated pac-man level.

    Attributes:
        level_index: Zero-bazed level index.
        maze: Generated maze grid and wall queries.
        player_spawn: Starting (x, y) cell near the center of the maze.
        ghost_spawns: Starting (x, y) cells in the 4 corners.
        super_pacgums: Set of (x, y) corner cells with power pallets.
        pacgums: Set of (x, y) corridor cells with regular pacgums.
    """

    level_index: int
    maze: MazeData
    player_spawn: tuple[int, int]
    ghost_spawns: tuple[tuple[int, int], ...]
    super_pacgums: frozenset[tuple[int, int]]
    pacgums: frozenset[tuple[int, int]]


def _has_open_exit(maze: MazeData, x: int, y: int) -> bool:
    """Return true if cell gas at least one open passage."""
    return any(maze.can_move(x, y, direction) for direction in Direction)


def _find_nearest_cell(
        maze: MazeData,
        start: tuple[int, int],
        allowed: set[tuple[int, int]],
) -> tuple[int, int]:
    """Find the nearest allowed cell to start via grid BFS."""
    sx = min(max(start[0], 0), maze.width - 1)
    sy = min(max(start[1], 0), maze.height - 1)
    visited: set[tuple[int, int]] = {(sx, sy)}
    queue: deque[tuple[int, int]] = deque([(sx, sy)])

    while queue:
        cx, cy = queue.popleft()
        if (cx, cy) in allowed:
            return (cx, cy)
        for dx, dy in DIRECTION_DELTAS.values():
            nx, ny = cx + dx, cy + dy
            if maze.in_bounds(nx, ny) and (nx, ny) not in visited:
                visited.add((nx, ny))
                queue.append((nx, ny))

    raise LevelBuildError(
        f"Could not find a valid walkable cell near {start}."
    )


def _reachable_from_spawns(
        maze: MazeData,
        starts: tuple[tuple[int, int], ...],
) -> set[tuple[int, int]]:
    """Return all cells reachable from 'start' following open passagens"""
    visited: set[tuple[int, int]] = set(starts)
    queue: deque[tuple[int, int]] = deque(starts)

    while queue:
        cx, cy = queue.popleft()
        for direction in Direction:
            if not maze.can_move(cx, cy, direction):
                continue
            dx, dy = DIRECTION_DELTAS[direction]
            nxt = (cx + dx, cy + dy)
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)

    return visited


def build_level_from_maze(
        maze: MazeData,
        level_index: int,
        pacgum_limit: int,
) -> LevelLayout:
    """Populate spawns, super-pacgums and pacgums into a MazeData grid"""
    if level_index < 0:
        raise LevelBuildError(
            f"Invalid level_index {level_index}: must be >= 0."
        )
    if pacgum_limit < 0:
        raise LevelBuildError(
            f"Invalid pacgum_limit {pacgum_limit}: must be >= 0."
        )

    walkable_exits: set[tuple[int, int]] = {
        (x, y)
        for x, y in maze.corridor_cells()
        if _has_open_exit(maze, x, y)
    }
    if len(walkable_exits) <= GHOST_COUNT:
        raise LevelBuildError(
            "Maze does not have enough connected cells for spawns."
        )

    target_corners = (
        (0, 0),
        (maze.width - 1, 0),
        (0, maze.height - 1),
        (maze.width - 1, maze.height - 1),
    )
    available_for_corners = set(walkable_exits)
    ghost_spawns_list: list[tuple[int, int]] = []
    for corner in target_corners:
        chosen_corner = _find_nearest_cell(maze, corner, available_for_corners)
        ghost_spawns_list.append(chosen_corner)
        available_for_corners.remove(chosen_corner)

    ghost_spawns = tuple(ghost_spawns_list)
    super_pacgums = frozenset(ghost_spawns)

    reachable = _reachable_from_spawns(maze, ghost_spawns)
    spawn_candidates = reachable - super_pacgums
    if not spawn_candidates:
        raise LevelBuildError("No reachable cell availeble for player spawn.")

    center = (maze.width // 2, maze.height // 2)
    player_spawn = _find_nearest_cell(maze, center, spawn_candidates)

    excluded = super_pacgums | {player_spawn}
    candidates = [
        cell for cell in maze.corridor_cells()
        if cell in reachable and cell not in excluded
    ]

    target_count = min(pacgum_limit, len(candidates))
    if target_count == len(candidates):
        pacgums = frozenset(candidates)
    else:
        rng = random.Random(maze.seed if maze.seed > 0 else None)
        pacgums = frozenset(rng.sample(candidates, k=target_count))

    return LevelLayout(
        level_index=level_index,
        maze=maze,
        player_spawn=player_spawn,
        ghost_spawns=ghost_spawns,
        super_pacgums=super_pacgums,
        pacgums=pacgums,
    )


def build_level(
        config: GameConfig,
        level_index: int,
        generator_factory: Callable[..., object] | None = None
) -> LevelLayout:
    """Generate the maze and build the full LevelLayout for level_index.

    Argumentos:
        config: Validated game configuration.
        level_index: Zero-based(from 0) level index within config.levels.
        generator_factory: optional callable overriding MazeGenerator
            (if generator fails).

    Returns:
        Immutable LevelLayout for the requested level.

    Raises:
        LevelBuildError: if level_index is out of range or layout fails.
        MazeAdapterError: If maze generation fails (on generate_level_maze).
    """
    if level_index < 0 or level_index >= len(config.levels):
        raise LevelBuildError(
            f"Level index {level_index} out of range "
            f"(0..{len(config.levels) - 1})."
        )

    maze = generate_level_maze(
        level_config=config.levels[level_index],
        level_index=level_index,
        base_seed=config.seed,
        generator_factory=generator_factory
    )
    return build_level_from_maze(
        maze=maze,
        level_index=level_index,
        pacgum_limit=config.pacgum
    )
