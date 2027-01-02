"""Versioned BGM selection manifest and SpeechMason handoff."""
from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Iterable

from .library import BgmLibrary, BgmPlacement


SCHEMA_VERSION = "1.0"
ISSUER = "BgmMason-TS"


def build_manifest(library: BgmLibrary, placements: Iterable[BgmPlacement],
                   request_id: str, timeline_duration_ms: int) -> dict:
    if not request_id.strip() or timeline_duration_ms <= 0:
        raise ValueError("request_id and positive timeline duration are required")
    rows = []
    by_id = {asset.asset_id: asset for asset in library.assets}
    for placement in placements:
        if placement.asset_id not in by_id:
            raise ValueError(f"placement references unknown asset: {placement.asset_id}")
        asset = by_id[placement.asset_id]
        if placement.start_ms < 0 or placement.duration_ms <= 0 or placement.start_ms + placement.duration_ms > timeline_duration_ms:
            raise ValueError("placement falls outside the authoritative timeline")
        rows.append({
            "placement": asdict(placement),
            "asset": {
                "asset_id": asset.asset_id, "path": asset.path, "title": asset.title,
                "mood": asset.mood, "style": asset.style, "tags": list(asset.tags),
                "instrumentation": list(asset.instrumentation), "theme_id": asset.theme_id,
                "sha256": asset.sha256, "provenance": asdict(asset.provenance),
                "rights_verified": asset.rights_verified,
                "instrumental_review": asdict(asset.instrumental_review),
            },
        })
    return {"schema_version": SCHEMA_VERSION, "issued_by": ISSUER,
            "request_id": request_id, "timeline_duration_ms": timeline_duration_ms,
            "production_ready": all(
                row["asset"]["instrumental_review"]["status"] == "approved"
                and row["asset"]["rights_verified"] is True
                for row in rows
            ),
            "placements": rows}


def write_manifest(path: Path, manifest: dict) -> None:
    Path(path).write_text(json.dumps(manifest, ensure_ascii=False, indent=2,
                                     sort_keys=True) + "\n", encoding="utf-8")
