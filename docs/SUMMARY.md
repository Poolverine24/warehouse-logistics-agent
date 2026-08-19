# AI Express Hackathon — Technical Summary Sheet

## Header & Team Info

| | |
|---|---|
| Course Code | `<COURSE CODE>` |
| Group ID | 5 |
| Team Members | Lucky Bohra N (2441664), Neel Vikram Jadhav (2441636), Shreyas V (2441656) |
| Selected Track | Track 1 — Warehouse Logistics Agent (Unit 2, Informed Search) |
| GitHub Repository | https://github.com/Poolverine24/warehouse-logistics-agent |

## PEAS Framework Matrix

| | |
|---|---|
| **Performance Measure** | Minimize total path cost (steps) and total nodes expanded across both legs of the delivery; complete the pickup-then-deliver run without colliding with shelf obstacles |
| **Environment** | 12×8 grid warehouse with static shelf obstacles — fully observable, deterministic, static, discrete, single-agent |
| **Actuators** | Move Up / Down / Left / Right one grid cell; pick up the package; deliver it at the bay |
| **Sensors** | Full grid map (shelf layout), current position, package coordinates, loading-bay coordinates |

## Core Algorithmic Formulation

The trip is two sequential, independently-optimal A\* searches: **start → package**,
then **package → bay**.

- **State space:** `S = {(x, y) : 0 ≤ x < W, 0 ≤ y < H, (x, y) is not a shelf cell}`,
  4-connected movement (no diagonals)
- **Initial state:** Leg 1 — the forklift's start cell. Leg 2 — the package cell,
  once leg 1 completes and the package is picked up.
- **Goal test:** Leg 1 — `(x, y) == package`. Leg 2 — `(x, y) == bay`.
- **Path cost:** `g(n)` = number of moves taken from the leg's start (uniform step
  cost of 1 per move)
- **Heuristic:** `h(n) = |x − x_goal| + |y − y_goal|` (Manhattan distance) —
  admissible and consistent on a 4-connected, uniform-cost grid, which is what
  guarantees A\* returns the optimal path on each leg
- **Evaluation function:** `f(n) = g(n) + h(n)`, expanded via a binary-heap
  priority queue with a monotonic tie-breaking counter (so ties on `f` never
  compare coordinate tuples directly); stale heap entries for already-expanded
  nodes are skipped when popped

## Complexity Analysis

| | Theoretical | Observed (12×8 grid, 52 free cells) |
|---|---|---|
| Time Complexity | `O(b^d)` generally (`b` = 4 branching factor); bounded by `O(E log V) ≈ O(V log V)` with a binary-heap priority queue, `V` = free cells, `E ≈ 4V` | Leg 1 (start→package): 24 nodes expanded, ≈0.09 ms. Leg 2 (package→bay): 34 nodes expanded, ≈0.09 ms |
| Space Complexity | `O(V)` for the open/closed sets and g-score table | Peak open/closed sets ≤ 52 entries per leg |
| Path Optimality | Optimal on each leg, since `h(n)` is admissible & consistent | Leg 1 cost 14, Leg 2 cost 15 → **total path cost 29**, **total nodes expanded 58**, total search time ≈0.18 ms |

*Note: replace `<COURSE CODE>` with the actual course code before submitting.*
