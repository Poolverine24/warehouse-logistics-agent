# Team Split Plan — Warehouse Logistics Agent (Track 1)

## How this works

The project splits into three components that can be built **in parallel**,
because all three agree in advance on the interfaces in
[`00_SHARED_CONTRACT.md`](00_SHARED_CONTRACT.md). Each person builds their
own files and pushes their own commits.

| Person | Owns | Prompt |
|---|---|---|
| **A** | `src/grid.py`, `src/astar.py`, `tests/test_astar.py` | [`PROMPT_A_algorithm.md`](PROMPT_A_algorithm.md) |
| **B** | `src/agent.py`, `src/visualize.py`, `demo_visuals.py` | [`PROMPT_B_visuals.md`](PROMPT_B_visuals.md) |
| **C** | `src/logger_config.py`, `main.py`, `README.md`, `SUMMARY.pdf` | [`PROMPT_C_integration.md`](PROMPT_C_integration.md) |

Nobody edits anyone else's files. That's what keeps the merges clean and the
commit history clearly attributable to three people.

## Order of operations

1. **Everyone**: read `00_SHARED_CONTRACT.md` first. Five minutes here saves
   a painful merge later.
2. One person creates the repo and pushes the skeleton (contract file,
   `requirements.txt`, `.gitignore`, empty `src/`). Everyone else clones.
3. **A, B, C work simultaneously** — the contract means B can build the
   renderer against a fake grid, and C can write the loop before A finishes,
   without anyone blocking.
4. **C integrates last.** C is the one who discovers whether the pieces
   actually fit, so C should expect a round of "hey, your function returns a
   tuple but I expected a list" with A and B. Budget time for this.
5. Record the video, finish `SUMMARY.pdf`, push.

## Setup (everyone runs this after cloning)

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Important environment note

Use **`pygame-ce`**, not stock `pygame`. On Python 3.14, stock pygame 2.6.1
has a broken `font` module (circular import) that crashes on
`pygame.font.SysFont`. `pygame-ce` is the maintained community fork with an
identical `import pygame` API, so no code changes are needed. This is already
pinned in `requirements.txt` — just don't "helpfully" swap it back.

## Deliverables checklist

- [ ] Working `python main.py` — animated agent, live logs
- [ ] Public GitHub repo with README and setup instructions
- [ ] Commits from all three members
- [ ] 60–90 second screen recording (grid window + terminal side by side)
      — first 15s: names, repo link, track, setup; middle: live demo;
      final 15s: metrics
- [ ] `SUMMARY.pdf` — one page, at repo root
