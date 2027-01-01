"""Procedural instrumental cue prototype; no vocals or lyrics."""
from __future__ import annotations

import math
import wave
from pathlib import Path
import tempfile

from .contracts import MusicCueRequest, MusicMood, MusicPackage

HANDOFF_SAMPLE_RATE = 24000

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


def _validate_sample_rate(sample_rate: int) -> None:
    if type(sample_rate) is not int or sample_rate != HANDOFF_SAMPLE_RATE:
        raise ValueError("Phase 1 BGM output must use 24000 Hz")


def render_cue(cue: MusicCueRequest, output_path: str | Path, *, sample_rate: int = HANDOFF_SAMPLE_RATE) -> Path:
    _validate_sample_rate(sample_rate)
    if not cue.instrumental_only or cue.allow_vocals or cue.allow_lyrics:
        raise ValueError("Only instrumental cues are supported")
    count = max(1, sample_rate * cue.duration_ms // 1000)
    frequencies = ROOTS[cue.mood]
    samples: list[int] = []
    for i in range(count):
        t = i / sample_rate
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


def render_package(package: MusicPackage, output_path: str | Path, *, sample_rate: int = HANDOFF_SAMPLE_RATE) -> Path:
    """Render instrumental cues onto one shared scene timeline."""
    _validate_sample_rate(sample_rate)
    if not package.cues:
        raise ValueError("BGM package must contain at least one instrumental cue to render")
    rendered: list[tuple[int, list[int]]] = []
    end = 0
    with tempfile.TemporaryDirectory() as tmp:
        for index, cue in enumerate(package.cues):
            path = render_cue(cue, Path(tmp) / (str(index) + ".wav"), sample_rate=sample_rate)
            with wave.open(str(path), "rb") as wav:
                data = wav.readframes(wav.getnframes())
                samples = [int.from_bytes(data[i:i+2], "little", signed=True) for i in range(0, len(data), 2)]
            start = cue.start_ms * sample_rate // 1000
            rendered.append((start, samples))
            end = max(end, start + len(samples))
    mix = [0.0] * end
    for start, samples in rendered:
        for i, sample in enumerate(samples):
            mix[start + i] += sample
    peak = max((abs(x) for x in mix), default=0.0)
    scale = min(1.0, 0.95 * 32767 / peak) if peak else 1.0
    pcm = [max(-32768, min(32767, int(x * scale))) for x in mix]
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"".join(x.to_bytes(2, "little", signed=True) for x in pcm))
    return path
