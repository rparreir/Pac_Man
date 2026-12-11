"""Turn the key words from Graphics.key_input into engine directions."""

from pacman.engine.maze import Direction


KEY_TO_DIRECTION = {"up": Direction.NORTH,
                    "down": Direction.SOUTH,
                    "left": Direction.WEST,
                    "right": Direction.EAST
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
