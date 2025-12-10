from game import run
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    """Entry point of the application."""
    run()


if __name__ == "__main__":
    main()
