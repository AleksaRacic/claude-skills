import subprocess
import sys
import textwrap
from pathlib import Path

import soundfile as sf

from ttviz.narration import FakeNarrator, spoken_form

ROOT = Path(__file__).resolve().parents[1]


def test_spoken_form_reads_hardware_terms_aloud():
    assert spoken_form("Dst holds 16 tiles") == "dest holds 16 tiles"
    assert spoken_form("over NoC 0") == "over knock 0"
    assert spoken_form("C = A + B") == "C equals A plus B"
    assert spoken_form("1.6× faster") == "1.6 times faster"
    assert spoken_form("32 × 32") == "32 by 32"
    assert spoken_form("cb_out and SrcA") == "C B out and source A"
    assert spoken_form("the KV cache") == "the K V cache"
    assert spoken_form("70 KB per token, 2.3 GB per 32K chat") == "70 kilobytes per token, 2.3 gigabytes per 32 K chat"


def test_spoken_form_leaves_ordinary_words_alone():
    text = "Prefill reads the whole prompt in one pass."
    assert spoken_form(text) == text


def test_fake_narrator_caches_by_text(tmp_path):
    narrator = FakeNarrator(cache_dir=tmp_path)
    path1, dur1 = narrator.speak("one two three four")
    path2, dur2 = narrator.speak("one two three four")
    assert path1 == path2 and dur1 == dur2 > 0
    assert abs(sf.info(path1).duration - dur1) < 0.01


def test_narrated_scene_waits_for_the_voice(tmp_path):
    scene_file = tmp_path / "tiny.py"
    scene_file.write_text(textwrap.dedent("""
        from ttviz import CaptionedScene

        class Tiny(CaptionedScene):
            def construct(self):
                self.say("one two three four five six seven eight nine ten")
                self.say("eleven twelve")
                self.pause()
    """))
    env = {"TTV_NARRATOR": "fake", "TTV_NARRATION_CACHE": str(tmp_path / "cache"), "PATH": "/usr/bin:/bin:/opt/homebrew/bin",
           "PYTHONPATH": str(ROOT)}
    result = subprocess.run(
        [sys.executable, "-m", "manim", "render", "-ql", "--disable_caching", "--media_dir", str(tmp_path / "media"),
         str(scene_file), "Tiny"],
        cwd=ROOT, capture_output=True, text=True, env=env,
    )
    assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
    video = next((tmp_path / "media").rglob("Tiny.mp4"))
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration",
                            "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout
    assert "audio" in probe
    duration = float([line for line in probe.splitlines() if line.replace(".", "").isdigit()][-1])
    # FakeNarrator speaks 0.3 s per word: 10 + 2 words, and the second line must not start before the first ends
    assert duration >= 0.3 * 12
