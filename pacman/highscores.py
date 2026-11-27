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
            
    def add(self, name: str, score: int) -> bool:
        entry = {"name": name, "score": score}
        self.entries.append(entry)
        self.entries.sort(key=lambda e: e["score"], reverse=True)
        self.entries = self.entries[:10]
        if entry in self.entries:
            return True
        else:
            return False
            
def main() -> None:
    config = load_config("config.json")
    h = Highscores(config.highscore_filename)
    h.add("RUBEN", 900)
    h.add("LENNON", 1200)
    h.save()

    h2 = Highscores(config.highscore_filename) 

    h2.load()
    print(h2.entries)

if __name__ == "__main__":
    main()