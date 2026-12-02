"""Persistent top 10 highscore table stored in a JSON file.

The file has the form ``{"highscores": [{"name": ..., "score": ...}]}``.
A missing or damaged file never crashes the game: the table starts empty
or keeps only the valid entries, and the next save writes a clean file.
"""
import json
import logging
import tempfile
from pathlib import Path


logger = logging.getLogger(__name__)


class Highscores():
    """Top 10 table of player names and scores.

    Attributes:
        entries: Up to 10 ``{"name": str, "score": int}`` dicts, sorted
            from the highest score to the lowest.
        path: Path of the JSON file used by ``load`` and ``save``.
    """

    def __init__(self, path: str) -> None:
        """Create an empty table bound to a JSON file.

        Args:
            path: Path of the highscores file (it may not exist yet).
        """
        self.entries: list = []
        self.path = path

    def save(self) -> None:
        """Write the table to the JSON file, creating its folder if needed.

        A write error is logged as a warning and never raised.
        """
        try:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "w", encoding="utf-8") as file:
                json.dump({"highscores": self.entries}, file, indent=2)
        except OSError as exc:
            logger.warning(
                "Could not save highscores to '%s': %s", self.path, exc
            )

    def load(self) -> None:
        """Read the table from the JSON file.

        A missing file leaves the table empty without a warning. A broken
        or badly shaped file is logged as a warning and leaves the table
        empty. Invalid entries are skipped with a warning, and the rest is
        sorted and trimmed to the top 10.
        """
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
        """Add a result and keep only the top 10.

        Args:
            name: Player name (1 to 10 letters, digits or spaces).
            score: Non-negative integer score.

        Returns:
            True if the result is valid and made it into the top 10,
            False otherwise.
        """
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

    def validation(self, name: object, score: object) -> bool:
        """Check whether a name and a score follow the subject rules.

        The name must be a non-blank string of at most 10 ASCII letters,
        digits or spaces. The score must be a non-negative int (a bool is
        rejected).

        Args:
            name: Value to check as a player name.
            score: Value to check as a score.

        Returns:
            True if both are valid, False otherwise.
        """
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
    """Manual test: run with ``python -m pacman.highscores``.

    Uses a temporary file, so the real highscores file is never touched.
    """
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "highscores.json"
        h = Highscores(str(path))
        h.add("RUBEN", 900)
        h.add("LEIA", 200)
        h.add("PETRA", 500)
        h.add("MEL", 800)
        h.add("FILIPA", 1100)
        h.add("SARA", 100)
        h.add("FATIMA", 110)
        h.add("PAC-MAN", 1400)
        h.add("Ze", 1)
        h.add("POVINHO", 500)
        h.add("TEST", 600)
        h.save()
        h2 = Highscores(str(path))
        h2.load()
        print(h2.entries)


if __name__ == "__main__":
    main()
