#!/usr/bin/env python3
"""Standalone harness for the visualization layer (Person B).

Fakes the Grid and a precomputed path so the renderer and agent animation can
be developed and tuned before the real A* search exists.

    python demo_visuals.py

Set WAREHOUSE_AUTOEXIT=1 (with SDL_VIDEODRIVER=dummy) for a headless run that
saves a screenshot and exits.
"""

import os
import sys
import time

import pygame

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agent import AnimatedAgent
from src.visualize import Renderer

LAYOUT = [
    "............",
    "##.#########",
    "##.#########",
    "............",
    "#########.##",
    "#########.##",
    "............",
    "............",
]


class FakeGrid:
    """Stand-in for Person A's Grid, matching the shared contract."""

    def __init__(self):
        self.height = len(LAYOUT)
        self.width = len(LAYOUT[0])
        self.obstacles = {
            (x, y)
            for y, row in enumerate(LAYOUT)
            for x, ch in enumerate(row)
            if ch == "#"
        }
        self.start = (0, 0)
        self.package = (11, 3)
        self.bay = (0, 7)

    def is_free(self, pos):
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height and pos not in self.obstacles

    def neighbors(self, pos):
        x, y = pos
        return [c for c in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
                if self.is_free(c)]


# Hardcoded stand-in for what A*ll return: start -> package.
FAKE_PATH = ([(x, 0) for x in range(0, 12)]
             + [(11, 1), (11, 2), (11, 3)])

FAKE_LOG = [
    "Warehouse Logistics Agent booting up.",
    "Grid 12x8 | start=(0, 0) package=(11, 3) bay=(0, 7)",
    "--- Phase: SEARCHING -> PACKAGE (from (0, 0) to (11, 3)) ---",
    "Expand (0, 0) g=0 h=14 f=14",
    "Expand (1, 0) g=1 h=13 f=14",
    "Expand (2, 0) g=2 h=12 f=14",
    "Expand (3, 0) g=3 h=11 f=14",
    "Expand (2, 1) g=3 h=11 f=14",
    "Path found: cost=14 nodes_expanded=24 search_time=0.412s",
]


def main():
    pygame.init()
    grid = FakeGrid()
    renderer = Renderer(grid)
    agent = AnimatedAgent(grid.start)

    # Reveal explored cells progressively so the search animation can be tuned.
    explored_order = [(x, 0) for x in range(12)] + [(2, 1), (2, 2), (2, 3)]
    explored = set()

    clock = pygame.time.Clock()
    start_time = time.time()
    headless = os.environ.get("WAREHOUSE_AUTOEXIT")

    phase = "SEARCHING -> PACKAGE"
    reveal_i = 0
    path = None
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or event.type == pygame.KEYDOWN:
                running = False

        if reveal_i < len(explored_order):
            # ~6 reveals/sec, slow enough to read on video.
            if pygame.time.get_ticks() % 2 == 0:
                explored.add(explored_order[reveal_i])
                reveal_i += 1
        elif path is None:
            path = FAKE_PATH
            agent.set_path(path)
            phase = "DELIVERING -> BAY"
        else:
            agent.tick()
            if not agent.moving:
                agent.has_package = True

        renderer.draw({
            "explored": explored,
            "path": path,
            "agent_pos": agent.pos,
            "facing": agent.facing,
            "has_package": agent.has_package,
            "phase": phase,
            "nodes_expanded": len(explored),
            "path_cost": (len(path) - 1) if path else "-",
            "elapsed": time.time() - start_time,
            "feed_lines": FAKE_LOG[:4 + reveal_i // 3],
        })
        clock.tick(60)

        if headless and time.time() - start_time > 6:
            os.makedirs("screenshots", exist_ok=True)
            pygame.image.save(renderer.screen, "screenshots/demo_visuals.png")
            running = False

    pygame.quit()


if __name__ == "__main__":
    main()
