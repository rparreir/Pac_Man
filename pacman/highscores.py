import json
import sys
import logging
from pacman.engine import load_config

logger = logging.getLogger(__name__)

class Highscores():
    def __init__(self, path):
        self.entries: list = []
        self.path = path

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump({"highscores": self.entries}, file, indent=2)
        except OSError as exc:
                logger.warning("Could not save highscores to '%s': %s", self.path, exc)


    def load(self):
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
            self.entries = data["highscores"]
        except FileNotFoundError:
            logger.warning("file not found")
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning("Could not load highscores '%s': %s", self.path, exc)
            
def main() -> None:
    config = load_config("config.json")
    h = Highscores(config.highscore_filename)
    h.entries.append({"name": "RUBEN", "score": 900})
    h.entries.append({"name": "LENNON", "score": 1200})
    h.save()
    
    h2 = Highscores(config.highscore_filename) 
    
    h2.load()
    print(h2.entries)

if __name__ == "__main__":
    main()