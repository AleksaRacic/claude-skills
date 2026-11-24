"""Render every scene of an episode part and join them into one MP4.

    python render.py episodes/ep01_prefill/part1.py            # 720p preview
    python render.py episodes/ep01_prefill/part1.py --quality h  # 1080p final
    python render.py episodes/ep01_prefill/part1.py --narrate openai  # spoken captions (see docs/narration.md)
"""
import argparse
import ast
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUALITY_DIRS = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}


def scene_names(path: Path) -> list[str]:
    tree = ast.parse(path.read_text())
    # Scene classes only: helpers such as a shared diagram class are skipped
    return [
        n.name for n in tree.body
        if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
        and any(getattr(b, "id", "").endswith("Scene") for b in n.bases)
    ]


def has_audio(clip: Path) -> bool:
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type",
         "-of", "csv=p=0", str(clip)],
        capture_output=True, text=True, check=True,
    )
    return "audio" in probe.stdout


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--quality", choices=QUALITY_DIRS, default="m")
    parser.add_argument("--scenes", nargs="*", help="only these scenes (default: all, in file order)")
    parser.add_argument("--narrate", choices=["openai", "kokoro", "fake"], help="speak the captions with this voice")
    args = parser.parse_args()

    path = args.file.resolve()
    scenes = args.scenes or scene_names(path)
    # One media dir per episode (parallel renders of different episodes never share scene paths), and
    # narrated clips apart from silent ones
    media = ROOT / ("media" if not args.narrate else f"media_narrated_{args.narrate}") / path.parent.name
    env = dict(os.environ)
    # A scene whose animations all come from Manim's cache loses its narration track, so narrated
    # renders skip the cache (the speech itself stays cached in media/narration)
    caching = []
    if args.narrate:
        env["TTV_NARRATOR"] = args.narrate
        caching = ["--disable_caching"]
    subprocess.run(
        [sys.executable, "-m", "manim", "render", f"-q{args.quality}", "--media_dir", str(media),
         *caching, str(path), *scenes],
        cwd=ROOT, check=True, env=env,
    )

    videos_dir = media / "videos" / path.stem / QUALITY_DIRS[args.quality]
    clips = [videos_dir / f"{name}.mp4" for name in scenes]
    missing = [c for c in clips if not c.exists()]
    if missing:
        sys.exit(f"missing clips: {missing}")
    if args.narrate:
        silent = [c for c in clips if not has_audio(c)]
        if silent:
            sys.exit(f"narrated clips without audio: {silent}")

    out_dir = ROOT / "out"
    out_dir.mkdir(exist_ok=True)
    suffix = f"_narrated_{args.narrate}" if args.narrate else ""
    out = out_dir / f"{path.parent.name}_{path.stem}_{QUALITY_DIRS[args.quality]}{suffix}.mp4"
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as listing:
        listing.writelines(f"file '{c}'\n" for c in clips)
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", listing.name,
         "-c", "copy", str(out)],
        check=True,
    )
    print(out)


if __name__ == "__main__":
    main()
