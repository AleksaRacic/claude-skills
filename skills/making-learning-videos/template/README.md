# Learning videos

Short explanatory videos built with Manim Community Edition: one `Scene` per storyboard beat, a caption
line at the bottom that stands in for narration, and a sourced research note for every episode.

| Path | What |
|---|---|
| `ttviz/` | Reusable pieces: `style` (palette, `label`), `captions` (`CaptionedScene` with `say`/`pause`), `blocks` (cell grids, token chips), `code` (`CodePanel` with a moving highlight), `tt` (Tensix grids, chips, meshes, circular buffers), `mem` (memory levels, cache lines, latency bars), `narration` (voices) |
| `episodes/epNN_<topic>/partN.py` | One file per part, one `Scene` class per beat |
| `research/epNN_<topic>.md` | Every on-screen claim with its source |
| `render.py` | Renders a part's scenes and joins them into `out/` |
| `stills.py` | Contact sheets of a rendered part into `review/`, for looking at frames |
| `tests/` | `ttviz` unit tests + a smoke test that renders every scene's last frame |

```bash
.venv/bin/python -m pytest -q                                   # everything still renders
.venv/bin/python render.py episodes/ep00_example/part1.py       # 720p preview → out/
.venv/bin/python stills.py episodes/ep00_example/part1.py       # frames to look at → review/
.venv/bin/python render.py episodes/ep00_example/part1.py --quality h            # 1080p60 final
.venv/bin/python render.py episodes/ep00_example/part1.py --quality h --narrate openai   # spoken captions
```

Needs ffmpeg, and a LaTeX install with `dvisvgm` for `MathTex`. Narration with OpenAI reads `OPENAI_API_KEY`
from `.env` (git-ignored).
