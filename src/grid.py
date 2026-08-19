"""Grid environment for the warehouse.

The layout is a list of strings so the shelf pattern is easy to read at a
glance: '#' is a shelf (obstacle), '.' is free floor. Two horizontal shelf
bands each leave a single-column gap, so the forklift is forced to route
through specific aisles rather than cutting a straight line to its target.
"""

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

START = (0, 0)
PACKAGE = (11, 3)
BAY = (0, 7)


class Grid:
    def __init__(self, layout=None, start=None, package=None, bay=None):
        layout = layout if layout is not None else LAYOUT
        self.height = len(layout)
        self.width = len(layout[0])
        self.obstacles = {
            (x, y)
            for y, row in enumerate(layout)
            for x, ch in enumerate(row)
            if ch == "#"
        }
        self.start = start if start is not None else START
        self.package = package if package is not None else PACKAGE
        self.bay = bay if bay is not None else BAY

        for label, point in (("start", self.start), ("package", self.package), ("bay", self.bay)):
            if not self.is_free(point):
                raise ValueError(f"{label} {point} is not on free floor")

    def is_free(self, pos):
        x, y = pos
        return 0 <= x < self.width and 0 <= y < self.height and pos not in self.obstacles

    def neighbors(self, pos):
        x, y = pos
        candidates = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [c for c in candidates if self.is_free(c)]
