"""
Warehouse environment: a discrete grid with shelves, a conveyor input zone,
and labeled destination bins. The robot has full observability of the grid.

Grid cell types:
  0  - empty floor (walkable)
  1  - shelf / wall (blocked)
  S  - conveyor spawn point (where packages appear)
  A/B/C/D - destination bins for each package category
"""

import random
from environment.package import Package, DESTINATIONS

GRID_ROWS = 10
GRID_COLS = 11

# Conveyor input position (top-left area)
CONVEYOR_POS = (0, 0)


def build_grid():
    """
    Returns the base warehouse grid.
    0 = walkable floor
    1 = shelf (blocked)

    Layout:
      - Shelves run horizontally across rows 2, 4, 6 (columns 1-8)
      - Bins are fixed on the right column (col 9) at rows 1, 3, 5, 7
      - Conveyor is at (0, 0)
      - Aisles at rows 1, 3, 5, 7, 9 allow robot to navigate
    """
    grid = [[0] * GRID_COLS for _ in range(GRID_ROWS)]

    # Place shelves (blocked cells)
    shelf_rows = [2, 4, 6]
    for r in shelf_rows:
        for c in range(1, 9):
            grid[r][c] = 1

    return grid


def get_bin_positions():
    """Returns a dict mapping label -> (row, col) for each destination bin."""
    return dict(DESTINATIONS)


def spawn_package():
    """Randomly creates a package at the conveyor input."""
    label = random.choice(list(DESTINATIONS.keys()))
    return Package(label)
