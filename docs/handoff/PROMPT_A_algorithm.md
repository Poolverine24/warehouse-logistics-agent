# Person A — Search Algorithm (paste this into Claude Code)

**You own:** `src/grid.py`, `src/astar.py`
**Do not edit:** `src/visualize.py`, `src/agent.py`, `main.py` (teammates own those)

---

## Prompt to paste

I'm building the search core for a university AI hackathon project: an
autonomous warehouse forklift that uses A* search to pick up a package and
deliver it to a loading bay on a 2D grid with static shelf obstacles.

I own two files: `src/grid.py` and `src/astar.py`. My teammates are
independently building the Pygame visualization and the main loop against a
fixed interface, so my signatures must match this contract exactly:

```python
# src/grid.py
class Grid:
    # attributes: width, height, obstacles (set of (x,y)), start, package, bay
    def is_free(self, pos) -> bool
    def neighbors(self, pos) -> list   # 4-connected, in-bounds, non-obstacle

# src/astar.py
def manhattan(a, b) -> int
def astar_events(grid, start, goal)
    # GENERATOR. Yields ("expand", node, g, h, f) once per node popped from
    # the open set, then finally ("result", path, cost, expanded_count).
    # path is a list of (x,y) start->goal inclusive, or None if unreachable.
```

Requirements:
- A* with a binary heap (`heapq`) open set and `f(n) = g(n) + h(n)`.
- Manhattan distance heuristic: `h(n) = |x1-x2| + |y1-y2|`.
- Uniform step cost of 1, 4-connected movement, no diagonals.
- Handle stale heap entries correctly (a node can be pushed more than once
  with different costs — skip it if already expanded).
- Use a monotonic tie-breaking counter in the heap tuple so it never tries to
  compare two coordinate tuples when f-values tie.
- Must yield each expansion as it happens (that's why it's a generator) so
  the UI can animate the search — don't just return the final path.
- The grid should be about 12 wide by 8 tall, with two horizontal shelf bands
  that each have a single-column gap, so the forklift is forced to route
  through specific aisles rather than moving in a straight line. Define the
  layout as a list of strings where `#` is a shelf and `.` is free floor.

Please also write a short test script `tests/test_astar.py` (plain asserts,
no framework needed) that verifies:
1. On an empty grid with no obstacles, the returned path cost equals the
   Manhattan distance between start and goal.
2. A goal completely walled off by obstacles returns `path is None`.
3. The returned path is contiguous — every consecutive pair of cells differs
   by exactly one step — and never passes through an obstacle.

Run the tests and show me they pass.

---

## When done

```bash
git add src/grid.py src/astar.py tests/test_astar.py
git commit -m "Implement grid environment and A* search with Manhattan heuristic"
git push
```
