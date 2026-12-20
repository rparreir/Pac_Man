import sys


def main() -> None:
    """Launch the game, catching missing environment dependencies cleanly."""
    try:
        from pacman.app import run_cli
    except ModuleNotFoundError as exc:
        print(
            f"Error: Missing dependency '{exc.name}'. "
            "Activate the virtual environment ('source .venv/bin/activate') "
            "or run 'make run'.",
            file=sys.stderr,
        )
        sys.exit(1)

    run_cli(sys.argv[1:])


if __name__ == "__main__":
    main()
