from manim import Animation

from ttviz.code import CodePanel
from ttviz.tt import CircularBufferView

SNIPPET = "for (i = 0; i < n; i++) {\n    reserve_back(1);\n    push_back(1);\n}"


def test_code_panel_exposes_lines():
    panel = CodePanel(SNIPPET, title="reader")
    assert panel.n_lines == 4
    assert panel.title_text == "reader"


def test_highlight_returns_an_animation_and_tracks_the_line():
    panel = CodePanel(SNIPPET)
    anim = panel.highlight(1)
    assert isinstance(anim, Animation)
    assert panel.current_line == 1
    anim2 = panel.highlight(2)
    assert isinstance(anim2, Animation) and panel.current_line == 2


def test_circular_buffer_has_slots_left_to_right():
    cb = CircularBufferView(4, "cb_in0")
    assert len(cb.slots) == 4
    assert cb.slots[1].get_x() > cb.slots[0].get_x()
    assert cb.name == "cb_in0"
