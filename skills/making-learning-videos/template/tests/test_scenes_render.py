"""Smoke test: every scene of every episode renders its last frame without error."""
import ast
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCENE_FILES = sorted((ROOT / "episodes").glob("ep*/*.py"))


def scene_names(path: Path) -> list[str]:
    tree = ast.parse(path.read_text())
    # Scene classes only: helpers such as a shared diagram class are skipped
    return [
        n.name for n in tree.body
        if isinstance(n, ast.ClassDef) and not n.name.startswith("_")
        and any(getattr(b, "id", "").endswith("Scene") for b in n.bases)
    ]


CASES = [(path, name) for path in SCENE_FILES for name in scene_names(path)]


@pytest.mark.parametrize("path,name", CASES, ids=[f"{p.parent.name}/{n}" for p, n in CASES])
def test_scene_renders(path, name, tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "manim", "render", "-ql", "-s", "--disable_caching",
         "--media_dir", str(tmp_path), str(path), name],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout[-3000:] + result.stderr[-3000:]
    assert list(tmp_path.rglob("*.png")), "no frame was written"


def test_there_are_scenes_to_render():
    assert CASES
