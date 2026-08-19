#!/usr/bin/env python3
"""Recording-paced run of the delivery demo.

Same Grid / A* / Agent / Renderer as main.py -- just slower, so a screen
recording has enough real time to narrate over. main.py itself is left at
production speed for actual grading runs; this is purely a video aid.

    python scripts/record_demo.py
"""

import os
import sys
import time

import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.grid import Grid
from src.astar import astar_events
from src.agent import AnimatedAgent
from src.visualize import Renderer
from src.logger_config import setup_logger

FPS = 60
SEARCH_REVEAL_DELAY = 0.12   # seconds held per node expansion -- a watchable sweep
FRAMES_PER_STEP = 55         # slower than main.py's default 14 -- a calmer walk
PAUSE_ON_PATH_FOUND = 1.2    # seconds to hold once a leg's path is found


def run_leg(grid, start, goal, phase_label, logger, feed, renderer, agent, clock, phase_start):
    explored = set()
    path = cost = expanded_count = None

    for event in astar_events(grid, start, goal):
        if event[0] == "expand":
            _, node, g, h, f = event
            explored.add(node)
            logger.info(f"Expand {node} g={g} h={h} f={f}")
        else:
            _, path, cost, expanded_count = event

        renderer.draw({
            "explored": explored,
            "path": path,
            "agent_pos": agent.pos,
            "facing": agent.facing,
            "has_package": agent.has_package,
            "phase": phase_label,
            "nodes_expanded": expanded_count if expanded_count is not None else len(explored),
            "path_cost": cost if path is not None else "-",
            "elapsed": time.perf_counter() - phase_start,
            "feed_lines": feed.lines(),
        })
        clock.tick(FPS)
        time.sleep(SEARCH_REVEAL_DELAY)

        for evt in pygame.event.get():
            if evt.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

        if event[0] == "result":
            break

    logger.info(f"Path found: cost={cost} nodes_expanded={expanded_count}")
    time.sleep(PAUSE_ON_PATH_FOUND)

    agent.set_path(path)
    while agent.moving:
        agent.tick()
        renderer.draw({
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
        })
        clock.tick(FPS)
        for evt in pygame.event.get():
            if evt.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

    return path, cost, expanded_count


def main():
    logger, feed = setup_logger()
    pygame.init()

    grid = Grid()
    renderer = Renderer(grid)
    agent = AnimatedAgent(grid.start, frames_per_step=FRAMES_PER_STEP)
    clock = pygame.time.Clock()

    total_start = time.perf_counter()
    logger.info("=== DELIVERY STARTED ===")

    path1, cost1, exp1 = run_leg(
        grid, grid.start, grid.package, "SEARCHING -> PACKAGE",
        logger, feed, renderer, agent, clock, total_start,
    )
    agent.has_package = True
    logger.info(f"Package picked up at {grid.package}")

    path2, cost2, exp2 = run_leg(
        grid, grid.package, grid.bay, "DELIVERING -> BAY",
        logger, feed, renderer, agent, clock, total_start,
    )

    total_cost = cost1 + cost2
    total_expanded = exp1 + exp2
    total_elapsed = time.perf_counter() - total_start

    logger.info("=== DELIVERY COMPLETE ===")
    logger.info(f"Total path cost: {total_cost}")
    logger.info(f"Total nodes expanded: {total_expanded}")
    logger.info(f"Total elapsed time: {total_elapsed:.3f}s")

    renderer.draw({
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
    })

    waiting = True
    while waiting:
        for evt in pygame.event.get():
            if evt.type in (pygame.QUIT, pygame.KEYDOWN):
                waiting = False
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
