"""Versioned BGM selection manifest and verified PCM16 SpeechMason handoff."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import re
import wave
from typing import Iterable, Mapping

from .contracts import AssetProvenance, InstrumentalReview
from .decode import decode_to_pcm16_wav
from .library import BgmLibrary, BgmPlacement, file_sha256
from .processing import process_pcm16_wav


SCHEMA_VERSION = "1.0"
ISSUER = "BgmMason-TS"


@dataclass(frozen=True)
class BgmHandoffArtifact:
    path: Path
    cue_id: str
    scene_id: str
    start_ms: int
    duration_ms: int
    engine_id: str
    provenance: AssetProvenance
    review: InstrumentalReview
    source_asset_sha256: str
    source_codec_name: str | None
    source_container_format: str | None
    source_sample_rate_hz: int | None
    source_channels: int | None
    source_size_bytes: int | None
    trim_start_ms: int
    trim_end_ms: int | None
    fade_in_ms: int
    fade_out_ms: int
    gain_db: float
    looped: bool


def _pcm16_source(source: Path, output_dir: Path, stem: str) -> Path:
    try:
        with wave.open(str(source), "rb") as audio:
            if (audio.getcomptype() == "NONE" and audio.getsampwidth() == 2
                    and audio.getnchannels() in (1, 2) and audio.getframerate() == 24000
                    and audio.getnframes() > 0):
                return source
    except (wave.Error, EOFError):
        pass
    decoded = output_dir / f".{stem}.decoded.wav"
    decode_to_pcm16_wav(source, decoded, sample_rate_hz=24000)
    return decoded


def build_handoff_artifacts(
    library: BgmLibrary,
    placements: Iterable[BgmPlacement],
    reviews: Mapping[str, InstrumentalReview] | None,
    output_dir: Path,
    *,
    processing_by_cue: Mapping[str, Mapping[str, int | float]] | None = None,
) -> tuple[BgmHandoffArtifact, ...]:
    """Create cue-length PCM16 derivatives; loop only when Director approved it."""
    destination = Path(output_dir).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    by_id = {asset.asset_id: asset for asset in library.assets}
    artifacts = []
    for placement in placements:
        settings = dict((processing_by_cue or {}).get(placement.cue_id, {}))
        allowed = {"trim_start_ms", "fade_in_ms", "fade_out_ms", "gain_db"}
        if set(settings) - allowed:
            raise ValueError("unsupported per-placement processing setting")
        trim_start_ms = settings.get("trim_start_ms", 0)
        fade_in_ms = settings.get("fade_in_ms", 0)
        fade_out_ms = settings.get("fade_out_ms", 0)
        gain_db = settings.get("gain_db", 0.0)
        asset = by_id.get(placement.asset_id)
        if asset is None:
            raise ValueError(f"placement references unknown asset: {placement.asset_id}")
        review = (reviews or {}).get(asset.asset_id) or asset.instrumental_review
        if not asset.rights_verified or asset.instrumental_review.status != "approved":
            raise ValueError("BGM asset must have verified rights and approved instrumental review")
        if not isinstance(review, InstrumentalReview) or review.status != "approved":
            raise ValueError("BGM handoff requires a complete approved instrumental-content review")
        if (any(getattr(review, field) is not False for field in
                ("contains_vocals", "contains_lyrics", "contains_speech", "contains_sfx"))
                or not review.reviewer_note.strip()):
            raise ValueError("BGM instrumental review checks are incomplete or negative")
        source = Path(asset.path).resolve(strict=True)
        source_hash = file_sha256(source)
        if asset.sha256 is not None and source_hash != asset.sha256:
            raise ValueError("BGM source hash changed after catalogue registration")
        safe = re.sub(r"[^A-Za-z0-9._-]+", "_", placement.cue_id).strip("._-") or "cue"
        decoded = _pcm16_source(source, destination, f"{safe}-{source_hash[:10]}")
        try:
            with wave.open(str(decoded), "rb") as audio:
                source_duration = round(audio.getnframes() * 1000 / audio.getframerate())
            if trim_start_ms >= source_duration:
                raise ValueError("BGM trim start falls outside source duration")
            if trim_start_ms + placement.duration_ms > source_duration and not placement.loop_required:
                raise ValueError("BGM cue exceeds source duration without approved loop intent")
            derived_path = destination / f"{safe}-{source_hash[:10]}-handoff.wav"
            looped = placement.loop_required and trim_start_ms + placement.duration_ms > source_duration
            if looped:
                derived = process_pcm16_wav(
                    decoded, derived_path, trim_start_ms=trim_start_ms,
                    fade_in_ms=fade_in_ms, fade_out_ms=fade_out_ms,
                    gain_db=gain_db, loop_duration_ms=placement.duration_ms,
                )
            else:
                derived = process_pcm16_wav(
                    decoded, derived_path, trim_start_ms=trim_start_ms,
                    trim_end_ms=trim_start_ms + placement.duration_ms,
                    fade_in_ms=fade_in_ms, fade_out_ms=fade_out_ms, gain_db=gain_db,
                )
            from .wav_qc import inspect_wav
            qc = inspect_wav(derived_path)
            if not qc.passed:
                derived_path.unlink(missing_ok=True)
                raise ValueError("derived handoff audio failed technical WAV QC")
        finally:
            if decoded != source:
                decoded.unlink(missing_ok=True)
        provenance = replace(asset.provenance, content_sha256=derived.output_sha256)
        artifacts.append(BgmHandoffArtifact(
            derived_path, placement.cue_id, placement.scene_id, placement.start_ms,
            placement.duration_ms, "BgmMason-TS-library-v1", provenance, review, source_hash,
            asset.source_codec_name, asset.source_container_format,
            asset.source_sample_rate_hz, asset.source_channels, asset.source_size_bytes,
            trim_start_ms,
            None if looped else trim_start_ms + placement.duration_ms,
            fade_in_ms, fade_out_ms, float(gain_db), looped,
        ))
    return tuple(artifacts)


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
                "sha256": asset.sha256,
                "source_media": {
                    "codec_name": asset.source_codec_name,
                    "container_format": asset.source_container_format,
                    "sample_rate_hz": asset.source_sample_rate_hz,
                    "channels": asset.source_channels,
                    "size_bytes": asset.source_size_bytes,
                },
                "provenance": asdict(asset.provenance),
                "rights_verified": asset.rights_verified,
                "instrumental_review": asdict(asset.instrumental_review),
            },
        })
    return {"schema_version": SCHEMA_VERSION, "issued_by": ISSUER,
            "request_id": request_id, "timeline_duration_ms": timeline_duration_ms,
            "production_ready": all(
                row["placement"]["review_required"] is False
                and row["asset"]["instrumental_review"]["status"] == "approved"
                and row["asset"]["rights_verified"] is True
                for row in rows
            ),
            "review_required_asset_ids": sorted({
                row["asset"]["asset_id"] for row in rows
                if row["placement"]["review_required"]
                or row["asset"]["instrumental_review"]["status"] != "approved"
            }),
            "placements": rows}


def write_manifest(path: Path, manifest: dict) -> None:
    Path(path).write_text(json.dumps(manifest, ensure_ascii=False, indent=2,
                                     sort_keys=True) + "\n", encoding="utf-8")
