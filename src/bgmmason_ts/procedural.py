"""Original deterministic CPU-only instrumental BGM sketch renderer.

Outputs are arrangement sketches, never production-approved cinematic music.
Human listening review remains mandatory before handoff.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
from pathlib import Path
import random
import struct
import wave

from .contracts import MusicBrief
from .wav_qc import WavQC, inspect_wav


@dataclass(frozen=True)
class BgmDraft:
    path: Path
    cue_id: str
    duration_ms: int
    sample_rate_hz: int
    sha256: str
    qc: WavQC
    engine_id: str = "bgm-procedural-cpu-v1"
    status: str = "draft_requires_listening_review"


class ProceduralBgmRenderer:
    """Render original harmonic instrumental sketches with bounded CPU/memory."""

    engine_id = "bgm-procedural-cpu-v1"
    sample_rate_hz = 24000
    supported_styles = frozenset({"ambient", "orchestral"})
    supported_instrumentation = frozenset({"strings", "piano"})

    def render_draft(self, brief: MusicBrief, output_path: Path) -> BgmDraft:
        if not brief.approved:
            raise ValueError("only Director-approved music briefs may be rendered")
        if brief.style not in self.supported_styles:
            raise ValueError(f"unsupported procedural BGM style: {brief.style}")
        if brief.loop_intent:
            raise ValueError("loop intent is not supported by this procedural sketch renderer")
        unsupported_instruments = set(item.lower() for item in brief.instrumentation) - self.supported_instrumentation
        if unsupported_instruments:
            raise ValueError(f"unsupported procedural instrumentation: {sorted(unsupported_instruments)}")
        if output_path.suffix.lower() != ".wav":
            raise ValueError("procedural BGM renderer currently exports WAV only")
        if brief.duration_ms > 60000:
            raise ValueError("procedural sketch duration is limited to 60000 ms")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        rate = self.sample_rate_hz
        frames = max(1, rate * brief.duration_ms // 1000)
        rng = random.Random(int(hashlib.sha256(brief.cue_id.encode()).hexdigest()[:8], 16))
        # Slow minor/major-adjacent chord cycle; instrumentation labels select simple timbral weights.
        root = 110.0 if brief.mood.lower() in {"suspense", "dark", "sad"} else 130.81
        chords = ((1.0, 1.189, 1.498), (1.0, 1.26, 1.498),
                  (0.891, 1.122, 1.335), (1.0, 1.189, 1.414))
        chord_seconds = 4.0
        intensity = max(0.0, min(1.0, float(brief.intensity)))
        instrumentation = " ".join(brief.instrumentation).lower()
        attack = 1.8 if brief.style == "ambient" else 0.7
        with wave.open(str(output_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            chunk = bytearray()
            for i in range(frames):
                t = i / rate
                chord_index = int(t / chord_seconds) % len(chords)
                chord = chords[chord_index]
                phase = (t % chord_seconds) / chord_seconds
                fade_in = min(1.0, t / attack)
                fade_out = min(1.0, max(0.0, (brief.duration_ms / 1000 - t) / 1.5))
                motion = 0.92 + 0.08 * math.sin(2 * math.pi * 0.11 * t)
                sample_value = 0.0
                for j, ratio in enumerate(chord):
                    freq = root * ratio * (1.0 if j == 0 else 2.0)
                    partial = math.sin(2 * math.pi * freq * t)
                    partial += 0.22 * math.sin(2 * math.pi * freq * 2.01 * t)
                    weight = (0.55 if j == 0 else 0.32)
                    if "strings" in instrumentation:
                        weight *= 1.12
                    if "piano" in instrumentation:
                        partial = math.sin(2 * math.pi * freq * t) * math.exp(-phase * 1.8)
                    sample_value += partial * weight
                if brief.style == "orchestral":
                    sample_value += 0.10 * math.sin(2 * math.pi * root * 0.5 * t)
                # Tiny seeded variation avoids identical phase texture without stochastic loud transients.
                sample_value *= motion * fade_in * fade_out * (0.16 + intensity * 0.22)
                sample_value += (rng.random() - 0.5) * 0.0008
                sample_value = max(-0.88, min(0.88, sample_value))
                chunk.extend(struct.pack("<h", int(sample_value * 32767)))
                if len(chunk) >= 8192:
                    wav.writeframesraw(chunk)
                    chunk.clear()
            if chunk:
                wav.writeframesraw(chunk)
        qc = inspect_wav(output_path)
        if not qc.passed:
            raise RuntimeError("generated BGM draft failed technical WAV QC")
        return BgmDraft(output_path.resolve(), brief.cue_id, brief.duration_ms,
                        rate, qc.sha256, qc)
