import json
from pacman.engine import load_config

class Highscores():
    def __init__(self, path):
        self.entries: list = []
        self.path = path

    def save(self):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump({"highscores": self.entries}, file, indent=2)
            
        
        
            
def main() -> None:
    config = load_config("config.json")
    h = Highscores(config.highscore_filename)
    h.save()

if __name__ == "__main__":
    main()