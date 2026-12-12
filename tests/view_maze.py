"""Show in the terminal a full level: maze, player and ghosts.

Needs ``pacman/engine/level.py`` (PR #30). Usage, from the project root:
    uv run python tests/view_maze.py            # level 1 of config.json
    uv run python tests/view_maze.py 14 30      # a 14x30 level

Legend: G = ghost, P = player, ### = cells of the '42'.
"""
import dataclasses
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from pacman.engine import LevelConfig, load_config  # noqa: E402
from pacman.engine.level import build_level  # noqa: E402

config = load_config(str(REPO_ROOT / "config.json"))
if len(sys.argv) == 3:
    size = LevelConfig(width=int(sys.argv[1]), height=int(sys.argv[2]))
    config = dataclasses.replace(config, levels=(size,))

layout = build_level(config, 0)
maze = layout.maze

for y in range(maze.height):
    top = ""   # linha de cima da célula: "+---" se há parede a norte
    mid = ""   # linha do meio: "|" se há parede a oeste, e o conteúdo
    for x in range(maze.width):
        top += "+---" if maze.grid[y][x] & 1 else "+   "
        wall = "|" if maze.grid[y][x] & 8 else " "
        if maze.is_solid(x, y):
            inside = "###"
        elif (x, y) in layout.ghost_spawns:
            inside = " G "
        elif (x, y) == layout.player_spawn:
            inside = " P "
        else:
            inside = "   "
        mid += wall + inside
    print(top + "+")
    print(f"{mid}|  y={y}")
print("+---" * maze.width + "+")
