# Person C — Logging, Integration & Docs (paste this into Claude Code)

**You own:** `src/logger_config.py`, `main.py`, `README.md`, `docs/SUMMARY.md`
**Do not edit:** `src/grid.py`, `src/astar.py`, `src/visualize.py`, `src/agent.py`

You are the integrator — you're the one who finds out whether the three
pieces actually fit together, so expect to coordinate with A and B at the end.

---

## Prompt to paste

I'm building the logging and integration layer for a university AI hackathon
project: an autonomous warehouse forklift that uses A* search to pick up a
package and deliver it to a loading bay on a 2D grid with static shelf
obstacles. We use **pygame-ce** (not stock pygame — on Python 3.14 stock
pygame's font module has a circular-import bug).

I own `src/logger_config.py` and `main.py`. Teammates own the search core and
the renderer; I consume them through this fixed interface:

```python
# From teammate A:
Grid()                       # attrs: width, height, obstacles, start, package, bay
astar_events(grid, start, goal)
  # generator yielding ("expand", node, g, h, f) per expansion,
  # then ("result", path, cost, expanded_count) once at the end

# From teammate B:
AnimatedAgent(start_cell)    # .pos, .has_package, .moving, .set_path(path), .tick()
Renderer(grid)               # .draw(state_dict)
```

### 1. `src/logger_config.py`

Write `setup_logger(feed_capacity=14)` returning `(logger, feed)`:
- Logs go to **two** destinations at once: stdout (timestamped
  `%H:%M:%S [LEVEL] message` format) for the terminal demo, and a custom
  in-memory `logging.Handler` subclass backed by a `collections.deque` with
  `maxlen=feed_capacity`.
- The feed handler exposes `.lines()` returning the recent messages as a list
  of strings, which the renderer displays as an on-screen live log panel.
- Clear existing handlers first so re-running in the same process doesn't
  duplicate output.

### 2. `main.py`

Orchestrate the full delivery in two sequential A* phases —
`start -> package`, then `package -> bay`:

- Drive a 60 FPS pygame loop. During the search phase, step the
  `astar_events` generator and log every expansion as
  `Expand (x, y) g=… h=… f=…`, adding the node to an `explored` set the
  renderer shades on screen. This is what makes the search *visible* rather
  than instant.
- When the result event arrives, log
  `Path found: cost=… nodes_expanded=… search_time=…s`, hand the path to the
  agent, and animate it walking the route.
- Between phases, set `agent.has_package = True` and log the pickup.
- At the end log a `=== DELIVERY COMPLETE ===` block with **total path cost**,
  **total nodes expanded**, and total elapsed time. (Our grading rubric
  explicitly requires logging total path cost and expanded nodes.)
- Every frame, pass the renderer a state dict with keys: `explored`, `path`,
  `agent_pos`, `has_package`, `phase`, `nodes_expanded`, `path_cost`,
  `elapsed`, `feed_lines` (from `feed.lines()`).
- Handle `pygame.QUIT` cleanly. Hold on the final screen until a key or close.
- Auto-save screenshots into `screenshots/` at a few key moments
  (mid-search, path found, final) using `pygame.image.save`.
- Support a headless mode: if `SDL_VIDEODRIVER=dummy` and an env var like
  `WAREHOUSE_AUTOEXIT` are set, run through and exit on its own without
  waiting for input. This makes it testable without a display.

Then run it headlessly and show me the log output so I can confirm the
metrics are correct.

---

## 3. Documentation (do this yourself, not via a prompt)

`README.md` needs: team member names + GitHub handles, the track
(Track 1 — Warehouse Logistics Agent, Unit 2 Informed Search), setup steps
(venv, `pip install -r requirements.txt`, `python main.py`), a screenshot,
project structure, and the video link once it's recorded.

`docs/SUMMARY.md` → export to **`SUMMARY.pdf` at the repo root** (1 mark, and
it must be exactly one page). It needs four sections:

1. **Header** — Course Code, Group ID, all 3 member names, selected track,
   GitHub repo URL.
2. **PEAS matrix** — Performance measure (minimise path cost and nodes
   expanded, deliver without collisions), Environment (12×8 grid warehouse,
   static shelf obstacles — fully observable, deterministic, static,
   discrete, single-agent), Actuators (move up/down/left/right, pick up,
   deliver), Sensors (full grid map, own position, package and bay coords).
3. **Algorithmic formulation** — state space, initial state, goal test, path
   cost (uniform 1 per move), and the heuristic
   `h(n) = |x1-x2| + |y1-y2|`, noting it's admissible and consistent on a
   4-connected uniform-cost grid, which is what guarantees A* returns the
   optimal path.
4. **Complexity** — theoretical `O(b^d)` time and space (b=4), bounded by
   `O(V log V)` with a binary heap on a grid of V free cells, compared
   against your actual observed numbers from a real run.

---

## When done

```bash
git add src/logger_config.py main.py README.md docs/SUMMARY.md SUMMARY.pdf
git commit -m "Add dual-output logging, main integration loop, and technical summary"
git push
```
