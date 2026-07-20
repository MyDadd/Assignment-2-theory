"""
A* pathfinding for the warehouse robot.

The robot moves in four directions (N, S, E, W) on a discrete grid.
Shelves (value = 1) are treated as impassable obstacles.
"""

import heapq


def heuristic(a, b):
    """Manhattan distance heuristic — admissible for a 4-direction grid."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid, start, goal):
    """
    Finds the shortest path from start to goal on the grid using A*.

    Args:
        grid  : 2D list where 0 = walkable, 1 = blocked
        start : (row, col) tuple
        goal  : (row, col) tuple

    Returns:
        List of (row, col) tuples representing the path from start to goal,
        inclusive of both endpoints. Returns an empty list if no path exists.
    """
    rows = len(grid)
    cols = len(grid[0])

    # Priority queue entries: (f_score, (row, col))
    open_heap = []
    heapq.heappush(open_heap, (0 + heuristic(start, goal), start))

    came_from = {}
    g_score = {start: 0}

    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # N, S, W, E

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current == goal:
            # Reconstruct path
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path

        for dr, dc in directions:
            neighbor = (current[0] + dr, current[1] + dc)
            r, c = neighbor

            # Bounds check
            if not (0 <= r < rows and 0 <= c < cols):
                continue

            # Obstacle check — goal cell may be a bin marker, treat as walkable
            if grid[r][c] == 1 and neighbor != goal:
                continue

            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                f = tentative_g + heuristic(neighbor, goal)
                heapq.heappush(open_heap, (f, neighbor))

    return []  # No path found
