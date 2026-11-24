"""Kernel code shown beside an animation, with the line being executed highlighted."""
from manim import (
    DOWN, LEFT, UP, Animation, Code, Create, FadeIn, Rectangle, Transform, VGroup,
)

from ttviz.style import MUTED, SCORE_COLOR, label

__all__ = ["CodePanel"]


class CodePanel(VGroup):
    def __init__(self, code: str, title: str = "", font_size: float = 18, width: float | None = None,
                 language: str = "cpp"):
        self.code = Code(
            code_string=code, language=language, formatter_style="monokai", add_line_numbers=False,
            background="rectangle",
            background_config={"fill_color": "#0d1117", "fill_opacity": 1.0, "stroke_color": "#30363d",
                               "stroke_width": 1, "corner_radius": 0.1, "buff": 0.25},
            paragraph_config={"font_size": font_size, "font": "Menlo"},
        )
        if width is not None and self.code.width > width:
            self.code.scale_to_fit_width(width)
        parts = [self.code]
        self.title_text = title
        if title:
            self.title = label(title, size=20, color=MUTED).next_to(self.code, UP, buff=0.1).align_to(self.code, LEFT)
            parts.append(self.title)
        super().__init__(*parts)
        self.n_lines = len(self.code.code_lines)
        self.current_line: int | None = None
        self.marker: Rectangle | None = None

    def _marker_for(self, line: int) -> Rectangle:
        row = self.code.code_lines[line]
        background = self.code.submobjects[0]
        rect = Rectangle(width=background.width - 0.1, height=max(row.height, 0.18) + 0.08)
        rect.set_fill(SCORE_COLOR, 0.18).set_stroke(SCORE_COLOR, 1.5)
        rect.move_to([background.get_center()[0], row.get_center()[1], 0])
        return rect

    def highlight(self, line: int) -> Animation:
        """Move the highlight to a line (0-based). The first call creates it."""
        target = self._marker_for(line)
        self.current_line = line
        if self.marker is None:
            self.marker = target
            self.add_to_back(self.marker)
            # Keep the highlight behind the text but in front of the panel background
            self.remove(self.marker)
            self.code.add(self.marker)
            self.code.submobjects.insert(1, self.code.submobjects.pop())
            return FadeIn(self.marker)
        return Transform(self.marker, target)
