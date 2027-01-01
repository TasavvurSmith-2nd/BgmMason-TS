"""Machine-readable Phase 1 instrumental BGM handoff manifest."""
from __future__ import annotations

import json
from pathlib import Path

from .contracts import MusicPackage


def write_manifest(
    package: MusicPackage,
    audio_path: str | Path,
    output_path: str | Path,
    *,
    sample_rate: int = 24000,
) -> Path:
    """Write cue timing, instrumental policy and fallback provenance."""
    if not isinstance(package, MusicPackage):
        raise ValueError("package must be a MusicPackage instance")
    if type(sample_rate) is not int or sample_rate != 24000:
        raise ValueError("Phase 1 handoff audio must use 24000 Hz")
    if not isinstance(audio_path, (str, Path)) or not str(audio_path).strip():
        raise ValueError("audio_path must be a non-empty string or Path")
    if not isinstance(output_path, (str, Path)) or not str(output_path).strip():
        raise ValueError("output_path must be a non-empty string or Path")
    if not package.cues:
        raise ValueError("BGM manifest requires at least one instrumental cue")
    audio_value = str(audio_path)
    cues = [
        {
            "cue_id": cue.cue_id,
            "scene_id": cue.scene_id,
            "mood": cue.mood.value,
            "start_ms": cue.start_ms,
            "duration_ms": cue.duration_ms,
            "intensity": cue.intensity,
            "loop": cue.loop,
            "notes": cue.notes,
            "instrumental_only": True,
            "allow_vocals": False,
            "allow_lyrics": False,
        }
        for cue in package.cues
    ]
    payload = {
        "schema_version": "1.0",
        "engine": "BgmMason-TS",
        "status": "prototype",
        "provenance": {
            "source_type": "procedural_test_fallback",
            "external_asset": False,
            "production_quality_approved": False,
            "license_review": "not_applicable_no_external_asset",
        },
        "scene_id": package.scene_id,
        "timeline_id": package.timeline_id,
        "audio": {
            "path": audio_value,
            "format": "wav_pcm_s16le_mono",
            "sample_rate": 24000,
        },
        "cues": cues,
    }
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
