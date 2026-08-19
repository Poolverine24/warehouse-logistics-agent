# Shared Interface Contract — read this first

All three components must agree on these signatures. Do not change them
without telling the other two, or the pieces won't fit together.

## Grid (built by Person A, used by B and C)

```python
class Grid:
    width: int          # number of columns
    height: int         # number of rows
    obstacles: set      # set of (x, y) tuples that are shelves
    start: tuple        # (x, y)
    package: tuple      # (x, y)
    bay: tuple          # (x, y)

    def is_free(self, pos: tuple) -> bool: ...
    def neighbors(self, pos: tuple) -> list[tuple]: ...   # 4-connected, free cells only
```

## A* search (built by Person A, used by C)

```python
def manhattan(a: tuple, b: tuple) -> int: ...

def astar_events(grid, start, goal):
    """Generator. Yields, in order:
         ("expand", node, g, h, f)      -- once per node popped from the open set
         ("result", path, cost, expanded_count)   -- exactly once, last
       path is a list of (x, y) from start to goal inclusive, or None if unreachable.
    """
```

## Agent (built by Person B, used by C)

```python
class AnimatedAgent:
    pos: tuple          # float (x, y) in CELL units -- interpolated, for smooth drawing
    has_package: bool   # set by main.py; renderer draws a crate when True
    moving: bool        # property: True while still walking the path

    def __init__(self, start_cell: tuple, frames_per_step: int = 14): ...
    def set_path(self, path: list[tuple]) -> None: ...
    def tick(self) -> None: ...   # advance one frame of animation
```

## Renderer (built by Person B, used by C)

```python
class Renderer:
    def __init__(self, grid): ...
    def draw(self, state: dict) -> None: ...
```

`state` dict keys the renderer must handle:

| key | type | meaning |
|---|---|---|
| `explored` | `set` of `(x,y)` | cells A* has expanded so far — shade these |
| `path` | `list` of `(x,y)` or `None` | final optimal path — draw as a line |
| `agent_pos` | `(float, float)` | interpolated agent position |
| `has_package` | `bool` | draw crate on the forklift |
| `phase` | `str` | e.g. `"SEARCHING -> PACKAGE"` |
| `nodes_expanded` | `int` | HUD counter |
| `path_cost` | `int` or `"-"` | HUD counter |
| `elapsed` | `float` | seconds, HUD |
| `feed_lines` | `list[str]` | recent log lines for the on-screen live feed |

## Logging (built by Person C, used by C)

```python
def setup_logger(feed_capacity: int = 14):
    """Returns (logger, feed). feed.lines() -> list[str] of recent messages."""
```

## Agreed constants

- Grid is 4-connected (no diagonals), uniform step cost of **1**.
- Heuristic is Manhattan distance: `h(n) = |x1-x2| + |y1-y2|`.
- The trip is two sequential A* searches: `start -> package`, then `package -> bay`.
