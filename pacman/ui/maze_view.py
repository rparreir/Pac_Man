"""Maze drawing: neon walls, the '42' blocks and the pacgums.

The static part of a level (background, '42' blocks and walls) is painted
once into an off-screen image. Each frame only pastes that image and draws
the pacgums that are still left.
"""

from collections.abc import Set
from pathlib import Path

from pacman.engine import load_config
from pacman.engine.level import LevelLayout, build_level
from pacman.engine.maze import Direction
from pacman.ui.graphics import Graphics
from pacman.ui.ui_const import (ASSETS_DIR, HUD_HEIGHT, MAIN_BACKGROUND_COLOR,
                                MAIN_BLOCK_COLOR, MAIN_CORE_COLOR,
                                MAIN_HALO_COLOR, MAIN_MID_COLOR,
                                MAIN_SCANLINE_COLOR, MARGIN)

"""Draws one level's maze, scaled to fit the window.

    Attributes:
    gfx: The graphics layer used to draw.
    level: The level being drawn.
    win_w: Window width, in pixels.
    cell: Side of one maze cell, in pixels.
    maze_w: Maze width, in pixels.
    maze_h: Maze height, in pixels.
    offset_x: Pixel column of the maze's left edge.
    offset_y: Pixel row of the maze's top edge.
    background: Off-screen image with the background, blocks and walls.
    sprite_size: Side of the chosen sprites, in pixels.
    pad: Gap that centers a sprite inside a cell.
"""


class MazeView:
    """Fit the maze in the window and paint its static part.

    Args:
        gfx: The graphics layer that owns the window.
        level: The level to draw.
    """
    def __init__(self, gfx: Graphics, level: LevelLayout) -> None:
        self.gfx = gfx
        self.level = level
        cols, rows = level.maze.width, level.maze.height
        self.win_w, win_h = self.gfx.screen.get_size()
        free_w, free_h = (self.win_w - 2 * MARGIN,
                          win_h - HUD_HEIGHT - 2 * MARGIN)
        self.cell = min(free_w // cols, free_h // rows)
        self.maze_w, self.maze_h = cols * self.cell, rows * self.cell
        self.offset_x = MARGIN + (free_w - self.maze_w) // 2
        self.offset_y = HUD_HEIGHT + MARGIN + (free_h - self.maze_h) // 2
        self.background = self.gfx.background_color(MAIN_BACKGROUND_COLOR,
                                                    MAIN_SCANLINE_COLOR)
        self.sprite_size = 0
        self.pick_assets()
        self.pad = (self.cell - self.sprite_size) // 2
        self.draw_blocks()
        self.neon_walls()

    def cell_to_pixel(self, x: int, y: int) -> tuple[int, int]:
        """Convert a grid cell to the pixel of its top-left corner.

        Args:
            x: Cell column.
            y: Cell row.

        Returns:
            The (px, py) pixel of the cell's top-left corner.
        """
        px = self.offset_x + x * self.cell
        py = self.offset_y + y * self.cell
        return px, py

    def wall_rect(self, x: int, y: int, direction: Direction,
                  width: int) -> tuple[int, int, int, int]:
        """Return the rectangle of one wall band of a cell.

        The band is centered on the cell's border line and extended by half
        its width at both ends, so walls that meet at a corner overlap.

        Args:
            x: Cell column.
            y: Cell row.
            direction: Side of the cell where the wall is.
            width: Thickness of the band, in pixels.

        Returns:
            The rectangle as (x, y, width, height), in pixels.
        """
        px, py = self.cell_to_pixel(x, y)
        half = width // 2
        length = self.cell + width

        if direction == Direction.NORTH:
            return px - half, py - half, length, width
        if direction == Direction.SOUTH:
            return px - half, py + self.cell - half, length, width
        if direction == Direction.WEST:
            return px - half, py - half, width, length
        return px + self.cell - half, py - half, width, length

    def neon_walls(self) -> None:
        """Paint every wall on the background as three neon layers.

        All halos are painted first, then all mids, then all cores, so no
        halo covers the core of a neighbor wall. Walls of '42' cells are
        skipped: the corridor cell next to them paints the shared wall.
        """
        halo = max(8, self.cell // 4)
        mid = max(4, self.cell // 8)
        core = max(2, self.cell // 16)

        layers = [(halo, MAIN_HALO_COLOR),
                  (mid, MAIN_MID_COLOR), (core, MAIN_CORE_COLOR)]
        for width, color in layers:
            for y in range(self.level.maze.height):
                for x in range(self.level.maze.width):
                    for direction in Direction:
                        if (self.level.maze.has_wall(x, y, direction)
                                and not self.level.maze.is_solid(x, y)):
                            wall = self.wall_rect(x, y, direction, width)
                            wx, wy, ww, wh = wall
                            self.gfx.draw_rectangle(self.background, wx, wy,
                                                    ww, wh, color)

    def draw_blocks(self) -> None:
        """Fill every '42' cell of the background with the block color."""
        for y in range(self.level.maze.height):
            for x in range(self.level.maze.width):
                if self.level.maze.is_solid(x, y):
                    wx, wy = self.cell_to_pixel(x, y)
                    self.gfx.draw_rectangle(self.background, wx, wy,
                                            self.cell, self.cell,
                                            MAIN_BLOCK_COLOR)

    def draw(self, pacgum: Set[tuple[int, int]],
             super_pacgum: Set[tuple[int, int]]) -> None:
        """Draw one frame of the maze: the background and the pacgums left.

        Args:
            pacgum: Cells that still have a pacgum.
            super_pacgum: Cells that still have a super-pacgum.
        """
        self.gfx.put_image(self.background, 0, 0)
        for x, y in pacgum:
            px, py = self.cell_to_pixel(x, y)
            self.gfx.put_image(self.pacgum, px + self.pad, py + self.pad)
        for x, y in super_pacgum:
            px, py = self.cell_to_pixel(x, y)
            self.gfx.put_image(self.super_pacgum, px + self.pad, py + self.pad)

    def pick_assets(self) -> None:
        """Pick the sprite size that fits a cell and load the sprites.

        Uses the largest available size that is not bigger than the cell,
        or 16 px when even that does not fit.
        """
        if self.cell >= 0 and self.cell <= 23:
            size = 16
        elif self.cell >= 24 and self.cell <= 31:
            size = 24
        elif self.cell >= 32 and self.cell <= 39:
            size = 32
        elif self.cell >= 40 and self.cell <= 47:
            size = 40
        elif self.cell >= 48 and self.cell <= 63:
            size = 48
        elif self.cell >= 64 and self.cell <= 79:
            size = 64
        elif self.cell >= 80 and self.cell <= 95:
            size = 80
        elif self.cell >= 96 and self.cell <= 127:
            size = 96
        else:
            size = 128

        self.sprite_size = size
        folder = ASSETS_DIR / str(size)

        self.pacgum = self.gfx.load_image(str(folder / "items" / "pacgum.png"))
        self.super_pacgum = self.gfx.load_image(str(folder / "items" /
                                                    "super_pacgum.png"))
        self.blinky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                                "blinky_1.png"))
        self.blinky_2 = self.gfx.load_image(str(folder / "ghosts" /
                                                "blinky_2.png"))
        self.pinky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                               "pinky_1.png"))
        self.pinky_2 = self.gfx.load_image(str(folder / "ghosts" /
                                               "pinky_2.png"))
        self.inky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                              "inky_1.png"))
        self.inky_2 = self.gfx.load_image(str(folder / "ghosts" /
                                              "inky_2.png"))
        self.clyde_1 = self.gfx.load_image(str(folder / "ghosts" /
                                               "clyde_1.png"))
        self.clyde_2 = self.gfx.load_image(str(folder / "ghosts" /
                                               "clyde_2.png"))
        self.frightened_1 = self.gfx.load_image(str(folder / "ghosts" /
                                                    "frightened_1.png"))
        self.frightened_2 = self.gfx.load_image(str(folder / "ghosts" /
                                                    "frightened_2.png"))
        self.frightened_white_1 = self.gfx.load_image(
            str(folder / "ghosts" / "frightened_white_1.png"))
        self.frightened_white_2 = self.gfx.load_image(
            str(folder / "ghosts" / "frightened_white_2.png"))
        self.eyes = self.gfx.load_image(str(folder / "ghosts" / "eyes.png"))
        self.pac_right_1 = self.gfx.load_image(str(folder / "pacman-right" /
                                                   "1.png"))
        self.pac_right_2 = self.gfx.load_image(str(folder / "pacman-right" /
                                                   "2.png"))
        self.pac_right_3 = self.gfx.load_image(str(folder / "pacman-right" /
                                                   "3.png"))
        self.pac_left_1 = self.gfx.load_image(str(folder / "pacman-left" /
                                                  "1.png"))
        self.pac_left_2 = self.gfx.load_image(str(folder / "pacman-left" /
                                                  "2.png"))
        self.pac_left_3 = self.gfx.load_image(str(folder / "pacman-left" /
                                                  "3.png"))
        self.pac_up_1 = self.gfx.load_image(str(folder / "pacman-up" /
                                                "1.png"))
        self.pac_up_2 = self.gfx.load_image(str(folder / "pacman-up" /
                                                "2.png"))
        self.pac_up_3 = self.gfx.load_image(str(folder / "pacman-up" /
                                                "3.png"))
        self.pac_down_1 = self.gfx.load_image(str(folder / "pacman-down" /
                                                  "1.png"))
        self.pac_down_2 = self.gfx.load_image(str(folder / "pacman-down" /
                                                  "2.png"))
        self.pac_down_3 = self.gfx.load_image(str(folder / "pacman-down" /
                                                  "3.png"))


if __name__ == "__main__":
    gfx = Graphics()
    level = build_level(load_config(Path("config.json")), 0)
    view = MazeView(gfx, level)
    while "quit" not in gfx.key_input():
        view.draw(level.pacgums, level.super_pacgums)
        gfx.next_frame()
