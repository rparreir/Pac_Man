import json
import logging
from pacman.engine import load_config
from pathlib import Path


logger = logging.getLogger(__name__)


class Highscores():
    def __init__(self, path):
        self.entries: list = []
        self.path = path

    def save(self):
        try:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump({"highscores": self.entries}, file, indent=2)
        except OSError as exc:
            logger.warning(
                "Could not save highscores to '%s': %s", self.path, exc
            )

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as file:
                data = json.load(file)
            self.entries = [
                {"name": e["name"], "score": e["score"]}
                for e in data["highscores"]
                if isinstance(e, dict)
                and self.validation(e.get("name"), e.get("score"))
            ]
        except FileNotFoundError:
            logger.debug(
                "No highscores file at '%s', starting empty", self.path
            )
            return
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
            logger.warning(
                "Could not load highscores '%s': %s", self.path, exc
            )
            return
        if len(self.entries) < len(data["highscores"]):
            logger.warning(
                "Ignored invalid highscore entries in '%s'", self.path
            )
        self.entries.sort(key=lambda e: e["score"], reverse=True)
        self.entries = self.entries[:10]

    def add(self, name: str, score: int) -> bool:
        if not self.validation(name, score):
            return False

        entry = {"name": name, "score": score}
        self.entries.append(entry)
        self.entries.sort(key=lambda e: e["score"], reverse=True)
        self.entries = self.entries[:10]
        for e in self.entries:
            if e is entry:
                return True
        return False

    def validation(self, name: str, score: int) -> bool:
        if not isinstance(name, str):
            return False
        if not name.strip():
            return False
        if len(name) > 10:
            return False
        for char in name:
            if not ((char.isascii() and char.isalnum()) or char == " "):
                return False
        if isinstance(score, bool) or not isinstance(score, int):
            return False
        if score < 0:
            return False
        return True


def main() -> None:
    config = load_config("config.json")
    h = Highscores(config.highscore_filename)
    h.add("RUBEN", 900)
    h.add("LENNON", 1200)
    h.add("LEIA", 200)
    h.add("PETRA", 500)
    h.add("MEL", 800)
    h.add("FILIPA", 1100)
    h.add("SARA", 100)
    h.add("FATIMA", 110)
    h.add("PAC-MAN", 1400)
    h.add("Ze", 1)
    h.add("POVINHO", 500)
    h.save()

    h2 = Highscores(config.highscore_filename)

    h2.load()
    print(h2.entries)


if __name__ == "__main__":
    main()
