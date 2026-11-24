"""Matrices as grids of cells, token chips, and other building blocks."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Polygon, RoundedRectangle, Square, VGroup,
)

from ttviz.style import INK, X_COLOR, label

__all__ = ["cell_grid", "lower_triangle", "token_chip", "TokenChip"]


def cell_grid(
    rows: int,
    cols: int,
    size: float = 0.28,
    color=X_COLOR,
    opacity: float = 0.55,
    buff: float = 0.04,
) -> VGroup:
    """A matrix drawn as cells, indexed grid[row][col], rows top to bottom."""
    grid = VGroup(*[
        VGroup(*[
            Square(size).set_fill(color, opacity).set_stroke(color, width=1, opacity=0.9)
            for _ in range(cols)
        ]).arrange(RIGHT, buff=buff)
        for _ in range(rows)
    ]).arrange(DOWN, buff=buff)
    return grid


def lower_triangle(side: float, color=INK, opacity: float = 0.5) -> Polygon:
    """The causal half of a square block: bottom-left triangle, diagonal included."""
    h = side / 2
    tri = Polygon([-h, h, 0], [-h, -h, 0], [h, -h, 0])
    return tri.set_fill(color, opacity).set_stroke(color, width=1.5)


class TokenChip(VGroup):
    """A word in a rounded box, the way a token is drawn throughout the series."""

    def __init__(self, word: str, color=INK, size: float = 26, **kwargs):
        text = label(word, size=size, color=color)
        box = RoundedRectangle(
            corner_radius=0.08, width=text.width + 0.3, height=text.height + 0.24,
        ).set_stroke(color, width=1.5).set_fill(color, 0.08)
        super().__init__(box, text, **kwargs)
        self.word = word
        self.box = box
        self.text = text


def token_chip(word: str, color=INK, size: float = 26) -> TokenChip:
    return TokenChip(word, color=color, size=size)
