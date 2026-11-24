"""One color per concept, kept the same across every episode."""
from manim import ManimColor, Text

__all__ = [
    "BG", "INK", "MUTED", "DIM", "FONT",
    "Q_COLOR", "K_COLOR", "V_COLOR", "X_COLOR", "W_COLOR", "SCORE_COLOR", "OUT_COLOR",
    "CACHE_COLOR", "PREFILL_COLOR", "DECODE_COLOR", "label",
]

BG = ManimColor("#14161b")
INK = ManimColor("#e8e6e3")
MUTED = ManimColor("#9aa0a6")
DIM = ManimColor("#3a3f47")
FONT = "Helvetica Neue"

X_COLOR = ManimColor("#c9ccd1")      # token activations
W_COLOR = ManimColor("#7d8590")      # weights
Q_COLOR = ManimColor("#58a6ff")      # queries
K_COLOR = ManimColor("#3fb950")      # keys
V_COLOR = ManimColor("#f0883e")      # values
SCORE_COLOR = ManimColor("#e3b341")  # attention scores
OUT_COLOR = ManimColor("#d2a8ff")    # attention output
CACHE_COLOR = ManimColor("#bc8cff")  # KV cache
PREFILL_COLOR = ManimColor("#58a6ff")
DECODE_COLOR = ManimColor("#f778ba")


def label(text: str, size: float = 28, color=INK, weight: str = "NORMAL") -> Text:
    return Text(text, font=FONT, font_size=size, color=color, weight=weight)
