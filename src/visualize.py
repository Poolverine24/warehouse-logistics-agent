"""Pygame rendering for the warehouse agent.

Layout: title strip, grid on the left, HUD sidebar on the right, and a live
decision-log panel across the bottom.
"""

import pygame

CELL = 56
MARGIN = 20
TOP = 62
SIDEBAR_W = 262
FEED_H = 250
FEED_LINE_H = 16

# Single source of truth for the palette -- retune the look from here.
COLORS = {
    "bg": (18, 20, 26),
    "floor": (30, 34, 43),
    "floor_alt": (34, 39, 49),
    "grid_line": (44, 49, 60),
    "shelf": (138, 90, 52),
    "shelf_edge": (94, 60, 33),
    "shelf_slat": (118, 76, 44),
    "explored": (58, 96, 138),
    "path": (240, 178, 60),
    "start": (94, 196, 120),
    "package": (240, 200, 70),
    "bay": (150, 110, 230),
    "agent": (226, 96, 63),
    "agent_edge": (255, 160, 120),
    "text": (226, 230, 238),
    "text_dim": (140, 148, 163),
    "panel": (24, 27, 35),
    "feed_bg": (14, 16, 21),
    "feed_line": (128, 200, 160),
    "feed_latest": (240, 178, 60),
}

LEGEND = [
    ("shelf", "Shelf (obstacle)"),
    ("explored", "Explored node"),
    ("path", "Optimal path"),
    ("start", "Start"),
    ("package", "Package"),
    ("bay", "Loading bay"),
    ("agent", "Forklift"),
]


class Renderer:
    def __init__(self, grid):
        self.grid = grid
        self.grid_w_px = grid.width * CELL
        self.grid_h_px = grid.height * CELL

        width = self.grid_w_px + SIDEBAR_W + MARGIN * 3
        height = max(self.grid_h_px + TOP + MARGIN, 460) + FEED_H
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Warehouse Logistics Agent -- A* Search")

        self.font_title = pygame.font.SysFont("helvetica", 20, bold=True)
        self.font = pygame.font.SysFont("helvetica", 17, bold=True)
        self.font_small = pygame.font.SysFont("helvetica", 13)
        self.font_mono = pygame.font.SysFont("menlo,dejavusansmono,couriernew", 12)

        self.grid_origin = (MARGIN, TOP)

    # -- geometry helpers -------------------------------------------------

    def cell_rect(self, cell):
        ox, oy = self.grid_origin
        return pygame.Rect(ox + cell[0] * CELL, oy + cell[1] * CELL, CELL, CELL)

    def cell_center_px(self, pos):
        ox, oy = self.grid_origin
        return (ox + (pos[0] + 0.5) * CELL, oy + (pos[1] + 0.5) * CELL)

    # -- top level --------------------------------------------------------

    def draw(self, state):
        self.screen.fill(COLORS["bg"])
        self._draw_title()
        self._draw_grid(state.get("explored") or set())
        self._draw_markers()
        self._draw_path(state.get("path"))
        self._draw_agent(state)
        self._draw_hud(state)
        self._draw_feed(state.get("feed_lines") or [])
        pygame.display.flip()

    def _draw_title(self):
        title = self.font_title.render("WAREHOUSE LOGISTICS AGENT", True, COLORS["text"])
        self.screen.blit(title, (MARGIN, 18))
        sub = self.font_small.render(
            "A* Search  |  Manhattan Heuristic  h(n) = |x1-x2| + |y1-y2|",
            True, COLORS["text_dim"])
        self.screen.blit(sub, (MARGIN, 41))

    # -- grid -------------------------------------------------------------

    def _draw_grid(self, explored):
        for y in range(self.grid.height):
            for x in range(self.grid.width):
                cell = (x, y)
                rect = self.cell_rect(cell)
                if cell in self.grid.obstacles:
                    self._draw_shelf(rect)
                else:
                    base = COLORS["floor"] if (x + y) % 2 == 0 else COLORS["floor_alt"]
                    pygame.draw.rect(self.screen, base, rect)
                    if cell in explored:
                        tint = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
                        tint.fill((*COLORS["explored"], 130))
                        self.screen.blit(tint, rect.topleft)
                    pygame.draw.rect(self.screen, COLORS["grid_line"], rect, 1)

    def _draw_shelf(self, rect):
        pygame.draw.rect(self.screen, COLORS["shelf"], rect)
        # Horizontal slats so shelving reads as racking, not a flat block.
        for i in (1, 2):
            yy = rect.top + rect.height * i // 3
            pygame.draw.line(self.screen, COLORS["shelf_slat"],
                             (rect.left + 4, yy), (rect.right - 4, yy), 2)
        pygame.draw.rect(self.screen, COLORS["shelf_edge"], rect, 2)

    def _draw_markers(self):
        for cell, key, label in [
            (self.grid.start, "start", "S"),
            (self.grid.package, "package", "P"),
            (self.grid.bay, "bay", "B"),
        ]:
            rect = self.cell_rect(cell)
            pygame.draw.rect(self.screen, COLORS[key],
                             rect.inflate(-16, -16), border_radius=6)
            text = self.font_small.render(label, True, COLORS["bg"])
            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_path(self, path):
        if not path or len(path) < 2:
            return
        points = [self.cell_center_px(p) for p in path]
        pygame.draw.lines(self.screen, COLORS["path"], False, points, 4)
        for p in points:
            pygame.draw.circle(self.screen, COLORS["path"], (int(p[0]), int(p[1])), 3)

    def _draw_agent(self, state):
        pos = state.get("agent_pos")
        if pos is None:
            return
        cx, cy = self.cell_center_px(pos)
        r = CELL * 0.30

        # Triangle pointing along the direction of travel.
        dx, dy = state.get("facing", (1, 0))
        if (dx, dy) == (0, 0):
            dx, dy = 1, 0
        nose = (cx + dx * r, cy + dy * r)
        left = (cx - dx * r * 0.7 - dy * r * 0.7, cy - dy * r * 0.7 + dx * r * 0.7)
        right = (cx - dx * r * 0.7 + dy * r * 0.7, cy - dy * r * 0.7 - dx * r * 0.7)

        pygame.draw.polygon(self.screen, COLORS["agent"], [nose, left, right])
        pygame.draw.polygon(self.screen, COLORS["agent_edge"], [nose, left, right], 2)

        if state.get("has_package"):
            crate = pygame.Rect(0, 0, 14, 11)
            crate.center = (cx, cy)
            pygame.draw.rect(self.screen, COLORS["package"], crate, border_radius=2)
            pygame.draw.rect(self.screen, COLORS["shelf_edge"], crate, 1, border_radius=2)

    # -- sidebar ----------------------------------------------------------

    def _draw_hud(self, state):
        x = self.grid_origin[0] + self.grid_w_px + MARGIN
        y = TOP
        w = SIDEBAR_W - MARGIN
        h = self.grid_h_px
        pygame.draw.rect(self.screen, COLORS["panel"],
                         pygame.Rect(x, y, w, h), border_radius=10)

        rows = [
            ("PHASE", str(state.get("phase", "-"))),
            ("NODES EXPANDED", str(state.get("nodes_expanded", 0))),
            ("PATH COST", str(state.get("path_cost", "-"))),
            ("ELAPSED", f"{state.get('elapsed', 0.0):.2f}s"),
        ]
        yy = y + 18
        for label, value in rows:
            self.screen.blit(self.font_small.render(label, True, COLORS["text_dim"]),
                             (x + 16, yy))
            self.screen.blit(self.font.render(value, True, COLORS["text"]),
                             (x + 16, yy + 17))
            yy += 50

        yy += 8
        pygame.draw.line(self.screen, COLORS["grid_line"],
                         (x + 16, yy), (x + w - 16, yy), 1)
        yy += 14

        for key, label in LEGEND:
            pygame.draw.rect(self.screen, COLORS[key],
                             pygame.Rect(x + 16, yy, 14, 14), border_radius=3)
            self.screen.blit(self.font_small.render(label, True, COLORS["text_dim"]),
                             (x + 37, yy - 1))
            yy += 22

    # -- live log ---------------------------------------------------------

    def _draw_feed(self, lines):
        x = MARGIN
        y = TOP + self.grid_h_px + MARGIN
        w = self.grid_w_px + SIDEBAR_W + MARGIN
        h = FEED_H - MARGIN * 2

        pygame.draw.rect(self.screen, COLORS["feed_bg"],
                         pygame.Rect(x, y, w, h), border_radius=10)
        pygame.draw.rect(self.screen, COLORS["grid_line"],
                         pygame.Rect(x, y, w, h), 1, border_radius=10)

        self.screen.blit(self.font_small.render("LIVE DECISION LOG", True, COLORS["text_dim"]),
                         (x + 14, y + 10))

        capacity = max(1, (h - 34) // FEED_LINE_H)
        visible = lines[-capacity:]
        yy = y + 30
        for i, line in enumerate(visible):
            latest = (i == len(visible) - 1)
            color = COLORS["feed_latest"] if latest else COLORS["feed_line"]
            prefix = "> " if latest else "  "
            self.screen.blit(self.font_mono.render(prefix + line, True, color), (x + 14, yy))
            yy += FEED_LINE_H
