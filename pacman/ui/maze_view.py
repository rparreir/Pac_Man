from pathlib import Path

from pacman.engine import load_config
from pacman.engine.level import LevelLayout, build_level
from pacman.engine.maze import Direction
from pacman.ui.graphics import Graphics

HUD_HEIGHT = 64
MARGIN = 32
WALL_HALO = (52, 25, 90)
WALL_MID = (138, 63, 240)
WALL_CORE = (233, 198, 255)
BLOCK = (34, 16, 61)


class MazeView:
    def __init__(self, gfx: Graphics, level: LevelLayout) -> None:
        self.gfx = gfx
        self.level = level
        cols, rows = level.maze.width, level.maze.height
        win_w, win_h = self.gfx.screen.get_size()
        free_w, free_h = win_w - 2 * MARGIN, win_h - HUD_HEIGHT - 2 * MARGIN
        self.cell = min(free_w // cols, free_h // rows)
        self.maze_w, self.maze_h = cols * self.cell, rows * self.cell
        self.offset_x = MARGIN + (free_w - self.maze_w) // 2
        self.offset_y = HUD_HEIGHT + MARGIN + (free_h - self.maze_h) // 2
        self.background = self.gfx.background_color()

    def cell_to_pixel(self, x: int, y: int) -> tuple[int, int]:
        px = self.offset_x + x * self.cell
        py = self.offset_y + y * self.cell
        return px, py

    def wall_rect(self, x: int, y: int, direction: Direction,
                  width: int) -> tuple[int, int, int, int]:
        ...  # parte 3: retângulo (x, y, largura, altura) de uma parede

    def neon_walls(self) -> None:
        ...  # parte 3: halo, meio e núcleo de todas as paredes, no fundo

    def draw_blocks(self) -> None:
        ...  # parte 4: células do "42" pintadas por inteiro, no fundo

    def draw(self, pacgums: frozenset[tuple[int, int]],
             super_pacgums: frozenset[tuple[int, int]]) -> None:
        ...  # parte 5: em cada frame, cola o fundo e desenha os pacgums


if __name__ == "__main__":
    gfx = Graphics()
    level = build_level(load_config(Path("config.json")), 0)
    view = MazeView(gfx, level)
    print(view.cell, view.offset_x, view.offset_y)
    print(view.cell_to_pixel(0, 0), view.cell_to_pixel(1, 0),
          view.cell_to_pixel(14, 10))
    while "quit" not in gfx.key_input():
        view.draw(level.pacgums, level.super_pacgums)
        gfx.next_frame()
