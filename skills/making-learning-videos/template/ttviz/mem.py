"""Memory-hierarchy pieces for episode 2: one color per level, boxes, cache lines, latency bars."""
from manim import DOWN, RIGHT, ManimColor, Rectangle, RoundedRectangle, VGroup

from ttviz.style import BG, INK, MUTED, label

__all__ = [
    "REG_COLOR", "L1_COLOR", "L2_COLOR", "L3_COLOR", "DRAM_MEM_COLOR", "DISK_COLOR",
    "HIT_COLOR", "MISS_COLOR", "LEVEL_COLORS",
    "mem_box", "cache_line", "latency_bar",
]

# One color per level of the hierarchy, used the same way in every part
REG_COLOR = ManimColor("#f0f6fc")
L1_COLOR = ManimColor("#3fb950")
L2_COLOR = ManimColor("#58a6ff")
L3_COLOR = ManimColor("#d2a8ff")
DRAM_MEM_COLOR = ManimColor("#f0883e")
DISK_COLOR = ManimColor("#8b949e")
HIT_COLOR = ManimColor("#3fb950")
MISS_COLOR = ManimColor("#f85149")
LEVEL_COLORS = {
    "reg": REG_COLOR, "L1": L1_COLOR, "L2": L2_COLOR, "L3": L3_COLOR,
    "DRAM": DRAM_MEM_COLOR, "disk": DISK_COLOR,
}


class MemBox(VGroup):
    """A labeled box for one memory level, with an optional second line (size, latency)."""

    def __init__(self, name: str, sub: str = "", color=INK, width: float = 2.2, height: float = 0.9,
                 name_size: float = 26, sub_size: float = 18):
        box = RoundedRectangle(corner_radius=0.1, width=width, height=height)
        box.set_stroke(color, width=2).set_fill(color, 0.15)
        title = label(name, size=name_size, color=INK)
        parts = [title]
        if sub:
            parts.append(label(sub, size=sub_size, color=MUTED))
        text = VGroup(*parts).arrange(DOWN, buff=0.08)
        if text.width > width - 0.2:
            text.scale_to_fit_width(width - 0.2)
        text.move_to(box)
        super().__init__(box, text)
        self.box = box
        self.title = title


def mem_box(name: str, sub: str = "", color=INK, width: float = 2.2, height: float = 0.9) -> MemBox:
    return MemBox(name, sub, color=color, width=width, height=height)


def cache_line(n_slots: int = 8, slot_width: float = 0.32, height: float = 0.32, color=L1_COLOR,
               opacity: float = 0.35) -> VGroup:
    """A cache line as n equal slots (e.g. 8 slots of 8 bytes = 64 bytes), indexed line[i]."""
    return VGroup(*[
        Rectangle(width=slot_width, height=height).set_fill(color, opacity).set_stroke(color, width=1.2)
        for _ in range(n_slots)
    ]).arrange(RIGHT, buff=0)


def latency_bar(value: float, max_value: float, max_width: float = 8.0, height: float = 0.35,
                color=INK) -> Rectangle:
    """A horizontal bar whose width is value / max_value of max_width (min width keeps tiny values visible)."""
    w = max(max_width * value / max_value, 0.03)
    return Rectangle(width=w, height=height).set_fill(color, 0.85).set_stroke(BG, width=0)
