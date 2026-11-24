---
name: making-learning-videos
description: Use when the user asks to explain a topic as a video, animation or episode they can watch, to visualize a concept, algorithm, mechanism or hardware behaviour so they can "see" it, or to add, fix, re-render or narrate an episode in a Manim learning-video project (tt-videos, or any directory with ttviz/ and render.py).
---

# Making learning videos

## Overview

A learning video is a sourced explanation first and pictures second. It lives in a project that
accumulates: one `Scene` per storyboard beat, one caption per idea, a research note with the source of
every on-screen claim, and a render pipeline that can redo one scene after a fix. The silent, captioned
cut is the primary deliverable; narration is an extra cut of the same scenes.

**Do not build a one-off renderer** (Pillow frames, slides, a bespoke ffmpeg script, the system `say`
voice). Use the project below, so the next video starts from a library, not from zero.

## 1. Find or create the project

```bash
for d in . ./tt-videos .. ../..; do [ -f "$d/ttviz/captions.py" ] && [ -f "$d/render.py" ] && echo "project: $d"; done
```

- If the user named a directory, that is the project: use it, or bootstrap into it if it is not one yet.
- A match: work there. Use its `.venv/bin/python`. If it has no `stills.py`, copy `template/stills.py`
  from this skill into its root.
- No match: `bash <this skill dir>/scripts/bootstrap.sh <dir>` (default `./learning-videos`). It copies
  the template, makes a `uv` venv, installs manim, checks ffmpeg and LaTeX, runs the unit tests. Needs
  Python 3.13, ffmpeg, and LaTeX with `dvisvgm` for `MathTex`.

Layout: `episodes/epNN_<topic>/partN.py`, `research/epNN_<topic>.md`, `docs/specs/`, `render.py`,
`stills.py`, `tests/`, `ttviz/` (API: `references/ttviz-api.md`). The worked example to copy is
`template/episodes/ep00_example/part1.py`; the tt-videos repo has nine more.

## 2. The recipe, in order

Each step produces a file. Do not start the next step's file before the current one exists.

1. **Research → `research/epNN_<topic>.md`.** A table of every claim that will appear on screen
   and its source, then `## Caveats` and a `## Fact-check log` with the date. A source is something
   you opened in this session: a file at a pinned commit, a fetched page, a paper section. A claim you
   only remember is not sourced; fetch it or leave it out (fetched pages are cut at about 100k
   characters; note which part you read). Your own arithmetic and reasoning are
   labelled "our arithmetic" / "our reasoning". Open questions stay listed; a beat that depends on
   one is not written until it is answered.
2. **Storyboard.** 4–7 beats per part, a part is 3–6 minutes; a requested length wins (about two
   minutes is 4–5 beats: drop claims, not the title or recap). One beat = one claim from the research
   table + one picture that shows it. The first beat opens with a title card (episode, then part); the
   last ends with a recap list and a "Next: …" card. One part: the storyboard goes in the part file's
   docstring. Several parts: write `docs/specs/YYYY-MM-DD-<topic>-design.md` (goal and audience,
   success criteria as "the viewer can explain …", sources, beats per part, conventions).
3. **Scenes → `episodes/epNN_<topic>/partN.py`.** `class S01_Beat(CaptionedScene)` per beat, in
   storyboard order. Every beat is `say(caption)` → `self.play(...)` → `pause()`. Build pictures from
   `ttviz` (`cell_grid`, `token_chip`, `CodePanel`, `tensix_grid`, `mem_box`, …); a helper used by
   one part stays in that part file; one used twice moves into `ttviz/`.
4. **Smoke → `.venv/bin/python -m pytest -q tests/test_scenes_render.py -k epNN`.** Renders the last
   frame of every scene. Fix every failure before rendering video.
5. **Preview and review.** `render.py episodes/epNN_x/part1.py` (720p30, about half the video's
   length to render), then
   `stills.py episodes/epNN_x/part1.py` and **Read every sheet in `review/`**. Check: nothing cut by
   the frame edge; nothing under the caption band; text readable at sheet size; nothing left over from
   the previous beat; the caption matches what is on screen at that moment. Fix, re-render just that
   scene (`render.py … --scenes S03_Beat` writes its own `out/` file), re-run `stills.py`. Stop when
   a full pass finds nothing, then run `render.py <part>` once more to rejoin; unchanged scenes come
   from Manim's cache in seconds.
6. **Final.** `render.py … --quality h` (1080p60, about 1.5× the video's length). Then the narrated
   cut when the user wants one, or when the episode is for the team: see Narration below.
7. **Deliver.** Print the `out/` path and length, `open` the file. In `tt-investigation`, also add
   the episode to `data/build_videos.py`, run `python3 data/build_videos.py`, and add the row to
   `tt-videos/README.md`. Commit only when asked.

## Narration

Off by default; the silent cut is always rendered first. Then:

```bash
.venv/bin/python render.py episodes/epNN_x/part1.py --quality h --narrate openai
```

writes a second file, `out/epNN_x_part1_1080p60_narrated_openai.mp4`, leaving the silent one untouched.

- **Key.** `OPENAI_API_KEY` in the project's `.env` (git-ignored), or in `~/.config/learning-videos/.env`,
  which the template's narrator reads when the project has none. That user file exists on this Mac;
  `tt-videos/.env` has its own copy. `bootstrap.sh` prints whether a key was found. The key never
  goes into a scene, a research note, a commit or a chat message.
- **Voice.** OpenAI `gpt-4o-mini-tts`, voice `cedar`, tone text in `OpenAINarrator.INSTRUCTIONS`
  (`ttviz/narration.py`); about $0.015 per audio minute, cached per line in `media/narration/openai/`.
  `--narrate kokoro` is free and local (`uv pip install --python .venv/bin/python kokoro`).
- **Check it.** The narrated cut is longer (each beat waits for the voice). Run
  `stills.py <part> --narrate openai` and read the sheets again. For any term the voice misreads, add a
  `spoken_form()` row in `ttviz/narration.py`, or `say(text, spoken="...")` for one line.

Details, costs, tuning and troubleshooting: `references/narration.md`.

## Caption contract

- One idea per caption, 14 words or fewer and under about 70 characters (the band shrinks anything
  wider than 12.5 units); a caption that would shrink is two captions.
- Plain, short English. Say what is on screen, not what the video is doing.
- A number comes with its unit and its attribution in the same line ("1.5 MB of SRAM per core",
  "20× on the tech report's Wormhole measurement", "on Drepper's 2007 test machine").
- Nothing on screen that is not in the research table.

## Picture contract

- Keep the picture inside |x| < 6.6 and −2.8 < y < 3.6; the caption band owns the bottom.
- Fill that area: scale the drawing so it uses most of the safe region. A small diagram floating
  in an empty frame is unreadable on a laptop; `cell_grid(..., size=0.6)` rather than 0.28 for a
  single 8-slot array.
- One color per concept, the same in every scene of the episode; take colors from `ttviz.style`
  or define `ManimColor` constants at the top of the part file.
- Reading pace is set by `pause()`, not by `self.wait()` guesses; `pause(extra)` when the picture
  needs longer than the caption.

## Quick reference

| Task | Command (from the project root) |
|---|---|
| New project | `bash <skill>/scripts/bootstrap.sh <dir>` |
| Everything still renders | `.venv/bin/python -m pytest -q` |
| One scene, quickly | `.venv/bin/manim -ql episodes/epNN_x/part1.py S03_Beat` |
| Preview a part | `.venv/bin/python render.py episodes/epNN_x/part1.py` |
| Frames to look at | `.venv/bin/python stills.py episodes/epNN_x/part1.py` → `review/` |
| Re-render one scene (own `out/` file) | `… render.py <part> --scenes S03_Beat` |
| Rejoin after fixes (cached scenes are fast) | `… render.py <part>` |
| Final | `… render.py <part> --quality h [--narrate openai]` |

## Common mistakes

| Mistake | Fix |
|---|---|
| Writing scenes first and the sources file at the end | The research table exists before the first `Scene` |
| "CLRS says …" without opening CLRS | Fetch the page or file now; otherwise cut the claim or label it "our reasoning" |
| Captions of 20+ words that wrap or shrink | Split; one idea each |
| Picture drawn at y = −3.5 | It is under the caption band; move it up |
| Narration in the only cut | Silent captioned cut first; `--narrate` makes a second file |
| Checking a one-line fix by re-rendering the whole part | `--scenes` that scene first; rejoin with a plain `render.py` at the end |
| Judging the video from the code | Read the `review/` sheets; a label hidden behind a token or an arrow left dangling only shows in a frame |
| Narrated scene with no sound | Manim cache: `render.py --narrate` already disables it; don't call `manim` directly for narrated renders |
