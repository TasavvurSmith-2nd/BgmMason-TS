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
            "path": str(audio_path),
            "format": "wav_pcm_s16le_mono",
            "sample_rate": sample_rate,
        },
        "cues": cues,
    }
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
