"""Game Over and Victory screens: final score and player name.

Both screens share one layout. Only the background, the message, the
sprites and the colors change.
"""

from typing import Any

from pacman.ui.graphics import Graphics
from pacman.ui.ui_const import (LED_COLOR, OVER_CORE_COLOR, OVER_LABEL_COLOR,
                                OVER_MID_COLOR, WIN_CORE_COLOR,
                                WIN_LABEL_COLOR, WIN_SLOT_COLOR)


class EndScreens():
    """Draw the two end screens; ``Menu`` reads the keys and keeps the name.

    Args:
        gfx: The graphics layer that owns the window.
        g_o_screen: Game Over background, with its title already painted.
        win_screen: Victory background, with its title already painted.
        over_sprites: Sprites of the Game Over row, from left to right.
        win_sprites: Sprites of the Victory row, from left to right.
    """

    def __init__(self, gfx: Graphics, g_o_screen: Any, win_screen: Any,
                 over_sprites: list[Any], win_sprites: list[Any]) -> None:
        self.gfx = gfx
        self.g_o_screen = g_o_screen
        self.win_screen = win_screen
        self.over_sprites = over_sprites
        self.win_sprites = win_sprites

        self.cx = self.gfx.w // 2
        self.y0 = self.gfx.h * 16 // 100

    def _draw_end(self, image: Any, message: str, sprites: list[Any],
                  score: int, name: str, label_color: tuple,
                  slot_color: tuple, name_color: tuple) -> None:
        """Draw one end screen: background, sprites, texts, name and hints.

        Args:
            image: The background to paste.
            message: The line under the sprites.
            sprites: The 48 px images of the row, from left to right.
            score: Final score.
            name: What the player typed so far.
            label_color: Color of the labels and of the message.
            slot_color: Color of the line under the name.
            name_color: Color of the name.
        """
        self.gfx.put_image(image, 0, 0)
        x = self.cx - (len(sprites) * 88 - 40) // 2
        for sprite in sprites:
            self.gfx.put_image(sprite, x, self.y0 + 209)
            x += 88

        self.gfx.put_string(self.cx - len(message) * 7, self.y0 + 295,
                            label_color, message, 34)
        self.gfx.put_string(self.cx - 81, self.y0 + 389,
                            label_color, "FINAL SCORE", 36)
        self.gfx.put_string(self.cx - len(str(score)) * 22, self.y0 + 423,
                            LED_COLOR, str(score), 110)
        self.gfx.put_string(self.cx - 119, self.y0 + 555,
                            label_color, "ENTER YOUR NAME", 36)
        self.gfx.put_string(self.cx - len(name) * 19, self.y0 + 607,
                            name_color, name, 76)
        self.gfx.draw_rectangle(self.gfx.screen, self.cx - 250,
                                self.y0 + 665, 500, 6, slot_color)

        x = self.cx - 225
        y = self.gfx.h - 70
        footer = [("ENTER", 0, LED_COLOR), ("save", 77, label_color),
                  ("BACKSPACE", 147, LED_COLOR), ("delete", 276, label_color),
                  ("ESC", 361, LED_COLOR), ("skip", 409, label_color)]
        for text, text_x, color in footer:
            self.gfx.put_string(x + text_x, y, color, text, 28)

    def draw_game_over(self, score: int, name: str) -> None:
        """Draw the Game Over screen.

        Args:
            score: Final score.
            name: What the player typed so far.
        """
        self._draw_end(self.g_o_screen, "BETTER LUCK NEXT TIME",
                       self.over_sprites, score, name,
                       OVER_LABEL_COLOR, OVER_MID_COLOR, OVER_CORE_COLOR)

    def draw_victory(self, score: int, name: str) -> None:
        """Draw the Victory screen.

        Args:
            score: Final score.
            name: What the player typed so far.
        """
        self._draw_end(self.win_screen,
                       "CONGRATULATIONS, YOU CLEARED ALL LEVELS",
                       self.win_sprites, score, name,
                       WIN_LABEL_COLOR, WIN_SLOT_COLOR, WIN_CORE_COLOR)
