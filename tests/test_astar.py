"""Plain-assert tests for the A* search core (no test framework needed).

Run directly:
    python tests/test_astar.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.astar import astar_events, manhattan
from src.grid import Grid


def run_search(grid, start, goal):
    """Drains the generator, returning (path, cost, expanded_count)."""
    path = cost = expanded = None
    for event in astar_events(grid, start, goal):
        if event[0] == "result":
            _, path, cost, expanded = event
    return path, cost, expanded


def test_optimal_cost_on_empty_grid():
    layout = ["." * 10 for _ in range(6)]
    grid = Grid(layout=layout, start=(0, 0), package=(9, 5), bay=(0, 5))

    path, cost, _ = run_search(grid, grid.start, grid.package)

    assert path is not None
    assert cost == manhattan(grid.start, grid.package)
    print("test_optimal_cost_on_empty_grid: PASS")


def test_walled_off_goal_is_unreachable():
    layout = [
        ".....",
        ".###.",
        ".#.#.",
        ".###.",
        ".....",
    ]
    # (2, 2) sits in a sealed 1-cell room, boxed in on all four sides.
    grid = Grid(layout=layout, start=(0, 0), package=(4, 4), bay=(2, 2))

    path, cost, _ = run_search(grid, grid.start, grid.bay)

    assert path is None
    print("test_walled_off_goal_is_unreachable: PASS")


def test_path_is_contiguous_and_avoids_obstacles():
    grid = Grid()  # default warehouse layout, with shelf obstacles

    path, cost, _ = run_search(grid, grid.start, grid.package)

    assert path is not None
    assert path[0] == grid.start
    assert path[-1] == grid.package
    for a, b in zip(path, path[1:]):
        assert manhattan(a, b) == 1, f"non-adjacent step {a} -> {b}"
    for cell in path:
        assert cell not in grid.obstacles, f"path passes through obstacle {cell}"
    print("test_path_is_contiguous_and_avoids_obstacles: PASS")


if __name__ == "__main__":
    test_optimal_cost_on_empty_grid()
    test_walled_off_goal_is_unreachable()
    test_path_is_contiguous_and_avoids_obstacles()
    print("All tests passed.")
