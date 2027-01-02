"""Versioned handoff manifest for instrumental BGM draft WAVs."""
from __future__ import annotations

import json
from pathlib import Path

from .contracts import MusicBrief
from .procedural import BgmDraft


def write_bgm_manifest(brief: MusicBrief, draft: BgmDraft, output_path: Path) -> Path:
    if draft.cue_id != brief.cue_id:
        raise ValueError("draft cue_id does not match approved MusicBrief")
    if not draft.qc.passed or draft.sha256 != draft.qc.sha256:
        raise ValueError("BGM draft must pass technical WAV QC before manifest export")
    payload = {
        "schema_version": 1,
        "asset_type": "instrumental_bgm",
        "status": draft.status,
        "cue": {
            "cue_id": brief.cue_id,
            "scene_id": brief.scene_id,
            "start_ms": brief.start_ms,
            "duration_ms": brief.duration_ms,
            "mood": brief.mood,
            "style": brief.style,
            "intensity": brief.intensity,
            "instrumentation": list(brief.instrumentation),
            "loop_intent": brief.loop_intent,
            "theme_id": brief.theme_id,
        },
        "output": {
            "file_name": draft.path.name,
            "format": "wav",
            "sample_rate_hz": draft.sample_rate_hz,
            "channels": draft.qc.channels,
            "sample_width_bytes": draft.qc.sample_width_bytes,
            "sha256": draft.sha256,
        },
        "technical_qc": {
            "passed": draft.qc.passed,
            "peak_abs": draft.qc.peak_abs,
            "rms_abs": draft.qc.rms_abs,
            "rms_dbfs": draft.qc.rms_dbfs,
            "clipped_samples": draft.qc.clipped_samples,
            "zero_samples": draft.qc.zero_samples,
            "total_samples": draft.qc.total_samples,
        },
        "provenance": {
            "asset_id": f"bgm-{brief.cue_id}-{draft.sha256[:12]}",
            "content_sha256": draft.sha256,
            "source_repository": "BgmMason-TS",
            "acquisition_route": "procedural",
            "source": "original BgmMason-TS CPU procedural renderer",
            "license_or_permission": "original generated instrumental audio; no third-party sample or model assets used",
        },
        "instrumental_review": {
            "status": "pending",
            "required_checks": ["vocals", "lyrics", "speech", "embedded_sfx"],
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_suffix(output_path.suffix + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    temporary.replace(output_path)
    return output_path.resolve()
