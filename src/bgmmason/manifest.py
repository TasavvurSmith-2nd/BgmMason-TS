"""Machine-readable Phase 1 instrumental BGM handoff manifest."""
from __future__ import annotations
import json
from pathlib import Path
from .contracts import MusicPackage

def write_manifest(package: MusicPackage, audio_path: str | Path, output_path: str | Path, *, sample_rate: int = 24000) -> Path:
    """Write cue timing and explicitly record the instrumental-only policy."""
    cues = [
        {"cue_id": c.cue_id, "scene_id": c.scene_id, "mood": c.mood.value,
         "start_ms": c.start_ms, "duration_ms": c.duration_ms, "intensity": c.intensity,
         "loop": c.loop, "notes": c.notes, "instrumental_only": True,
         "allow_vocals": False, "allow_lyrics": False}
        for c in package.cues
    ]
    payload = {"schema_version": "1.0", "engine": "BgmMason-TS", "status": "prototype",
               "scene_id": package.scene_id, "timeline_id": package.timeline_id,
               "audio": {"path": str(audio_path), "format": "wav_pcm_s16le_mono", "sample_rate": sample_rate},
               "cues": cues}
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
