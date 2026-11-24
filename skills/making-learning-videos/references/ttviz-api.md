# ttviz reference

Everything below is in the template (`template/ttviz/`) and, with the same names, in the original
`tt-videos/ttviz/`. `from ttviz import *` brings in `style`, `blocks` and `captions`; import `code`, `tt`,
`mem` explicitly.

## Frame geometry

Manim's frame is 14.22 × 8 units: x in [-7.1, 7.1], y in [-4, 4], origin at the centre. The caption band
sits at the bottom and is about 0.9 high. **Keep the picture inside |x| < 6.6 and -2.8 < y < 3.6.**
A title card may use the whole frame (there is no caption yet).

## style

| Name | What |
|---|---|
| `BG`, `INK`, `MUTED`, `DIM` | background, main text, secondary text, faint outlines |
| `FONT` | "Helvetica Neue" |
| `label(text, size=28, color=INK, weight="NORMAL")` | a `Text` in the house font; `weight="BOLD"` for titles |
| `X_COLOR`, `W_COLOR` | activations (light grey), weights (grey) |
| `Q_COLOR`, `K_COLOR`, `V_COLOR`, `SCORE_COLOR`, `OUT_COLOR`, `CACHE_COLOR` | blue, green, orange, yellow, violet, purple |
| `PREFILL_COLOR`, `DECODE_COLOR` | blue, pink |

Rule: one color per concept, fixed for the whole episode. For a new concept, define a module-level
`ManimColor("#rrggbb")` in the part file (see `ep04` in tt-videos: `M_COLOR`, `L_COLOR`, `FPU_COLOR`, `SFPU_COLOR`).

## captions

```python
class S03_Beat(CaptionedScene):
    def construct(self):
        self.say("One idea, in plain words.")        # swaps the caption in (0.5 s)
        self.play(...)                                # the picture that shows it
        self.pause()                                  # waits until the caption has been readable
        self.say("A number, with its unit and source.", spoken="...")  # spoken= overrides narration text
        self.pause(0.5)                               # extra seconds on top of the reading time
        self.clear_caption()                          # before an end card
```

- `reading_time(text)` = max(2 s, 0.8 + 0.32 s per word). Captions wider than 12.5 units are shrunk,
  so keep them to 14 words and under about 70 characters.
- With `TTV_NARRATOR` set (what `render.py --narrate` does), `say()` also speaks and `pause()` waits
  for the voice; a new line never starts over the previous one.

## blocks

| Call | Returns |
|---|---|
| `cell_grid(rows, cols, size=0.28, color=X_COLOR, opacity=0.55, buff=0.04)` | `VGroup`, indexed `grid[row][col]`, rows top to bottom |
| `lower_triangle(side, color=INK, opacity=0.5)` | the causal half of a square block |
| `token_chip(word, color=INK, size=26)` | a word in a rounded box; `.box`, `.text`, `.word` |

## code

`CodePanel(code, title="", font_size=18, width=None, language="cpp")`: a code block with an optional file
name above. `panel.highlight(line)` returns an animation that moves one highlight bar to a 0-based line
(the first call creates it). `panel.n_lines`.

## tt (Tenstorrent)

| Call | Returns |
|---|---|
| `tensix_grid(cols=14, rows=10, size=0.22, buff=0.05, color=TENSIX_COLOR, opacity=0.35)` | a chip's worker cores, `grid[row][col]`, `grid.n_cores` |
| `chip_icon(name="", size=0.55, color=CHIP_COLOR, show_name=True)` | one chip |
| `galaxy_mesh(rows=8, cols=4, size=0.42, buff=0.12)` | a Galaxy's 32 chips, `mesh[row][col]` |
| `ring_layout(n, radius=2.0, center=ORIGIN)` | n points on a circle, top first, clockwise |
| `CircularBufferView(n_slots, name, color=DRAM_COLOR, slot=0.42, buff=0.06)` | a CB as tile slots, `.slots[i]` |
| `TENSIX_COLOR`, `CHIP_COLOR`, `DRAM_COLOR`, `GALAXY_COLOR`, `TP_COLORS` | green, grey, violet, yellow, four TP colours |

## mem (memory hierarchy)

| Call | Returns |
|---|---|
| `mem_box(name, sub="", color=INK, width=2.2, height=0.9)` | a labelled level ("L1", "32 KB · 4 cycles") |
| `cache_line(n_slots=8, slot_width=0.32, height=0.32, color=L1_COLOR, opacity=0.35)` | a line as slots, `line[i]` |
| `latency_bar(value, max_value, max_width=8.0, height=0.35, color=INK)` | a bar proportional to value |
| `REG_COLOR`, `L1_COLOR`, `L2_COLOR`, `L3_COLOR`, `DRAM_MEM_COLOR`, `DISK_COLOR`, `HIT_COLOR`, `MISS_COLOR`, `LEVEL_COLORS` | one colour per level; hit green, miss red |

## narration

- `render.py --narrate openai` (default voice `cedar`, model `gpt-4o-mini-tts`, needs `OPENAI_API_KEY`
  in `.env`), `--narrate kokoro` (local, `pip install kokoro`), `--narrate fake` (silence, for tests).
- Speech is cached in `media/narration/<narrator>/` by text and voice settings; narrated clips go to
  `media_narrated_<narrator>/` and `out/..._narrated_<narrator>.mp4`, so silent renders stay untouched.
- `spoken_form()` in `ttviz/narration.py` is the table of how on-screen terms are said ("Dst" → "dest",
  "NoC" → "knock", `cb_out` → "C B out", "1.6×" → "1.6 times"). **Add a row when a voice misreads a term**;
  `say(text, spoken="...")` overrides one line.
- Narrated renders skip Manim's cache (a fully cached scene loses its sound) and fail if any clip has no audio.

## render.py and stills.py

```
render.py <part.py> [--quality l|m|h|k] [--scenes S03_Foo S04_Bar] [--narrate openai|kokoro|fake]
stills.py <part.py> [--quality m] [--narrate NAME]     # review/<episode>/<part>_<Scene>.png
stills.py <video.mp4>                                   # review/<stem>.png
```

Quality dirs: `l` 480p15, `m` 720p30 (renders in about half the video's length), `h` 1080p60 (about
1.5× the video's length), `k` 2160p60.
`--scenes` renders and joins only those scenes (its own `out/` file); a plain run afterwards rejoins the
whole part, taking unchanged scenes from Manim's cache.

## Manim moves the series relies on

`FadeIn(m, shift=0.2*UP)`, `Write(tex)`, `Indicate(m, color=WHITE, scale_factor=1.05)`,
`Circumscribe(m, color=C)`, `LaggedStart(*anims, lag_ratio=0.1)`, `TransformFromCopy(a, b)`,
`GrowArrow(Arrow(a.get_bottom(), b.get_top(), buff=0.1, stroke_width=2, max_tip_length_to_length_ratio=0.08))`,
`SurroundingRectangle(m, buff=0.05)`, `Brace(m, DOWN)`, `DecimalNumber(v, num_decimal_places=3)`,
`ValueTracker` + `always_redraw(lambda: ...)` for a moving dot, `MathTex(r"\frac{a}{b}", font_size=38)`
(needs LaTeX), `m.animate.set_fill(C, 0.7)`, `self.play(*[FadeOut(m) for m in self.mobjects])` to clear.
