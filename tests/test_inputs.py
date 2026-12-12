"""Manual check of key_to_direction_converter: prints OK or FALHOU."""

from pacman.engine.maze import Direction
from pacman.ui.inputs import key_to_direction_converter


def main() -> None:
    """Run every case and print the result next to the expected one."""
    tests = [
        (["up"], Direction.NORTH),
        (["down"], Direction.SOUTH),
        (["left"], Direction.WEST),
        (["right"], Direction.EAST),
        (["pause"], None),
        (["quit"], None),
        (["lixo"], None),
        ([], None),
        (["pause", "left"], Direction.WEST),
        (["lixo", "down"], Direction.SOUTH),
        (["up", "left"], Direction.NORTH),
        (["quit", "pause", "lixo"], None),
    ]

    for key_list, expected in tests:
        result = key_to_direction_converter(key_list)
        status = "OK" if result == expected else "FALHOU"
        print(f"{status:6} {str(key_list):27} -> {result!r}"
              f"  (esperado: {expected!r})")


main()
