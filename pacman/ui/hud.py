"""In-game HUD: score, level, remaining time and lives above the maze.

The neon line under the HUD is painted once into the maze background. The
labels, values and life bars are drawn on the screen every frame, after the
maze, because pasting the background covers them.
"""

from pathlib import Path

from pacman.engine import load_config
from pacman.engine.level import build_level
from pacman.ui.graphics import Graphics
from pacman.ui.maze_view import MazeView
from pacman.ui.ui_const import (HUD_HEIGHT, MAIN_LABEL_COLOR, LED_COLOR,
                                MAIN_HALO_COLOR, MAIN_MID_COLOR)


class Hud():
    """Draw the HUD band above the maze, aligned with the maze edges.

    Args:
        gfx: The graphics layer that owns the window.
        view: The maze view; gives the maze position and width, and the
            background image the neon line is painted on.
    """

    def __init__(self, gfx: Graphics, view: MazeView) -> None:
        self.gfx = gfx
        self.view = view
        self.left_border = 30
        self.right_border = self.view.win_w - 60
        self.hud_text_alignment = (HUD_HEIGHT // 2) - 8
        self.hud_line_alignment = HUD_HEIGHT + 6
        self.background = self.view.background
        self.gfx.draw_rectangle(self.background, self.left_border,
                                self.hud_line_alignment, self.right_border,
                                6, MAIN_HALO_COLOR)
        self.gfx.draw_rectangle(self.background, self.left_border,
                                self.hud_line_alignment + 2,
                                self.right_border, 2, MAIN_MID_COLOR)

    def draw(self, score: int, lives: int, level: int, time: int) -> None:
        """Draw the labels and their values on the screen.

        Call it every frame, after MazeView.draw. Up to 5 lives are shown
        as yellow bars; with more than 5, the number is shown instead.

        Args:
            score: Current score.
            lives: Remaining lives.
            level: Level number to show (1 for the first level).
            time: Remaining time for the level, in seconds; shown as mm:ss.
        """
        x_fixed = self.view.offset_x
        x_var = self.view.offset_x + 58 + 10
        self.gfx.put_string(x_fixed, (HUD_HEIGHT // 2), MAIN_LABEL_COLOR,
                            "SCORE")
        self.gfx.put_string(x_var, (HUD_HEIGHT // 2), LED_COLOR, str(score))

        x_fixed = self.view.offset_x + (self.view.maze_w // 3)
        x_var = self.view.offset_x + (self.view.maze_w // 3) + 53 + 10
        self.gfx.put_string(x_fixed, (HUD_HEIGHT // 2), MAIN_LABEL_COLOR,
                            "LEVEL")
        self.gfx.put_string(x_var, (HUD_HEIGHT // 2), LED_COLOR, str(level))

        minutes, seconds = divmod(time, 60)
        time_in_min = f"{minutes:02d}:{seconds:02d}"
        x_fixed = self.view.offset_x + 2 * (self.view.maze_w // 3)
        x_var = self.view.offset_x + 2 * (self.view.maze_w // 3) + 39 + 10
        self.gfx.put_string(x_fixed, (HUD_HEIGHT // 2), MAIN_LABEL_COLOR,
                            "TIME")
        self.gfx.put_string(x_var, (HUD_HEIGHT // 2), LED_COLOR, time_in_min)

        x_fixed = self.view.offset_x + self.view.maze_w - 100
        x_var = self.view.offset_x + self.view.maze_w - 100 + 47 + 10
        self.gfx.put_string(x_fixed, (HUD_HEIGHT // 2), MAIN_LABEL_COLOR,
                            "LIVES")
        if lives <= 5:
            for i in range(lives):
                self.gfx.draw_rectangle(self.gfx.screen, x_var + i * 10,
                                        HUD_HEIGHT // 2, 6, 16, LED_COLOR)
        elif lives > 5:
            self.gfx.put_string(x_var, (HUD_HEIGHT // 2), LED_COLOR,
                                str(lives))


if __name__ == "__main__":
    gfx = Graphics()
    level = build_level(load_config(Path("config.json")), 0)
    view = MazeView(gfx, level)
    hud = Hud(gfx, view)
    while "quit" not in gfx.key_input():
        view.draw(level.pacgums, level.super_pacgums)
        hud.draw(1230, 5, 1, 120)
        gfx.next_frame()
