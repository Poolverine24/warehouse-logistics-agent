# Person B — Visualization & Animation (paste this into Claude Code)

**You own:** `src/agent.py`, `src/visualize.py`
**Do not edit:** `src/grid.py`, `src/astar.py`, `main.py` (teammates own those)

---

## Prompt to paste

I'm building the visualization layer for a university AI hackathon project:
an autonomous warehouse forklift that uses A* search to pick up a package and
deliver it to a loading bay on a 2D grid with static shelf obstacles. I'm
using **pygame-ce** (not stock pygame — on Python 3.14 stock pygame's font
module has a circular-import bug; pygame-ce is a drop-in replacement with the
same `import pygame` API).

I own two files: `src/agent.py` and `src/visualize.py`. Teammates are
independently building the search core and the main loop against a fixed
interface, so my signatures must match this contract exactly:

```python
# src/agent.py
class AnimatedAgent:
    # attributes: pos (float x,y tuple), has_package (bool), moving (property)
    def __init__(self, start_cell, frames_per_step=14)
    def set_path(self, path)   # path = list of (x,y) grid cells
    def tick(self)             # advance one frame

# src/visualize.py
class Renderer:
    def __init__(self, grid)
    def draw(self, state)      # state is a dict, keys listed below
```

The `state` dict passed to `draw()` has these keys:
- `explored`: set of (x,y) cells A* has expanded so far — shade them
- `path`: list of (x,y) or None — the final optimal path, draw as a line
- `agent_pos`: (float, float) interpolated position
- `has_package`: bool — draw a small crate on the forklift when True
- `phase`: str, e.g. "SEARCHING -> PACKAGE"
- `nodes_expanded`: int
- `path_cost`: int or "-"
- `elapsed`: float seconds
- `feed_lines`: list[str] — recent log lines to show in an on-screen feed

The `Grid` object I'm given has: `width`, `height`, `obstacles` (a set of
(x,y)), `start`, `package`, `bay`.

Requirements:

**Agent animation** — the forklift must move *smoothly* between cells, not
teleport. Interpolate its position over ~14 frames per step. Expose `moving`
as a property that's True while there are still steps left in the path.

**Renderer layout** — a single window containing:
1. Title bar with the project name and "A* Search | Manhattan Heuristic".
2. The grid: alternating checkerboard floor tiles, shelf cells drawn as
   distinct blocks, expanded/explored cells tinted with a translucent
   overlay, the final path drawn as a bright polyline, and labelled markers
   for Start / Package / Bay.
3. A right-hand HUD sidebar showing phase, nodes expanded, path cost, and
   elapsed time, plus a colour legend explaining every element on screen.
4. A "LIVE DECISION LOG" panel across the bottom rendering `feed_lines` in a
   monospace font, with the most recent line highlighted in an accent colour
   and prefixed with `>`.

**Design** — please make this look genuinely good, not default-pygame
primary colours. Use a dark, muted warehouse palette (deep charcoal
background, warm amber/brown shelves, cool blue for explored cells, a bright
accent for the path). Every colour should live in one `COLORS` dict at the
top of the file so it's easy to retune.

Since the search core and main loop don't exist yet on my machine, please
also write a small `demo_visuals.py` at the repo root that fakes a `Grid` and
a hardcoded path so I can run and iterate on the visuals standalone. Run it
and show me a screenshot so I can check how it looks.

---

## When done

```bash
git add src/agent.py src/visualize.py demo_visuals.py
git commit -m "Add Pygame renderer, HUD sidebar, and smooth forklift animation"
git push
```
