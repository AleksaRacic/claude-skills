# Narration

How voice is added to a part, as built in tt-videos on 12 Oct 2026 (`docs/narration.md` there has the
tool comparison and the Kokoro measurements).

## Setup

| Narrator | Needs | Cost |
|---|---|---|
| `openai` | `openai`, `python-dotenv` (bootstrap installs both) and `OPENAI_API_KEY` | about $0.015 per audio minute: a 5-minute part is under $0.10 |
| `kokoro` | `uv pip install --python .venv/bin/python kokoro` (pulls in torch, ~1 GB) | free, local, about 3.5× real time on an M2 |
| `fake` | nothing | silence, 0.3 s per word; what the tests use |

Where the OpenAI key is read from, in order; the first hit wins and nothing overrides a key already in
the environment:

1. `OPENAI_API_KEY` in the shell environment
2. `<project>/.env` (git-ignored by the template's `.gitignore`)
3. `~/.config/learning-videos/.env` (template projects only; `tt-videos/ttviz/narration.py` reads
   only its own `.env`)

Missing everywhere: the render fails with `OPENAI_API_KEY not set: put OPENAI_API_KEY=... in <paths>`.
To set it up on a new machine: `mkdir -p ~/.config/learning-videos && chmod 700 ~/.config/learning-videos`,
then write `OPENAI_API_KEY=sk-...` into `~/.config/learning-videos/.env` and `chmod 600` it.

## How it plugs in

- `CaptionedScene.say(text)` with `TTV_NARRATOR` set (what `render.py --narrate` exports) also
  synthesizes `spoken_form(text)` to a WAV, adds it to the scene with `add_sound`, and records when the
  voice ends. `pause()` then waits for the voice plus 0.35 s instead of the reading time, and the next
  `say()` never starts while the previous line is still playing. So the narrated cut is longer than the
  silent one (tt-videos episode 5: 6:25 silent, 8:30 narrated).
- Clips are cached in `media/narration/<narrator>/<hash>.wav`, keyed by the text and the voice settings
  (model, voice, instructions). Changing `OpenAINarrator.INSTRUCTIONS` re-synthesizes every line.
- `render.py --narrate NAME` renders into `media_narrated_NAME/` with Manim's cache disabled (a scene
  served entirely from the cache loses its sound), checks every clip has an audio stream, and joins to
  `out/<episode>_<part>_<quality>_narrated_NAME.mp4`.

## Voice settings

`ttviz/narration.py`:

- `OpenAINarrator(voice="cedar", model="gpt-4o-mini-tts", instructions=INSTRUCTIONS)`. The default
  instructions: "A calm, clear teacher explaining computer hardware to a curious engineer. Warm and
  unhurried, natural American English. Slow down slightly on technical terms and numbers. Never sound
  like an advert." Edit them for a different subject; other OpenAI voices: `alloy`, `ash`, `coral`,
  `echo`, `fable`, `onyx`, `nova`, `sage`, `shimmer`.
- `KokoroNarrator(voice="am_michael", speed=1.0)`; ~0.9 suits technical content; blend voices with
  `"am_michael,af_heart"`; inline pronunciation with `[Tensix](/tˈɛnsɪks/)`.

## Pronunciation

`SPOKEN` in `ttviz/narration.py` is an ordered list of regex rules applied to every caption before it is
spoken: "Dst" → "dest", "NoC" → "knock", `cb_out` → "C B out", "SDPA" → "S D P A", "1.6×" → "1.6 times",
"32 × 32" → "32 by 32", and `snake_case` identifiers read with spaces. Add a row when a voice misreads a
term, and a line to `tests/test_narration.py`. For one caption, `say(text, spoken="what to say instead")`.

## Review

Claude cannot listen, so check what can be checked:

- `render.py` already fails on a clip without audio.
- `stills.py <part> --narrate openai`: the timing is different, so read the sheets again for beats that
  now end on a leftover or a caption that changed before its picture.
- `ffprobe -show_entries format=duration` on the narrated file; compare with the silent cut.
- Ask the user to listen for misreads; fix with `spoken_form` rows, which only re-synthesize the
  changed lines (the cache is per line).

## Both cuts on the site

`data/build_videos.py` in tt-investigation takes a narrated and a silent file name per episode and
renders a Narrated/Silent toggle; episodes with only a silent file show a "silent" tag.
