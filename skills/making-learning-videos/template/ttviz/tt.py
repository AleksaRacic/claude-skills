"""Tenstorrent hardware pieces: Tensix grids, chips, Galaxy meshes, rings."""
import numpy as np
from manim import (
    DOWN, PI, RIGHT, UP, Rectangle, RoundedRectangle, Square, VGroup,
)

from ttviz.style import INK, MUTED, label

__all__ = [
    "TENSIX_COLOR", "CHIP_COLOR", "DRAM_COLOR", "GALAXY_COLOR", "TP_COLORS",
    "tensix_grid", "chip_icon", "galaxy_mesh", "ring_layout", "CircularBufferView",
]

TENSIX_COLOR = "#2ea043"
CHIP_COLOR = "#8b949e"
DRAM_COLOR = "#a371f7"
GALAXY_COLOR = "#e3b341"
# One color per tensor-parallel column of a Galaxy
TP_COLORS = ["#58a6ff", "#3fb950", "#f0883e", "#f778ba"]


def tensix_grid(cols: int = 14, rows: int = 10, size: float = 0.22, buff: float = 0.05,
                color=TENSIX_COLOR, opacity: float = 0.35) -> VGroup:
    """A chip's worker cores, indexed grid[row][col]. Defaults to Blackhole's 14×10 = 140."""
    grid = VGroup(*[
        VGroup(*[
            Square(size).set_fill(color, opacity).set_stroke(color, width=1)
            for _ in range(cols)
        ]).arrange(RIGHT, buff=buff)
        for _ in range(rows)
    ]).arrange(DOWN, buff=buff)
    grid.n_cores = rows * cols
    return grid


class ChipIcon(VGroup):
    def __init__(self, name: str = "", size: float = 0.55, color=CHIP_COLOR, show_name: bool = True):
        body = RoundedRectangle(corner_radius=0.06, width=size, height=size)
        body.set_stroke(color, width=1.5).set_fill(color, 0.15)
        parts = [body]
        if show_name and name:
            parts.append(label(name, size=max(12, int(size * 30)), color=INK).move_to(body))
        super().__init__(*parts)
        self.body = body
        self.name = name


def chip_icon(name: str = "", size: float = 0.55, color=CHIP_COLOR, show_name: bool = True) -> ChipIcon:
    return ChipIcon(name, size=size, color=color, show_name=show_name)


def galaxy_mesh(rows: int = 8, cols: int = 4, size: float = 0.42, buff: float = 0.12) -> VGroup:
    """A Galaxy's chips as a rows×cols mesh, indexed mesh[row][col]."""
    return VGroup(*[
        VGroup(*[chip_icon(size=size, show_name=False) for _ in range(cols)]).arrange(RIGHT, buff=buff)
        for _ in range(rows)
    ]).arrange(DOWN, buff=buff)


def ring_layout(n: int, radius: float = 2.0, center=np.zeros(3)) -> list[np.ndarray]:
    """n points on a circle, starting at the top and going clockwise."""
    return [
        center + radius * np.array([np.sin(2 * PI * i / n), np.cos(2 * PI * i / n), 0.0])
        for i in range(n)
    ]


class CircularBufferView(VGroup):
    """A circular buffer in L1, drawn as a row of tile slots with its name above."""

    def __init__(self, n_slots: int, name: str, color=DRAM_COLOR, slot: float = 0.42, buff: float = 0.06):
        self.slots = VGroup(*[
            Square(slot).set_stroke(color, 1.5).set_fill(color, 0.06) for _ in range(n_slots)
        ]).arrange(RIGHT, buff=buff)
        self.caption = label(name, size=18, color=color).next_to(self.slots, UP, buff=0.08)
        super().__init__(self.slots, self.caption)
        # Set after VGroup.__init__, which overwrites .name with the class name
        self.name = name
