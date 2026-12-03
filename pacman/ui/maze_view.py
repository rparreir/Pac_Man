from pathlib import Path
from pacman.engine import load_config
from pacman.engine.level import LevelLayout, build_level
from pacman.ui.graphics import Graphics

HUD_HEIGHT = 64
MARGIN = 32

class MazeView:
    def __init__(self): 
        self.gfx = Graphics()
        config = load_config(Path("config.json"))
        level = build_level(config, 9)
        cols, rows = level.maze.width, level.maze.height
        win_w, win_h = self.gfx.screen.get_size()
        free_w, free_h = win_w - 2 * MARGIN, win_h - HUD_HEIGHT - 2 * MARGIN
        self.cell = min(free_w // cols, free_h // rows)
        self.maze_w, self.maze_h = cols * self.cell, rows * self.cell
        self.offset_x = MARGIN + (free_w - self.maze_w) // 2
        self.offset_y = HUD_HEIGHT + MARGIN + (free_h - self.maze_h) // 2
    def draw(self, pacgums): ...          # em cada frame: cola o fundo e desenha os pacgums 
    
    
    
if __name__ == "__main__":
    m = MazeView()
    print(m.cell)
    print(m.offset_x)
    print(m.offset_y)