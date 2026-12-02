"""Campaign-level state and level transitions.

The rendering loop still receives the currently active grid, décor, and enemy
list directly. This object owns the persistent versions of those level states
so transitions no longer depend on a collection of unrelated module globals.
"""
from dataclasses import dataclass
from typing import Any


@dataclass
class LevelState:
    grid: list[list[str]]
    decor: Any
    enemies: list[Any]


class GameSession:
    def __init__(self):
        self.reset()

    def reset(self):
        self.level = 1
        self.basement: LevelState | None = None
        self.garden: Any | None = None
        self.garden_level: LevelState | None = None
        self.forest: Any | None = None
        self.forest_level: LevelState | None = None
        self.forest_resident: Any | None = None

    def store_basement(self, grid, decor, enemies):
        self.basement = LevelState(grid, decor, enemies)

    def store_garden(self, garden, decor, enemies):
        self.garden = garden
        self.garden_level = LevelState(garden.grille, decor, enemies)

    def store_forest(self, forest, decor, enemies, resident):
        self.forest = forest
        self.forest_level = LevelState(forest.grille, decor, enemies)
        self.forest_resident = resident

    def activate(self, destination):
        states = {
            "basement": (1, self.basement),
            "garden": (2, self.garden_level),
            "forest": (3, self.forest_level),
        }
        level, state = states[destination]
        if state is None:
            raise RuntimeError(f"Level '{destination}' has not been prepared.")
        self.level = level
        return state
