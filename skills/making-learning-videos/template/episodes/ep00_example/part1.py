"""Episode 0: matrix times vector, the example episode. Sources for every claim: research/ep00_example.md

The pattern every episode follows:
- one Scene class per storyboard beat, named SNN_Beat, in file order;
- each beat is a chain of say(caption) -> animate -> pause(), so the caption is readable while the
  picture moves and the scene never races ahead of the viewer;
- the picture stays above the caption band (y > -2.8) and inside the frame (|x| < 6.6);
- colors come from ttviz.style, one color per concept, the same in every scene.
"""
from manim import *

from ttviz import *
from ttviz.code import CodePanel

ROWS, COLS = 3, 4


class S01_WhatItComputes(CaptionedScene):
    """0.1: a matrix times a vector is one dot product per row."""

    def construct(self):
        # Title card: episode name, then the part. Every part starts like this.
        title = label("Matrix times vector", size=56, weight="BOLD")
        subtitle = label("Example episode · one dot product per row", size=28, color=MUTED).next_to(title, DOWN)
        self.play(FadeIn(title, shift=0.2 * UP), FadeIn(subtitle))
        self.wait(1.2)
        self.play(FadeOut(title), FadeOut(subtitle))

        # say() first, then the animation that illustrates it, then pause() so the caption can be read.
        self.say("A matrix A has rows and columns. A vector x has one entry per column.")
        A = cell_grid(ROWS, COLS, size=0.6, color=W_COLOR).shift(2.5 * LEFT + 0.5 * UP)
        x = cell_grid(COLS, 1, size=0.6, color=X_COLOR).next_to(A, RIGHT, buff=0.8).align_to(A, UP)
        a_label = MathTex("A", font_size=40).next_to(A, UP, buff=0.2)
        x_label = MathTex("x", font_size=40, color=X_COLOR).next_to(x, UP, buff=0.2)
        self.play(FadeIn(A), Write(a_label))
        self.play(FadeIn(x), Write(x_label))
        self.pause()

        self.say("Each output entry is one row of A dotted with x.")
        y = cell_grid(ROWS, 1, size=0.6, color=OUT_COLOR, opacity=0.0).next_to(x, RIGHT, buff=1.4).align_to(A, UP)
        y_label = MathTex("y = Ax", font_size=40, color=OUT_COLOR).next_to(y, UP, buff=0.2)
        self.play(FadeIn(y), Write(y_label))
        for i in range(ROWS):
            self.play(
                Indicate(A[i], color=WHITE, scale_factor=1.05),
                Indicate(x, color=WHITE, scale_factor=1.05),
                y[i][0].animate.set_fill(OUT_COLOR, 0.7),
                run_time=0.8,
            )
        self.pause()

        self.say("The rows are independent, so they can all be computed at the same time.")
        self.play(LaggedStart(*[Indicate(A[i], color=OUT_COLOR, scale_factor=1.05) for i in range(ROWS)],
                              lag_ratio=0.0), run_time=1.0)
        self.pause()


class S02_InCode(CaptionedScene):
    """0.2: the same thing as two loops, with the running line highlighted."""

    def construct(self):
        self.say("In code it is two loops: one over rows, one over columns.")
        panel = CodePanel(
            "for (int i = 0; i < M; i++) {\n"
            "  float acc = 0;\n"
            "  for (int j = 0; j < N; j++)\n"
            "    acc += A[i][j] * x[j];\n"
            "  y[i] = acc;\n"
            "}",
            title="matvec.cpp", font_size=22,
        ).move_to(3.0 * RIGHT + 0.4 * UP)
        A = cell_grid(ROWS, COLS, size=0.5, color=W_COLOR).move_to(3.6 * LEFT + 0.4 * UP)
        self.play(FadeIn(panel), FadeIn(A))
        self.pause()

        # CodePanel.highlight(line) moves one marker; the first call creates it.
        self.say("The inner loop walks along one row and adds up the products.")
        self.play(panel.highlight(2))
        for j in range(COLS):
            self.play(panel.highlight(3), A[0][j].animate.set_fill(OUT_COLOR, 0.7), run_time=0.4)
        self.play(panel.highlight(4))
        self.pause()

        # Recap, then a "Next" card: the way every part ends.
        self.say("To sum up: one dot product per row, and the rows do not depend on each other.")
        self.play(FadeOut(panel), FadeOut(A))
        summary = VGroup(
            label("y[i] is row i of A dotted with x", size=28),
            label("Rows are independent: parallel work", size=28),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(0.5 * UP)
        dots = VGroup(*[Dot(radius=0.07, color=OUT_COLOR).next_to(s, LEFT, buff=0.25) for s in summary])
        self.play(LaggedStart(*[FadeIn(VGroup(d, s), shift=0.1 * RIGHT) for d, s in zip(dots, summary)],
                              lag_ratio=0.3), run_time=1.5)
        self.pause()

        self.clear_caption()
        self.play(FadeOut(VGroup(summary, dots)))
        end = VGroup(
            label("Next: matrix times matrix", size=44, weight="BOLD"),
            label("the same idea, once per column of the second matrix", size=26, color=MUTED),
        ).arrange(DOWN, buff=0.3)
        self.play(FadeIn(end, shift=0.2 * UP))
        self.wait(2.5)
