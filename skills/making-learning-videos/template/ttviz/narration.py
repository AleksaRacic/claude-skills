"""Voice for the captions. Off unless TTV_NARRATOR is set (render.py --narrate does that).

A narrator turns one caption into a WAV, cached by its text and settings, and says how long it runs.
CaptionedScene plays it under the caption and waits for it, see captions.py.
"""
import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np
import soundfile as sf

__all__ = ["spoken_form", "Narrator", "FakeNarrator", "OpenAINarrator", "KokoroNarrator", "narrator_from_env"]

ROOT = Path(__file__).resolve().parents[1]
USER_ENV = Path.home() / ".config" / "learning-videos" / ".env"
SAMPLE_RATE = 24000

# How on-screen terms are said aloud. Whole words only, applied in order.
SPOKEN = [
    (r"C = A \+ B", "C equals A plus B"),
    (r"(\d)×", r"\1 times"),
    (r" × ", " by "),
    (r"\bfp32_dest_acc_en\b", "the F P thirty-two dest accumulation flag"),
    (r"\bdst_full_sync_en\b", "the dest full sync flag"),
    (r"\bcb_in([01])\b", r"C B in \1"),
    (r"\bcb_in\b", "C B in"),
    (r"\bcb_out\b", "C B out"),
    (r"\bSrc([AB])\b", r"source \1"),
    (r"\bDst\b", "dest"),
    (r"\bNoC\b", "knock"),
    (r"\bDM([01])\b", r"D M \1"),
    (r"\bKV\b", "K V"),
    (r"\bSDPA\b", "S D P A"),
    (r"\bFLOPs\b", "flops"),
    (r"\bKB\b", "kilobytes"),
    (r"\bGB\b", "gigabytes"),
    (r"\b(\d+)K\b", r"\1 K"),
    (r"\bMB\b", "megabytes"),
    (r"\bRISC-V\b", "risk five"),
    (r"\btt-metal\b", "T T metal"),
    (r"\bQ(\d)\b", r"Q \1"),
    # Remaining code identifiers: read the underscores as spaces
    (r"\b([a-z]+(?:_[a-z0-9]+)+)\b", lambda m: m.group(1).replace("_", " ")),
]


def spoken_form(text: str) -> str:
    for pattern, replacement in SPOKEN:
        text = re.sub(pattern, replacement, text)
    return text


class Narrator:
    """Base class: subclasses implement synthesize(text) -> float32 samples at 24 kHz."""

    name = "base"

    def __init__(self, cache_dir: Path | None = None):
        default = os.environ.get("TTV_NARRATION_CACHE") or ROOT / "media" / "narration" / self.name
        self.cache_dir = Path(cache_dir or default)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def settings(self) -> dict:
        return {}

    def speak(self, text: str) -> tuple[Path, float]:
        key = hashlib.sha256(json.dumps({"text": text, **self.settings()}, sort_keys=True).encode()).hexdigest()[:20]
        path = self.cache_dir / f"{key}.wav"
        if not path.exists():
            audio = self.synthesize(text)
            sf.write(path, audio, SAMPLE_RATE)
        return path, sf.info(path).duration

    def synthesize(self, text: str) -> np.ndarray:
        raise NotImplementedError


class FakeNarrator(Narrator):
    """Silence, 0.3 s per word. For tests: exercises the timing without any model."""

    name = "fake"

    def synthesize(self, text: str) -> np.ndarray:
        return np.zeros(int(0.3 * len(text.split()) * SAMPLE_RATE), dtype=np.float32)


class OpenAINarrator(Narrator):
    name = "openai"
    INSTRUCTIONS = (
        "A calm, clear teacher explaining computer hardware to a curious engineer. "
        "Warm and unhurried, natural American English. Slow down slightly on technical terms "
        "and numbers. Never sound like an advert."
    )

    def __init__(self, voice: str = "cedar", model: str = "gpt-4o-mini-tts", instructions: str | None = None, **kwargs):
        self.voice, self.model = voice, model
        self.instructions = instructions or self.INSTRUCTIONS
        super().__init__(**kwargs)

    def settings(self) -> dict:
        return {"service": "openai", "voice": self.voice, "model": self.model, "instructions": self.instructions}

    def synthesize(self, text: str) -> np.ndarray:
        from dotenv import load_dotenv
        from openai import OpenAI

        # The project's .env first, then the user-level file, so a fresh project can narrate without a copy
        # of the key; neither overrides a key already in the environment
        load_dotenv(ROOT / ".env")
        load_dotenv(USER_ENV)
        if not os.environ.get("OPENAI_API_KEY"):
            raise RuntimeError(
                f"OPENAI_API_KEY not set: put OPENAI_API_KEY=... in {ROOT / '.env'} or {USER_ENV}"
            )
        client = OpenAI()
        # pcm: raw 16-bit little-endian mono at 24 kHz, so no WAV header to trust
        response = client.audio.speech.create(
            model=self.model, voice=self.voice, input=text, instructions=self.instructions, response_format="pcm",
        )
        return np.frombuffer(response.content, dtype="<i2").astype(np.float32) / 32768.0


class KokoroNarrator(Narrator):
    """Local, free. Needs `pip install kokoro` (pulls in torch)."""

    name = "kokoro"
    _pipelines: dict = {}

    def __init__(self, voice: str = "am_michael", speed: float = 1.0, **kwargs):
        self.voice, self.speed = voice, speed
        super().__init__(**kwargs)

    def settings(self) -> dict:
        return {"service": "kokoro", "voice": self.voice, "speed": self.speed}

    def synthesize(self, text: str) -> np.ndarray:
        from kokoro import KPipeline

        pipe = self._pipelines.setdefault("a", KPipeline(lang_code="a"))
        return np.concatenate([a for _, _, a in pipe(text, voice=self.voice, speed=self.speed)])


NARRATORS = {"fake": FakeNarrator, "openai": OpenAINarrator, "kokoro": KokoroNarrator}


def narrator_from_env() -> Narrator | None:
    name = os.environ.get("TTV_NARRATOR", "").strip()
    if not name:
        return None
    if name not in NARRATORS:
        raise ValueError(f"TTV_NARRATOR={name!r}; expected one of {sorted(NARRATORS)}")
    return NARRATORS[name]()
