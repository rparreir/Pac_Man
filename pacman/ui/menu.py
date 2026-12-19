"""Menus and screen state machine: main menu, highscores, instructions,
game screen, pause panel and the two end screens.

``Menu`` keeps the active screen in ``state``. Every frame, ``update`` reads
the keys and may change the state, and ``draw`` paints only the active
screen. The graphics layer draws pixel by pixel, so the slow images (the
backgrounds with the title and the pause snapshot) are built once and only
pasted every frame.
"""

from pathlib import Path
from typing import Any

from pacman.engine import load_config
from pacman.engine.level import build_level
from pacman.highscores import Highscores
from pacman.ui.graphics import Graphics
from pacman.ui.hud import Hud
from pacman.ui.maze_view import MazeView
from pacman.ui.ui_const import (ASSETS_DIR, HUD_HEIGHT, LED_COLOR, LETTERS,
                                MAIN_BACKGROUND_COLOR, MAIN_CORE_COLOR,
                                MAIN_HALO_COLOR, MAIN_LABEL_COLOR,
                                MAIN_MID_COLOR, MAIN_SCANLINE_COLOR,
                                OVER_BACKGROUND_COLOR, OVER_CORE_COLOR,
                                OVER_HALO_COLOR, OVER_MID_COLOR,
                                OVER_SCANLINE_COLOR, WIN_BACKGROUND_COLOR,
                                WIN_CORE_COLOR, WIN_HALO_COLOR,
                                WIN_MID_COLOR, WIN_SCANLINE_COLOR)
from pacman.ui.endscreens import EndScreens


folder = ASSETS_DIR / str(48)


class Menu():
    """Screen state machine for the menus and the game screen.

    States: ``MENU``, ``HIGHSCORES``, ``INSTRUCTIONS``, ``GAME``,
    ``PAUSE``, ``GAME_OVER`` and ``VICTORY``. The game screen is still
    static (maze and HUD with fake values) and the final score is fake too;
    the engine is connected later (#17), and it opens the end screens (#18).

    Args:
        gfx: The graphics layer that owns the window.
    """

    def __init__(self, gfx: Graphics) -> None:
        self.gfx = gfx
        self.running = True
        self.state = "GAME_OVER" # MUDA ESTA VARIAVEL PARA GAME_OVER OU PARA VICTORY
        self.frame = 0
        self.direction_input = 0
        self.name = ""
        self.score = 1222

        self.config = load_config(Path("config.json"))
        self.highscores = Highscores(self.config.highscore_filename)
        self.highscores.load()

        self.index_level = 0
        self.level = build_level(self.config, self.index_level)
        self.view = MazeView(self.gfx, self.level)
        self.hud = Hud(self.gfx, self.view)

        base = self.gfx.background_color(MAIN_BACKGROUND_COLOR,
                                         MAIN_SCANLINE_COLOR)
        self.backgrounds = [base, base.copy()]
        self.g_o_screen = self.gfx.background_color(OVER_BACKGROUND_COLOR,
                                                    OVER_SCANLINE_COLOR)
        self.win_screen = self.gfx.background_color(WIN_BACKGROUND_COLOR,
                                                    WIN_SCANLINE_COLOR)

        self._draw_title(self.backgrounds[0], MAIN_CORE_COLOR, "PAC-MAN",
                         MAIN_HALO_COLOR, MAIN_MID_COLOR)
        self._draw_title(self.backgrounds[1], LED_COLOR, "PAC-MAN",
                         MAIN_HALO_COLOR, MAIN_MID_COLOR)
        self._draw_title(self.g_o_screen, OVER_CORE_COLOR, "GAME OVER",
                         OVER_HALO_COLOR, OVER_MID_COLOR)
        self._draw_title(self.win_screen, WIN_CORE_COLOR, "YOU WIN",
                         WIN_HALO_COLOR, WIN_MID_COLOR)

        self.pacgum = self.gfx.load_image(str(folder / "items" / "pacgum.png"))
        self.super_pacgum = self.gfx.load_image(str(folder / "items" /
                                                    "super_pacgum.png"))
        self.blinky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                                "blinky_1.png"))
        self.pinky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                               "pinky_1.png"))
        self.inky_1 = self.gfx.load_image(str(folder / "ghosts" /
                                              "inky_1.png"))
        self.clyde_1 = self.gfx.load_image(str(folder / "ghosts" /
                                               "clyde_1.png"))
        self.pac_right_2 = self.gfx.load_image(str(folder / "pacman-right" /
                                                   "2.png"))
        self.frightened_1 = self.gfx.load_image(str(folder / "ghosts" /
                                                    "frightened_1.png"))

        self.endscreens = EndScreens(self.gfx, self.g_o_screen,
                                     self.win_screen,
                                     [self.blinky_1, self.pinky_1,
                                      self.inky_1, self.clyde_1],
                                     [self.pac_right_2]
                                     + [self.frightened_1] * 4)

    def update(self, key: list[str]) -> None:
        """Apply this frame's keys to the active screen.

        Entering ``PAUSE`` takes a snapshot of the game screen and paints
        the panel background on it, once, so ``draw`` only pastes it.

        On the end screens, every one-character key is added to the player
        name, up to 10. Backspace deletes the last one, Enter saves the
        highscore if the name is not empty, and Esc skips it; both go back
        to the menu.

        Args:
            key: Actions from ``Graphics.key_input`` (``"up"``, ``"down"``,
                ``"enter"``, ``"back"``, ``"pause"``...) and typed letters.
        """
        if self.state == "MENU":
            if "down" in key and not self.direction_input >= 3:
                self.direction_input += 1
            if "up" in key and not self.direction_input <= 0:
                self.direction_input -= 1
            if "enter" in key:
                if self.direction_input == 0:
                    self.state = "GAME"
                elif self.direction_input == 1:
                    self.state = "HIGHSCORES"
                elif self.direction_input == 2:
                    self.state = "INSTRUCTIONS"
                elif self.direction_input == 3:
                    self.running = False
            if "back" in key:
                self.running = False
        elif self.state == "HIGHSCORES" or self.state == "INSTRUCTIONS":
            if "back" in key:
                self.state = "MENU"
        elif self.state == "GAME":
            if "pause" in key:
                self.state = "PAUSE"
                self.paused_screen = self.gfx.screen.copy()
                self.pause_input = 0
                px = (self.gfx.w - 560) // 2
                py = (self.gfx.h - 400) // 2
                self.gfx.draw_rectangle(self.paused_screen, px, py, 560, 400,
                                        MAIN_BACKGROUND_COLOR)
                for y in range(py, py + 400, 6):
                    self.gfx.draw_rectangle(self.paused_screen, px, y, 560, 2,
                                            MAIN_SCANLINE_COLOR)
            if "back" in key:
                self.state = "MENU"
        elif self.state == "PAUSE":
            if "pause" in key:
                self.state = "GAME"
            if "down" in key and not self.pause_input >= 1:
                self.pause_input += 1
            if "up" in key and not self.pause_input <= 0:
                self.pause_input -= 1
            if "enter" in key:
                if self.pause_input == 0:
                    self.state = "GAME"
                elif self.pause_input == 1:
                    self.state = "MENU"
            if "back" in key:
                self.state = "MENU"
        elif self.state == "VICTORY" or self.state == "GAME_OVER":
            for k in key:
                if len(k) == 1 and len(self.name) < 10:
                    self.name += k
                elif k == "backspace":
                    self.name = self.name[:-1]
                elif k == "enter" and self.name.strip():
                    self.highscores.add(self.name, self.score)
                    self.highscores.save()
                    self.name = ""
                    self.state = "MENU"
                elif k == "back":
                    self.name = ""
                    self.state = "MENU"

    def draw(self) -> None:
        """Draw the active screen; the title blinks every 30 frames."""
        self.frame += 1
        blink = (self.frame // 30) % 2
        if self.state == "MENU":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self._draw_high_score()
            self._draw_menu_assets()
            self._draw_bottons(self.direction_input)
            self._draw_footer_menu()
        elif self.state == "HIGHSCORES":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self.gfx.put_string(self.gfx.w // 2 - 116, 400, LED_COLOR,
                                "HIGHSCORES", 50)
            self._draw_footer_scores_intr()
            if len(self.highscores.entries) == 0:
                self.gfx.put_string(self.gfx.w // 2 - 87, 460 + 28,
                                    LED_COLOR, "NO HIGHSCORES YET", 24)
            else:
                for i, entry in enumerate(self.highscores.entries):
                    self.gfx.put_string(self.gfx.w // 2 - 125, 460 + i * 28,
                                        LED_COLOR, str(entry["name"]), 24)
                    self.gfx.put_string(self.gfx.w // 2 + 65, 460 + i * 28,
                                        LED_COLOR, str(entry["score"]), 24)
        elif self.state == "INSTRUCTIONS":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self._draw_instructions()
            self._draw_footer_scores_intr()
        elif self.state == "GAME":
            self.view.draw(self.level.pacgums, self.level.super_pacgums)
            self.hud.draw(1222, 5, 1, 120)
        elif self.state == "PAUSE":
            px = (self.gfx.w - 560) // 2
            py = (self.gfx.h - 400) // 2
            self.gfx.put_image(self.paused_screen, 0, 0)
            self._draw_border(px, py, 560, 400, 6, MAIN_HALO_COLOR)
            self._draw_border(px + 2, py + 2, 556, 396, 2, MAIN_MID_COLOR)
            self._draw_pause(self.pause_input)
            self._draw_footer_pause()
        elif self.state == "GAME_OVER":
            self.endscreens.draw_game_over(self.score, self.name)
        elif self.state == "VICTORY":
            self.endscreens.draw_victory(self.score, self.name)

    def _draw_title(self, image: Any,
                    core_color: tuple[int, int, int],
                    title_text: str, halo_color: tuple,
                    mid_color: tuple) -> None:
        """Paint a neon title, centered, on an image, in three layers.

        Each lit cell of ``LETTERS`` becomes a halo, a square and a core
        dot. All halos are drawn first, then the squares, then the cores,
        so no layer covers the one above it.

        Args:
            image: The image to paint on (one of the backgrounds).
            core_color: Color of the core dots; the two menu backgrounds
                use a different one, which makes the title blink.
            title_text: The title; every character must be in ``LETTERS``.
            halo_color: Color of the glow around the letters.
            mid_color: Main color of the letters.
        """
        width = (len(title_text) * 6 - 1) * 18
        x0 = (self.gfx.w - width) // 2
        y0 = self.gfx.h * 16 // 100
        blocks = []
        for i, letter in enumerate(title_text):
            for r, row in enumerate(LETTERS[letter]):
                for c, bit in enumerate(row):
                    if bit == "1":
                        blocks.append((x0 + (i * 6 + c) * 18, y0 + r * 18))
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x - 7, y - 7,
                                    32, 32, halo_color)
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x, y,
                                    18, 18, mid_color)
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x + 6, y + 6,
                                    6, 6, core_color)

    def _draw_border(self, x: int, y: int, w: int, h: int, t: int,
                     color: tuple[int, int, int]) -> None:
        """Draw the outline of a rectangle on the screen with 4 thin bars.

        Args:
            x: Column of the top-left corner.
            y: Row of the top-left corner.
            w: Width in pixels.
            h: Height in pixels.
            t: Thickness of the outline in pixels.
            color: RGB color of the outline.
        """
        screen = self.gfx.screen
        self.gfx.draw_rectangle(screen, x, y, w, t, color)
        self.gfx.draw_rectangle(screen, x, y + h - t, w, t, color)
        self.gfx.draw_rectangle(screen, x, y, t, h, color)
        self.gfx.draw_rectangle(screen, x + w - t, y, t, h, color)

    def _draw_high_score(self) -> None:
        """Draw the best score at the top, or a message if there is none."""
        x_label = self.gfx.w // 2 - 225 // 2
        x_valor = x_label + 140 + 10

        if len(self.highscores.entries) == 0:
            self.gfx.put_string(x_valor - 150, (HUD_HEIGHT // 2),
                                MAIN_LABEL_COLOR, "NO HIGHSCORES YET", 32)
        else:
            self.gfx.put_string(x_label, (HUD_HEIGHT // 2), MAIN_LABEL_COLOR,
                                "HIGH SCORE", 32)
            self.gfx.put_string(x_valor, (HUD_HEIGHT // 2), LED_COLOR,
                                str(self.highscores.entries[0]["score"]), 32)

    def _draw_menu_assets(self) -> None:
        """Draw the strip under the title: 4 ghosts, Pac-Man and pacgums."""
        x = (self.gfx.w - 738) // 2
        y = self.gfx.h * 16 // 100 + 7 * 18 + 70
        ghosts = [self.blinky_1, self.pinky_1, self.inky_1, self.clyde_1]
        for ghost in ghosts:
            self.gfx.put_image(ghost, x, y)
            x += 60
        x += 80
        self.gfx.put_image(self.pac_right_2, x, y)

        x += 70
        for i in range(7):
            self.gfx.put_image(self.pacgum, x, y)
            x += 40
        x += 10
        self.gfx.put_image(self.super_pacgum, x, y)

    def _draw_bottons(self, direction_input: int) -> None:
        """Draw the 4 main menu options, with a box on the selected one.

        Args:
            direction_input: Index of the selected option (0 to 3).
        """
        box_w = 480
        box_h = 70
        x = (self.gfx.w - box_w) // 2
        y = self.gfx.h * 16 // 100 + 7 * 18 + 200

        bottons = [("START GAME", 127), ("VIEW HIGHSCORES", 75),
                   ("INSTRUCTIONS", 104), ("EXIT", 198)]

        for i, (text, text_x) in enumerate(bottons):
            curr_y = y + i * 86
            color = MAIN_LABEL_COLOR
            if i == direction_input:
                color = LED_COLOR
                self._draw_border(x, curr_y, box_w, box_h, 6, MAIN_HALO_COLOR)
                self._draw_border(x + 2, curr_y + 2, box_w - 4, box_h - 4, 2,
                                  MAIN_MID_COLOR)
                self.gfx.put_image(self.pac_right_2, x + 11,
                                   curr_y + (box_h - 48) // 2)
            self.gfx.put_string(x + text_x, curr_y + 18, color, text, 50)

    def _draw_footer_menu(self) -> None:
        """Draw the key hints of the main menu at the bottom."""
        x = self.gfx.w // 2 - 229
        y = self.gfx.h - 70

        footer = [("UP/DOWN", 0, LED_COLOR), ("select", 104, MAIN_LABEL_COLOR),
                  ("ENTER", 192, LED_COLOR),
                  ("confirm", 271, MAIN_LABEL_COLOR),
                  ("ESC", 372, LED_COLOR), ("quit", 422, MAIN_LABEL_COLOR)]

        for text, text_x, color in footer:
            self.gfx.put_string(x + text_x, y, color, text, 28)

    def _draw_instructions(self) -> None:
        """Draw the keys and the game rules, with numbers from the config."""
        x = self.gfx.w // 2 - 209
        y = 460

        self.gfx.put_string(self.gfx.w // 2 - 135, 400, LED_COLOR,
                            "INSTRUCTIONS", 50)
        instructions = [
            ("KEYS", LED_COLOR),
            ("ARROWS / WASD  -  MOVE", MAIN_LABEL_COLOR),
            ("P  -  PAUSE", MAIN_LABEL_COLOR),
            ("ESC  -  BACK TO MENU", MAIN_LABEL_COLOR),
            ("RULES", LED_COLOR),
            (f"EAT EVERY PACGUM TO CLEAR THE LEVEL "
             f"({self.config.points_per_pacgum} PTS)", MAIN_LABEL_COLOR),
            (f"SUPER PACGUMS LET YOU EAT GHOSTS "
             f"({self.config.points_per_ghost} PTS)", MAIN_LABEL_COLOR),
            (f"A GHOST TAKES ONE LIFE  -  YOU HAVE {self.config.lives}",
             MAIN_LABEL_COLOR),
            (f"{self.config.level_max_time} SECONDS PER LEVEL, "
             "OR YOU LOSE A LIFE", MAIN_LABEL_COLOR),
            (f"CLEAR ALL {len(self.config.levels)} LEVELS TO WIN",
             MAIN_LABEL_COLOR),
            ("CHEATS", LED_COLOR),
            ("1  -  INVINCIBILITY (ON / OFF)", MAIN_LABEL_COLOR),
            ("2  -  SKIP LEVEL", MAIN_LABEL_COLOR),
            ("3  -  FREEZE GHOSTS (ON / OFF)", MAIN_LABEL_COLOR),
            ("4  -  EXTRA LIFE", MAIN_LABEL_COLOR),
            ("5  -  SPEED BOOST (ON / OFF)", MAIN_LABEL_COLOR),
            ("6  -  EDIBLE GHOSTS", MAIN_LABEL_COLOR),
        ]

        for i, (text, color) in enumerate(instructions):
            curr_y = y + i * 28
            self.gfx.put_string(x, curr_y, color, text, 24)

    def _draw_footer_scores_intr(self) -> None:
        """Draw the "ESC go back" hint of the highscores and instructions."""
        x = self.gfx.w // 2 - 62
        y = self.gfx.h - 70

        footer = [("ESC", 0, LED_COLOR), ("go back", 50, MAIN_LABEL_COLOR)]

        for text, text_x, color in footer:
            self.gfx.put_string(x + text_x, y, color, text, 28)

    def _draw_pause(self, pause_input: int) -> None:
        """Draw the pause title and its 2 options inside the panel.

        Args:
            pause_input: Index of the selected option (0 resume, 1 menu).
        """
        py = (self.gfx.h - 400) // 2
        box_w = 480
        box_h = 70
        x = (self.gfx.w - box_w) // 2
        y = py + 135

        self.gfx.put_string(self.gfx.w // 2 - 113, py + 40, LED_COLOR,
                            "PAUSED", 80)
        bottons = [("RESUME", 166), ("MAIN MENU", 139)]

        for i, (text, text_x) in enumerate(bottons):
            curr_y = y + i * 86
            color = MAIN_LABEL_COLOR
            if i == pause_input:
                color = LED_COLOR
                self._draw_border(x, curr_y, box_w, box_h, 6, MAIN_HALO_COLOR)
                self._draw_border(x + 2, curr_y + 2, box_w - 4, box_h - 4, 2,
                                  MAIN_MID_COLOR)
                self.gfx.put_image(self.pac_right_2, x + 11,
                                   curr_y + (box_h - 48) // 2)
            self.gfx.put_string(x + text_x, curr_y + 18, color, text, 50)

    def _draw_footer_pause(self) -> None:
        """Draw the key hints of the pause panel, inside its bottom edge."""
        x = self.gfx.w // 2 - 232
        y = (self.gfx.h - 400) // 2 + 350

        footer = [("UP/DOWN", 0, LED_COLOR), ("select", 104, MAIN_LABEL_COLOR),
                  ("ENTER", 192, LED_COLOR),
                  ("confirm", 271, MAIN_LABEL_COLOR),
                  ("P", 372, LED_COLOR), ("resume", 395, MAIN_LABEL_COLOR)]

        for text, text_x, color in footer:
            self.gfx.put_string(x + text_x, y, color, text, 28)


if __name__ == "__main__":
    gfx = Graphics()
    menu = Menu(gfx)
    while menu.running:
        key = gfx.key_input()
        if "quit" in key:
            break
        menu.update(key)
        menu.draw()
        gfx.next_frame()
