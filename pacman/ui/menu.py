from pathlib import Path
from pacman.ui.hud import Hud
from pacman.engine import load_config
from pacman.engine.level import build_level
from pacman.ui.graphics import Graphics, ASSETS_DIR
from pacman.ui.maze_view import (HUD_HEIGHT, LABEL_COLOR, LED_COLOR,
                                 WALL_CORE_COLOR, WALL_HALO_COLOR,
                                 WALL_MID_COLOR, MazeView)


LETTERS = {
    "P": ["11111", "10001", "10001", "11111", "10000", "10000", "10000"],
    "A": ["11111", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["11111", "10000", "10000", "10000", "10000", "10000", "11111"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "M": ["11111", "10101", "10101", "10101", "10001", "10001", "10001"],
    "N": ["11111", "10001", "10001", "10001", "10001", "10001", "10001"],
}

folder = ASSETS_DIR / str(48)

class Menu():
    def __init__(self, gfx: Graphics):
        self.running = True
        self.state = "MENU"
        self.gfx = gfx
        base = self.gfx.background_color()
        self.plain_background = base.copy()
        self.backgrounds = [base, base.copy()]
        self._draw_title(self.backgrounds[0], WALL_CORE_COLOR)
        self._draw_title(self.backgrounds[1], LED_COLOR)
        self.frame = 0
        self.hud_text_alignment = (HUD_HEIGHT // 2) - 8
        self.direction_input = 0
        self.index_level = 0
        self.level = build_level(load_config(Path("config.json")), self.index_level)
        self.view = MazeView(gfx, self.level)
        self.hud = Hud(self.gfx, self.view)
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
    
    def _draw_high_score(self):
        x_label = self.gfx.w // 2 - 225 // 2
        x_valor = x_label + 140 + 10
        self.gfx.put_string(x_label, (HUD_HEIGHT // 2), LABEL_COLOR, "HIGH SCORE", 32)
        self.gfx.put_string(x_valor, (HUD_HEIGHT // 2), LED_COLOR, "018420", 32)
    
    def _draw_title(self, image, core_color):
        x0 = (self.gfx.w - 738) // 2
        y0 = self.gfx.h * 16 // 100
        blocks = []
        for i, letter in enumerate("PAC-MAN"):
            for r, row in enumerate(LETTERS[letter]):
                for c, bit in enumerate(row):
                    if bit == "1":
                        blocks.append((x0 + (i * 6 + c) * 18, y0 + r * 18))
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x - 7, y - 7,
                                    32, 32, WALL_HALO_COLOR)
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x, y,
                                    18, 18, WALL_MID_COLOR)
        for x, y in blocks:
            self.gfx.draw_rectangle(image, x + 6, y + 6,
                                    6, 6, core_color)
    
    def _draw_menu_assets(self):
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
        
    def _draw_border(self, x, y, w, h, t, color):
        screen = self.gfx.screen
        self.gfx.draw_rectangle(screen, x, y, w, t, color)
        self.gfx.draw_rectangle(screen, x, y + h - t, w, t, color)
        self.gfx.draw_rectangle(screen, x, y, t, h, color)
        self.gfx.draw_rectangle(screen, x + w - t, y, t, h, color)
    
    def _draw_bottons(self, direction_input: int):
        box_w = 480
        box_h = 70
        x = (self.gfx.w - box_w) // 2
        y = self.gfx.h * 16 // 100 + 7 * 18 + 200
        
        bottons = [("START GAME", 127), ("VIEW HIGHSCORES", 75),
                   ("INSTRUCTIONS", 104), ("EXIT", 198)]
        
        for i, (text, text_x) in enumerate(bottons):
            curr_y = y + i * 86
            color = LABEL_COLOR
            if i == direction_input:
                color = LED_COLOR
                self._draw_border(x, curr_y, box_w, box_h, 6, WALL_HALO_COLOR)
                self._draw_border(x + 2, curr_y + 2, box_w - 4, box_h - 4, 2, WALL_MID_COLOR)
                self.gfx.put_image(self.pac_right_2, x + 11, curr_y + (box_h - 48) // 2)
            self.gfx.put_string(x + text_x, curr_y + 18, color, text, 50)

    def draw(self):
        self.frame += 1
        blink = (self.frame // 30) % 2
        if self.state == "MENU":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self._draw_high_score()
            self._draw_menu_assets()
            self._draw_bottons(self.direction_input)
        elif self.state == "HIGHSCORES":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self.gfx.put_string(100, 400, LED_COLOR, "HIGHSCORES", 50)
        elif self.state == "INSTRUCTIONS":
            self.gfx.put_image(self.backgrounds[blink], 0, 0)
            self.gfx.put_string(100, 400, LED_COLOR, "INSTRUCTIONS", 50)
        elif self.state == "GAME":
            self.view.draw(self.level.pacgums, self.level.super_pacgums)
            self.hud.draw(1230, 5, 1, 120)
        elif self.state == "PAUSE":
            self.gfx.put_image(self.plain_background, 0, 0)
            self.gfx.put_string(100, 400, LED_COLOR, "PAUSE", 50)
        
    def update(self, key):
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
            if "back" in key:
                self.state = "MENU"
        elif self.state == "PAUSE":
            if "pause" in key:
                self.state = "GAME"
            if "back" in key:
                self.state = "MENU"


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