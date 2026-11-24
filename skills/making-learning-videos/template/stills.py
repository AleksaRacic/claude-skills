"""Contact sheets of a rendered part, one PNG per scene, so the frames can be looked at.

    python stills.py episodes/ep01_topic/part1.py              # from the 720p preview clips
    python stills.py episodes/ep01_topic/part1.py --quality h  # from the 1080p clips
    python stills.py out/ep01_topic_part1_720p30.mp4           # one sheet for a joined video

Writes review/<episode>/<scene>.png: up to 12 evenly spaced frames, left to right, top to bottom, each
stamped with its time. Run after render.py, from anywhere.
"""
import argparse
import ast
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent  # the project root: stills.py lives next to render.py
QUALITY_DIRS = {"l": "480p15", "m": "720p30", "h": "1080p60", "k": "2160p60"}
COLS = 4
MAX_FRAMES = 12


def scene_names(path: Path) -> list[str]:
    tree = ast.parse(path.read_text())
    return [
        n.name for n in tree.body
        if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
        and any(getattr(b, "id", "").endswith("Scene") for b in n.bases)
    ]


def duration(clip: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(clip)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def sheet(clip: Path, out: Path) -> Path:
    secs = duration(clip)
    n = max(4, min(MAX_FRAMES, math.ceil(secs / 3)))
    rows = math.ceil(n / COLS)
    interval = secs / n
    stamp = "drawtext=text='%{pts\\:hms}':fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6:x=8:y=8"
    base = f"fps=1/{interval:.4f},scale=480:-1,tile={COLS}x{rows}:padding=4:color=0x333333"
    out.parent.mkdir(parents=True, exist_ok=True)
    for vf in (f"{stamp},{base}", base):  # fall back to unstamped frames if drawtext is unavailable
        result = subprocess.run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", str(clip), "-vf", vf, "-frames:v", "1", str(out)],
            capture_output=True, text=True,
        )
        if result.returncode == 0:
            return out
    sys.exit(f"ffmpeg failed on {clip}: {result.stderr[-500:]}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("target", type=Path, help="a part .py (one sheet per scene) or an .mp4 (one sheet)")
    parser.add_argument("--quality", choices=QUALITY_DIRS, default="m")
    parser.add_argument("--narrate", help="read the narrated clips instead (media_narrated_<name>/)")
    args = parser.parse_args()
    target = args.target.resolve()
    review = ROOT / "review"

    if target.suffix == ".mp4":
        print(sheet(target, review / f"{target.stem}.png"))
        return

    media = ROOT / ("media" if not args.narrate else f"media_narrated_{args.narrate}") / target.parent.name
    clips_dir = media / "videos" / target.stem / QUALITY_DIRS[args.quality]
    names = scene_names(target)
    missing = [n for n in names if not (clips_dir / f"{n}.mp4").exists()]
    if missing:
        sys.exit(f"not rendered yet (run render.py first): {missing}")
    for name in names:
        print(sheet(clips_dir / f"{name}.mp4", review / target.parent.name / f"{target.stem}_{name}.png"))


if __name__ == "__main__":
    main()
