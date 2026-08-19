# Warehouse Logistics Agent — A* Search

**AI Express Hackathon — Track 1 (Unit 2: Informed Search)**

An autonomous forklift that plans and animates an optimal route through a grid
warehouse with static shelf obstacles, using **A\* search with a
Manhattan-distance heuristic** `h(n) = |x1-x2| + |y1-y2|`. It navigates to a
package, picks it up, then delivers it to a loading bay.

## Team

| Person | Role | Owns | GitHub |
|---|---|---|---|
| _[name]_ | Search algorithm | `src/grid.py`, `src/astar.py` | |
| _[name]_ | Visualization | `src/agent.py`, `src/visualize.py` | |
| _[name]_ | Integration & docs | `src/logger_config.py`, `main.py`, docs | |

## Status

| Component | Owner | State |
|---|---|---|
| Grid + A\* search | A | ⬜ not started |
| Renderer + animation | B | ✅ done |
| Logging + main loop + docs | C | ⬜ not started |

## Start here if you're joining

1. Read [`00_SHARED_CONTRACT.md`](00_SHARED_CONTRACT.md) — the interface all
   three components agree on. Do this before writing anything.
2. Open your prompt in [`docs/handoff/`](docs/handoff/) and follow it.
3. See [`docs/handoff/README_TEAM_PLAN.md`](docs/handoff/README_TEAM_PLAN.md)
   for the overall plan and deliverables checklist.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Use `pygame-ce`, not stock `pygame`.** On Python 3.14, stock pygame 2.6.1
has a broken `font` module (circular import) that crashes on
`pygame.font.SysFont`. `pygame-ce` is the maintained fork with an identical
`import pygame` API. Already pinned in `requirements.txt`.

## Running

The visualization layer can be run standalone against a fake grid and path,
before the search core exists:

```bash
python demo_visuals.py
```

Once all three components land, the full demo is:

```bash
python main.py
```

## Deliverables

- [x] Renderer with live grid, HUD metrics, and on-screen decision log
- [ ] A\* search with Manhattan heuristic
- [ ] Integrated `main.py` logging total path cost and expanded nodes
- [ ] Commits from all three members
- [ ] 60–90s screen recording
- [ ] `SUMMARY.pdf` (one page, repo root)
