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
    """Render bounded-memory original chord, bass and motif sketches on CPU."""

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
        unsupported = set(item.lower() for item in brief.instrumentation) - self.supported_instrumentation
        if unsupported:
            raise ValueError(f"unsupported procedural instrumentation: {sorted(unsupported)}")
        if output_path.suffix.lower() != ".wav":
            raise ValueError("procedural BGM renderer currently exports WAV only")
        if brief.duration_ms > 60000:
            raise ValueError("procedural sketch duration is limited to 60000 ms")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        rate = self.sample_rate_hz
        frames = max(1, rate * brief.duration_ms // 1000)
        # A recurring theme_id reuses the same deterministic musical seed across cues.
        seed_label = brief.theme_id or brief.cue_id
        rng = random.Random(int(hashlib.sha256(seed_label.encode()).hexdigest()[:8], 16))
        vibrato_phase = rng.random() * math.tau
        root = 110.0 if brief.mood.lower() in {"suspense", "dark", "sad"} else 130.81
        # Four-chord cycle, voiced in a compact register to avoid muddy low harmonics.
        chord_ratios = (
            (1.0, 1.189, 1.498),       # minor
            (0.891, 1.122, 1.335),     # suspended/darker movement
            (0.794, 1.0, 1.189),       # relative movement
            (1.0, 1.189, 1.414),       # open fifth colour
        )
        # Mood shapes the harmonic roots as well as the timbre. Each cue keeps
        # a coherent four-chord progression instead of repeating one fixed root.
        mood_key = brief.mood.lower()
        if mood_key in {"suspense", "dark", "sad"}:
            root_semitones = (0, -2, -5, -7)
        elif mood_key in {"calm", "peaceful", "serene"}:
            root_semitones = (0, 5, 2, 7)
        elif mood_key in {"hopeful", "uplifting", "happy"}:
            root_semitones = (0, 7, 9, 5)
        elif mood_key in {"epic", "heroic", "adventure"}:
            root_semitones = (0, 5, 7, 3)
        else:
            root_semitones = (0, -5, -2, -7)
        chord_seconds = 4.0
        intensity = max(0.0, min(1.0, float(brief.intensity)))
        instruments = {item.lower() for item in brief.instrumentation} or {"strings"}
        ambient = brief.style == "ambient"
        duration_seconds = brief.duration_ms / 1000.0
        attack = min(1.8 if ambient else 0.7, max(0.05, duration_seconds * 0.15))

        with wave.open(str(output_path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(rate)
            chunk = bytearray()
            for i in range(frames):
                t = i / rate
                chord_index = int(t / chord_seconds) % len(chord_ratios)
                chord = chord_ratios[chord_index]
                chord_root = root * (2.0 ** (root_semitones[chord_index] / 12.0))
                chord_phase = (t % chord_seconds) / chord_seconds
                fade_in = min(1.0, t / attack)
                fade_out = min(1.0, max(0.0, (duration_seconds - t) / min(1.5, max(0.05, duration_seconds * 0.15))))
                slow_motion = 0.96 + 0.04 * math.sin(2 * math.pi * 0.09 * t)
                vibrato = 1.0 + 0.0038 * math.sin(2 * math.pi * 5.1 * t + vibrato_phase)
                chord_attack = min(1.0, chord_phase * chord_seconds / 0.24)
                chord_release = min(1.0, (1.0 - chord_phase) * chord_seconds / 0.18)
                chord_envelope = min(chord_attack, chord_release)
                value = 0.0

                # Sustained chord bed with gentle harmonic colour.
                for note_index, ratio in enumerate(chord):
                    frequency = chord_root * ratio * vibrato
                    phase_offset = note_index * 0.17
                    if "strings" in instruments:
                        # Bowed-string-like additive tone: a bright harmonic stack,
                        # a lightly detuned ensemble layer, and a slow bow envelope.
                        harmonics = (
                            math.sin(2 * math.pi * frequency * t + phase_offset)
                            + 0.42 * math.sin(2 * math.pi * frequency * 2.0 * t + phase_offset)
                            + 0.22 * math.sin(2 * math.pi * frequency * 3.0 * t + phase_offset)
                            + 0.11 * math.sin(2 * math.pi * frequency * 4.0 * t + phase_offset)
                            + 0.055 * math.sin(2 * math.pi * frequency * 5.0 * t + phase_offset)
                        )
                        ensemble = math.sin(2 * math.pi * frequency * 1.003 * t + phase_offset + 0.08)
                        note_weight = 0.20 if note_index == 0 else 0.145
                        value += (harmonics + ensemble * 0.32) * note_weight * chord_envelope
                    else:
                        # Piano-like struck tone with stronger upper partials.
                        piano_tone = (
                            math.sin(2 * math.pi * frequency * t + phase_offset)
                            + 0.36 * math.sin(2 * math.pi * frequency * 2.01 * t + phase_offset)
                            + 0.16 * math.sin(2 * math.pi * frequency * 3.04 * t + phase_offset)
                            + 0.07 * math.sin(2 * math.pi * frequency * 4.08 * t + phase_offset)
                        )
                        value += piano_tone * (0.22 if note_index == 0 else 0.13)

                # Low sustained bass anchors the chord without overwhelming the pad.
                bass_envelope = min(1.0, t * 3.0)
                value += math.sin(2 * math.pi * (chord_root * 0.5) * t) * 0.12 * bass_envelope

                # A restrained, clearly pitched upper string motif prevents the pad
                # from collapsing into a static drone. Each note has its own attack/decay.
                if "strings" in instruments:
                    motif_step = int(t / 0.8)
                    motif_beat = t - motif_step * 0.8
                    # Re-voice the motif against the active chord so its contour
                    # develops with the harmony instead of looping as a fixed arpeggio.
                    motif_degree = (0, 1, 2, 1)[(motif_step + chord_index) % 4]
                    motif_ratio = chord[motif_degree]
                    motif_frequency = chord_root * motif_ratio * 2.0
                    motif_envelope = math.exp(-motif_beat * 2.4)
                    motif_phase = 2 * math.pi * motif_frequency * motif_beat
                    motif_tone = (
                        math.sin(motif_phase)
                        + 0.34 * math.sin(2 * motif_phase)
                        + 0.16 * math.sin(3 * motif_phase)
                        + 0.075 * math.sin(4 * motif_phase)
                    )
                    value += motif_tone * motif_envelope * 0.17 * chord_envelope

                # A restrained repeating upper-note motif gives the sketch a musical pulse.
                beat = t % 0.75
                motif_index = int(t / 0.75) % 3
                motif_frequency = chord_root * chord[motif_index] * 2.0
                pluck_phase = 2 * math.pi * motif_frequency * beat
                pluck_tone = (
                    math.sin(pluck_phase)
                    + 0.43 * math.sin(2.0 * pluck_phase * 1.0008)
                    + 0.20 * math.sin(3.0 * pluck_phase * 1.002)
                    + 0.09 * math.sin(4.0 * pluck_phase * 1.004)
                )
                pluck = math.exp(-beat * (4.2 if "piano" in instruments else 2.8)) * pluck_tone
                if "piano" in instruments:
                    value += pluck * 0.18
                elif not ambient:
                    value += pluck * 0.075

                # Orchestral sketches receive a quiet low accent at each chord change.
                if not ambient:
                    accent_phase = t % chord_seconds
                    accent = math.exp(-accent_phase * 8.0)
                    value += math.sin(2 * math.pi * chord_root * 0.5 * t) * accent * 0.055

                value *= slow_motion * fade_in * fade_out * (0.14 + intensity * 0.22)
                value += (rng.random() - 0.5) * 0.00035
                value = max(-0.88, min(0.88, value))
                chunk.extend(struct.pack("<h", int(value * 32767)))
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
