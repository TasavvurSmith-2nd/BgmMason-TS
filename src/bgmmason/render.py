"""Procedural instrumental cue prototype; no vocals or lyrics."""
from __future__ import annotations

import math
import wave
from pathlib import Path

from .contracts import MusicCueRequest, MusicMood

# Simple triads used only as a deterministic prototype palette.
ROOTS = {
    MusicMood.PEACEFUL: (220.00, 261.63, 329.63),
    MusicMood.CURIOUS: (196.00, 246.94, 293.66),
    MusicMood.TENSE: (110.00, 130.81, 155.56),
    MusicMood.HORROR: (73.42, 87.31, 110.00),
    MusicMood.URGENT: (146.83, 174.61, 220.00),
    MusicMood.MAGICAL: (261.63, 329.63, 392.00),
    MusicMood.TRIUMPHANT: (196.00, 246.94, 293.66),
    MusicMood.SAD: (164.81, 196.00, 246.94),
}


def render_cue(cue: MusicCueRequest, output_path: str | Path, *, sample_rate: int = 24000) -> Path:
    if not cue.instrumental_only or cue.allow_vocals or cue.allow_lyrics:
        raise ValueError("Only instrumental cues are supported")
    count = max(1, int(sample_rate * cue.duration_ms / 1000))
    frequencies = ROOTS[cue.mood]
    samples: list[int] = []
    for i in range(count):
        t = i / sample_rate
        progress = i / count
        # Slow, overlapping pad tones; deliberately simple prototype timbre.
        tone = sum(math.sin(2 * math.pi * f * t) for f in frequencies) / len(frequencies)
        shimmer = 0.12 * math.sin(2 * math.pi * frequencies[1] * 2.01 * t)
        fade = min(1.0, i / max(1, sample_rate // 2), (count - i) / max(1, sample_rate))
        value = (tone * 0.78 + shimmer) * fade * cue.intensity * 0.28
        samples.append(max(-32768, min(32767, int(value * 32767))))
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(int(v).to_bytes(2, "little", signed=True) for v in samples))
    return path
