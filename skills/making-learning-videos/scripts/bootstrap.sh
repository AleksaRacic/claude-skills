#!/usr/bin/env bash
# Set up a learning-videos project from the skill's template: copies files that don't exist yet (never
# overwrites), makes a Python 3.13 venv with uv, installs manim and friends, checks the tools, runs the
# ttviz unit tests.
#   bash scripts/bootstrap.sh <project-dir>
set -euo pipefail
target=${1:?usage: bootstrap.sh <project-dir>}
skill=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$target"
target=$(cd "$target" && pwd)

(cd "$skill/template" && find . -type f -not -name '.DS_Store') | while read -r f; do
  rel=${f#./}
  [ "$rel" = "gitignore" ] && rel=".gitignore"
  dest="$target/$rel"
  if [ ! -e "$dest" ]; then
    mkdir -p "$(dirname "$dest")"
    cp "$skill/template/$f" "$dest"
  fi
done

cd "$target"
[ -d .venv ] || uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -q manim pytest numpy soundfile python-dotenv openai

for t in ffmpeg ffprobe latex dvisvgm; do
  command -v "$t" >/dev/null || echo "WARNING: $t is not on PATH (ffmpeg/ffprobe: rendering; latex+dvisvgm: MathTex)"
done
PYTHONWARNINGS=ignore .venv/bin/python -m pytest -q tests/test_ttviz.py tests/test_ttviz_tt.py tests/test_ttviz_mem.py tests/test_ttviz_code_cb.py
if grep -qs '^OPENAI_API_KEY=' .env "$HOME/.config/learning-videos/.env"; then
  echo "narration: OpenAI key found (render.py --narrate openai)"
else
  echo "narration: no OPENAI_API_KEY in .env or ~/.config/learning-videos/.env; silent renders only until one is added"
fi
echo "ready: $target"
