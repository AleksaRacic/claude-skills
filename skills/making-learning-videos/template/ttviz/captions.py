"""On-screen captions, standing in for narration until the videos get audio."""
from manim import DOWN, UP, FadeIn, FadeOut, Rectangle, Scene, VGroup

from ttviz.narration import narrator_from_env, spoken_form
from ttviz.style import BG, DIM, FONT, INK, label

__all__ = ["reading_time", "CaptionedScene"]

# Silence left after a narrated line before the scene moves on
VOICE_TAIL = 0.35

# Comfortable reading pace for captions over moving pictures, slower than plain reading
SECONDS_PER_WORD = 0.32
MIN_READING_TIME = 2.0
CAPTION_SIZE = 30


def reading_time(text: str) -> float:
    """How long a caption should stay up for a viewer to read it."""
    return max(MIN_READING_TIME, 0.8 + SECONDS_PER_WORD * len(text.split()))


class CaptionedScene(Scene):
    """A scene with one caption line at the bottom.

    say(text) swaps the caption; animations can run while it is up. pause() then waits only as long
    as it takes for the caption to have been on screen for its reading time.

    With a narrator (TTV_NARRATOR, see narration.py) say() also speaks the caption, and pause() waits
    for the voice instead. A new line never starts while the previous one is still being spoken.
    """

    def setup(self):
        self.camera.background_color = BG
        self.caption = None
        self._caption_since = 0.0
        self._caption_text = ""
        self.narrator = narrator_from_env()
        self._voice_end = 0.0

    def _wait_for_voice(self, tail: float = 0.0) -> None:
        remaining = self._voice_end - self.renderer.time + tail
        if remaining > 0.05:
            self.wait(remaining)

    def _make_caption(self, text: str) -> VGroup:
        words = label(text, size=CAPTION_SIZE, color=INK)
        if words.width > 12.5:
            words.scale_to_fit_width(12.5)
        band = Rectangle(width=14.3, height=words.height + 0.4)
        band.set_fill(BG, 0.85).set_stroke(DIM, width=0)
        group = VGroup(band, words).to_edge(DOWN, buff=0.15)
        words.move_to(band)
        return group

    def say(self, text: str, run_time: float = 0.5, spoken: str | None = None) -> None:
        if self.narrator is not None:
            self._wait_for_voice(tail=0.15)
        new = self._make_caption(text)
        anims = [FadeIn(new, shift=0.1 * UP)]
        if self.caption is not None:
            anims.append(FadeOut(self.caption, shift=0.1 * UP))
        self.play(*anims, run_time=run_time)
        self.caption = new
        self._caption_since = self.renderer.time
        self._caption_text = text
        if self.narrator is not None:
            path, duration = self.narrator.speak(spoken_form(spoken or text))
            self.add_sound(str(path))
            self._voice_end = self.renderer.time + duration

    def pause(self, extra: float = 0.0) -> None:
        if self.narrator is not None:
            self._wait_for_voice(tail=VOICE_TAIL + extra)
            return
        shown = self.renderer.time - self._caption_since
        remaining = reading_time(self._caption_text) - shown + extra
        if remaining > 0.05:
            self.wait(remaining)

    def clear_caption(self) -> None:
        if self.narrator is not None:
            self._wait_for_voice(tail=VOICE_TAIL)
        if self.caption is not None:
            self.play(FadeOut(self.caption), run_time=0.4)
            self.caption = None
            self._caption_text = ""
