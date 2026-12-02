"""Public entry point for Echoes of the Hollow."""
import sys
from pathlib import Path

# The bundled Windows runtime uses an isolated import path. Add this source
# directory explicitly so the ``game`` package is found when Play.cmd runs it.
source_directory = str(Path(__file__).resolve().parent)
if source_directory not in sys.path:
    sys.path.insert(0, source_directory)

from game.main import main, pygame


if __name__ == "__main__":
    try:
        main()
    finally:
        pygame.quit()
