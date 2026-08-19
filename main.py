#!/usr/bin/env python3
"""Warehouse Logistics Agent -- integration entry point.

Runs two sequential A* searches (start -> package, then package -> bay),
animates the forklift walking each path, and logs every expansion plus a
final delivery summary. Set SDL_VIDEODRIVER=dummy and WAREHOUSE_AUTOEXIT=1
to run headlessly (no window, exits on its own) for automated/graded runs.
"""

import os
import sys
import time

import pygame

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.grid import Grid
from src.astar import astar_events
from src.agent import AnimatedAgent
from src.visualize import Renderer
from src.logger_config import setup_logger

FPS = 60
SCREENSHOT_DIR = "screenshots"


def autoexit_enabled():
    return os.environ.get("SDL_VIDEODRIVER") == "dummy" and \
        os.environ.get("WAREHOUSE_AUTOEXIT") == "1"


def save_screenshot(screen, name):
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    path = os.path.join(SCREENSHOT_DIR, name)
    pygame.image.save(screen, path)
    return path


def run_search_phase(grid, start, goal, phase_label, logger, feed, renderer,
                      agent, clock, screenshot_tag):
    """Step astar_events(), animating + logging each expansion, then walk the
    resulting path. Returns (path, cost, nodes_expanded, phase_elapsed)."""
    explored = set()
    path = None
    cost = 0
    expanded_count = 0
    took_midpoint_shot = False
    phase_start = time.perf_counter()

    events = astar_events(grid, start, goal)
    result = None

    for event in events:
        if event[0] == "expand":
            _, node, g, h, f = event
            explored.add(node)
            logger.info(f"Expand {node} g={g} h={h} f={f}")
        elif event[0] == "result":
            _, path, cost, expanded_count = event
            result = event

        state = {
            "explored": explored,
            "path": path,
            "agent_pos": agent.pos,
            "facing": agent.facing,
            "has_package": agent.has_package,
            "phase": phase_label,
            "nodes_expanded": expanded_count,
            "path_cost": cost if path is not None else "-",
            "elapsed": time.perf_counter() - phase_start,
            "feed_lines": feed.lines(),
        }
        renderer.draw(state)
        clock.tick(FPS)

        if not took_midpoint_shot and len(explored) > 3:
            save_screenshot(renderer.screen, f"{screenshot_tag}_mid_search.png")
            took_midpoint_shot = True

        for evt in pygame.event.get():
            if evt.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

        if result is not None:
            break

    search_time = time.perf_counter() - phase_start

    if path is None:
        logger.info(f"No path found from {start} to {goal}")
        return path, cost, expanded_count, search_time

    logger.info(
        f"Path found: cost={cost} nodes_expanded={expanded_count} "
        f"search_time={search_time:.3f}s"
    )
    save_screenshot(renderer.screen, f"{screenshot_tag}_path_found.png")

    # Walk the path.
    agent.set_path(path)
    while agent.moving:
        agent.tick()
        state = {
            "explored": explored,
            "path": path,
            "agent_pos": agent.pos,
            "facing": agent.facing,
            "has_package": agent.has_package,
            "phase": phase_label,
            "nodes_expanded": expanded_count,
            "path_cost": cost,
            "elapsed": time.perf_counter() - phase_start,
            "feed_lines": feed.lines(),
        }
        renderer.draw(state)
        clock.tick(FPS)
        for evt in pygame.event.get():
            if evt.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

    return path, cost, expanded_count, time.perf_counter() - phase_start


def main():
    logger, feed = setup_logger()

    pygame.init()
    grid = Grid()
    renderer = Renderer(grid)
    agent = AnimatedAgent(grid.start)
    clock = pygame.time.Clock()

    total_start = time.perf_counter()
    total_cost = 0
    total_expanded = 0

    logger.info("=== DELIVERY STARTED ===")

    # Phase 1: start -> package
    path1, cost1, expanded1, _ = run_search_phase(
        grid, grid.start, grid.package, "SEARCHING -> PACKAGE",
        logger, feed, renderer, agent, clock, "phase1",
    )
    if path1 is not None:
        total_cost += cost1
        total_expanded += expanded1
        agent.has_package = True
        logger.info(f"Package picked up at {grid.package}")

    # Phase 2: package -> bay
    path2, cost2, expanded2, _ = run_search_phase(
        grid, grid.package, grid.bay, "DELIVERING -> BAY",
        logger, feed, renderer, agent, clock, "phase2",
    )
    if path2 is not None:
        total_cost += cost2
        total_expanded += expanded2

    total_elapsed = time.perf_counter() - total_start

    logger.info("=== DELIVERY COMPLETE ===")
    logger.info(f"Total path cost: {total_cost}")
    logger.info(f"Total nodes expanded: {total_expanded}")
    logger.info(f"Total elapsed time: {total_elapsed:.3f}s")

    final_state = {
        "explored": set(),
        "path": path2,
        "agent_pos": agent.pos,
        "facing": agent.facing,
        "has_package": agent.has_package,
        "phase": "DELIVERY COMPLETE",
        "nodes_expanded": total_expanded,
        "path_cost": total_cost,
        "elapsed": total_elapsed,
        "feed_lines": feed.lines(),
    }
    renderer.draw(final_state)
    save_screenshot(renderer.screen, "final.png")

    # Hold on the final screen until a key/close, unless running headlessly.
    if not autoexit_enabled():
        waiting = True
        while waiting:
            for evt in pygame.event.get():
                if evt.type in (pygame.QUIT, pygame.KEYDOWN):
                    waiting = False
            clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
