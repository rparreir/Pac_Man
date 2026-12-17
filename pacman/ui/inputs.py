"""Turn the key words from Graphics.key_input into engine values.

Direction words become a ``Direction`` for the player, and the cheat keys
"1" to "6" become a ``CheatType`` for ``GameEngine.cheat``.
"""

from pacman.engine.maze import Direction
from pacman.engine.game import CheatType


KEY_TO_DIRECTION = {"up": Direction.NORTH,
                    "down": Direction.SOUTH,
                    "left": Direction.WEST,
                    "right": Direction.EAST
                    }

CHEATS_KEY = {
                "1": CheatType.INVINCIBILITY,
                "2": CheatType.SKIP_LEVEL,
                "3": CheatType.FREEZE_GHOSTS,
                "4": CheatType.EXTRA_LIFE,
                "5": CheatType.SPEED_BOOST,
                "6": CheatType.EDIBLE_GHOSTS
              }


def key_to_direction_converter(key_list: list[str]) -> Direction | None:
    """Return the direction of the first direction word in the list.

    Words that are not directions, such as "pause" or "quit", are skipped.
    The list is only read, so the caller can still handle those words.

    Args:
        key_list: The words that Graphics.key_input returned this frame.

    Returns:
        The Direction of the first direction word, or None if there is none.
    """
    for key in key_list:
        if key in KEY_TO_DIRECTION:
            return KEY_TO_DIRECTION[key]
    return None


def cheat_key_converter(key_list: list[str]) -> CheatType | None:
    """Return the cheat of the first cheat key ("1" to "6") in the list.

    Words that are not cheat keys, such as "up" or "pause", are skipped.
    The list is only read, so the caller can still handle those words.

    Args:
        key_list: The words that Graphics.key_input returned this frame.

    Returns:
        The CheatType of the first cheat key, or None if there is none.
    """
    for key in key_list:
        if key in CHEATS_KEY:
            return CHEATS_KEY[key]
    return None
