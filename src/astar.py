"""A* search core.

Exposed as a generator so a caller can animate the search frontier as it
grows instead of only ever seeing the finished path.
"""

import heapq


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar_events(grid, start, goal):
    """Runs A* from start to goal on the given grid.

    Yields, in order:
        ("expand", node, g, h, f)                  once per node popped from the open set
        ("result", path, cost, expanded_count)      exactly once, last

    f(n) = g(n) + h(n): g is steps taken so far, h is the Manhattan distance
    heuristic. On a 4-connected grid with uniform step cost 1 that heuristic
    is admissible and consistent, so the first time `goal` is popped its
    g-score is already optimal.
    """
    counter = 0
    open_heap = [(manhattan(start, goal), counter, start)]
    g_score = {start: 0}
    came_from = {}
    closed = set()
    expanded_count = 0

    while open_heap:
        f, _, current = heapq.heappop(open_heap)

        if current in closed:
            continue  # stale entry -- a cheaper path to this node was already expanded
        closed.add(current)
        expanded_count += 1

        g = g_score[current]
        h = manhattan(current, goal)
        yield ("expand", current, g, h, f)

        if current == goal:
            yield ("result", _reconstruct_path(came_from, current), g, expanded_count)
            return

        for neighbor in grid.neighbors(current):
            tentative_g = g + 1
            if tentative_g < g_score.get(neighbor, float("inf")):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                counter += 1
                heapq.heappush(
                    open_heap,
                    (tentative_g + manhattan(neighbor, goal), counter, neighbor),
                )

    yield ("result", None, None, expanded_count)


def _reconstruct_path(came_from, current):
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
