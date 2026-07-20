"""
Robot agent for the warehouse simulation.

PEAS mapping:
  Sensors   : current position, adjacent cell contents, held package label, bin locations
  Actuators : move(direction), pick_up(package), drop(package)
  Performance tracked externally by metrics/tracker.py
"""

from agent.pathfinder import astar
from environment.warehouse import CONVEYOR_POS


class Robot:
    def __init__(self, grid, bin_positions):
        """
        Args:
            grid          : 2D warehouse grid (0 = floor, 1 = shelf)
            bin_positions : dict mapping label -> (row, col)
        """
        self.grid = grid
        self.bin_positions = bin_positions
        self.position = CONVEYOR_POS   # Robot starts at the conveyor
        self.holding = None            # Currently held Package or None
        self.steps = 0                 # Total steps taken this run

    # ------------------------------------------------------------------
    # Sensors
    # ------------------------------------------------------------------

    def perceive(self):
        """
        Returns the robot's current percept as a dictionary.
        Represents everything the robot can observe at this moment.
        """
        r, c = self.position
        rows = len(self.grid)
        cols = len(self.grid[0])

        adjacent = {}
        for name, (dr, dc) in [("N", (-1,0)), ("S", (1,0)), ("W", (0,-1)), ("E", (0,1))]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                adjacent[name] = self.grid[nr][nc]
            else:
                adjacent[name] = "wall"

        return {
            "position": self.position,
            "holding": self.holding.label if self.holding else None,
            "adjacent_cells": adjacent,
            "bin_locations": self.bin_positions,
        }

    # ------------------------------------------------------------------
    # Actuators
    # ------------------------------------------------------------------

    def move_along_path(self, path, callback=None):
        """
        Moves the robot along a pre-computed A* path one cell at a time.
        Calls callback(robot) after each step if provided (used for visualization).
        """
        for cell in path[1:]:   # path[0] is current position
            self.position = cell
            self.steps += 1
            if callback:
                callback(self)

    def pick_up(self, package):
        """Picks up a package from the conveyor."""
        if self.holding is not None:
            raise RuntimeError("Robot is already holding a package.")
        self.holding = package

    def drop(self):
        """Drops the currently held package at the current position."""
        if self.holding is None:
            raise RuntimeError("Robot has nothing to drop.")
        dropped = self.holding
        self.holding = None
        return dropped

    # ------------------------------------------------------------------
    # High-level task execution
    # ------------------------------------------------------------------

    def deliver(self, package, callback=None):
        """
        Full delivery cycle:
          1. Navigate from current position to conveyor (if not already there)
          2. Pick up the package
          3. Navigate to the correct destination bin
          4. Drop the package
          5. Return the delivery result dict for the metrics tracker

        Args:
            package  : Package instance to deliver
            callback : optional function(robot) called after every move step

        Returns:
            dict with delivery outcome data
        """
        # Step 1: Go to conveyor to pick up
        if self.position != CONVEYOR_POS:
            path_to_conveyor = astar(self.grid, self.position, CONVEYOR_POS)
            self.move_along_path(path_to_conveyor, callback)

        # Step 2: Pick up
        self.pick_up(package)

        # Step 3: Navigate to destination bin
        destination = self.bin_positions[package.label]
        path_to_bin = astar(self.grid, self.position, destination)
        self.move_along_path(path_to_bin, callback)

        # Step 4: Drop at bin
        at_correct_bin = (self.position == destination)
        self.drop()

        return {
            "label": package.label,
            "destination": destination,
            "arrived_at": self.position,
            "correct": at_correct_bin,
            "steps_this_delivery": len(path_to_bin) - 1,
        }
