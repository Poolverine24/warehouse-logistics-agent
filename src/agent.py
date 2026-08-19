"""Forklift agent animation.

The search returns a list of discrete grid cells, but stepping the sprite
straight from cell to cell looks like teleporting. This walks the path with
an interpolated position so the movement reads as continuous.
"""


class AnimatedAgent:
    def __init__(self, start_cell, frames_per_step=14):
        self.pos = (float(start_cell[0]), float(start_cell[1]))
        self.frames_per_step = frames_per_step
        self.has_package = False
        self.facing = (1, 0)
        self._path = [start_cell]
        self._step_index = 0
        self._frame_in_step = 0

    def set_path(self, path):
        """Give the agent a new route to walk, starting from its first cell."""
        self._path = path if path else [self._path[self._step_index]]
        self._step_index = 0
        self._frame_in_step = 0

    @property
    def moving(self):
        return self._step_index < len(self._path) - 1

    @property
    def current_cell(self):
        return self._path[min(self._step_index, len(self._path) - 1)]

    def tick(self):
        """Advance the animation by one frame."""
        if not self.moving:
            return

        a = self._path[self._step_index]
        b = self._path[self._step_index + 1]

        # Remember heading so the renderer can point the forklift the right way.
        self.facing = (b[0] - a[0], b[1] - a[1])

        self._frame_in_step += 1
        t = min(1.0, self._frame_in_step / self.frames_per_step)
        t_eased = t * t * (3 - 2 * t)  # smoothstep: ease in and out of each cell

        self.pos = (a[0] + (b[0] - a[0]) * t_eased,
                    a[1] + (b[1] - a[1]) * t_eased)

        if t >= 1.0:
            self._step_index += 1
            self._frame_in_step = 0
