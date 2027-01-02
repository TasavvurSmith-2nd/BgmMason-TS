"""Curated instrumental catalogue and deterministic Director-brief matching."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import re
from typing import Iterable

from .contracts import AssetProvenance, InstrumentalReview, MusicBrief


@dataclass(frozen=True)
class BgmAsset:
    asset_id: str
    path: str
    title: str
    mood: str
    style: str
    tags: tuple[str, ...]
    duration_ms: int
    provenance: AssetProvenance
    rights_verified: bool
    instrumental_review: InstrumentalReview
    instrumentation: tuple[str, ...] = ()
    theme_id: str | None = None
    sha256: str | None = None
    source_codec_name: str | None = None
    source_container_format: str | None = None
    source_sample_rate_hz: int | None = None
    source_channels: int | None = None
    source_size_bytes: int | None = None

    def __post_init__(self) -> None:
        for field in ("asset_id", "path", "title", "mood", "style"):
            if not isinstance(getattr(self, field), str) or not getattr(self, field).strip():
                raise ValueError(f"{field} is required")
        if self.duration_ms <= 0:
            raise ValueError("duration_ms must be positive")
        if self.provenance.asset_id != self.asset_id:
            raise ValueError("asset and provenance IDs must match")
        if self.rights_verified is not True:
            raise ValueError("unverified rights cannot enter the selectable catalogue")
        if not isinstance(self.tags, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.tags):
            raise ValueError("tags must be a tuple of non-empty strings")
        if not isinstance(self.instrumentation, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.instrumentation):
            raise ValueError("instrumentation must be a tuple of non-empty strings")
        if self.sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("sha256 must be a lowercase hexadecimal digest")
        for name in ("source_codec_name", "source_container_format"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be omitted or contain non-empty text")
        for name in ("source_sample_rate_hz", "source_channels", "source_size_bytes"):
            value = getattr(self, name)
            if value is not None and (isinstance(value, bool) or not isinstance(value, int) or value <= 0):
                raise ValueError(f"{name} must be a positive integer")
        if self.source_channels is not None and self.source_channels not in (1, 2):
            raise ValueError("source_channels must be mono or stereo")


@dataclass(frozen=True)
class BgmPlacement:
    cue_id: str
    scene_id: str
    asset_id: str
    start_ms: int
    duration_ms: int
    loop_required: bool
    source_sha256: str | None
    review_required: bool


class BgmLibrary:
    """In-memory catalogue; only human-approved instrumental tracks are selectable."""

    def __init__(self, assets: Iterable[BgmAsset] = ()) -> None:
        self._assets: dict[str, BgmAsset] = {}
        for asset in assets:
            self.add(asset)

    @property
    def assets(self) -> tuple[BgmAsset, ...]:
        return tuple(self._assets[key] for key in sorted(self._assets))

    def add(self, asset: BgmAsset) -> None:
        if asset.asset_id in self._assets:
            raise ValueError(f"duplicate asset_id: {asset.asset_id}")
        self._assets[asset.asset_id] = asset

    def record_review(self, asset_id: str, review: InstrumentalReview) -> BgmAsset:
        """Persist human instrumental-content review evidence for one library track."""
        if asset_id not in self._assets:
            raise KeyError(f"unknown BGM asset: {asset_id}")
        if not isinstance(review, InstrumentalReview):
            raise TypeError("review must be an InstrumentalReview")
        updated = replace(self._assets[asset_id], instrumental_review=review)
        self._assets[asset_id] = updated
        return updated

    def find_matches(self, brief: MusicBrief) -> tuple[BgmAsset, ...]:
        terms = _terms(brief.mood, brief.style, *brief.instrumentation, brief.theme_id)
        ranked: list[tuple[int, str, BgmAsset]] = []
        for asset in self._assets.values():
            if not asset.rights_verified or asset.instrumental_review.status != "approved":
                continue
            score = _bgm_match_score(brief, asset)
            if score:
                ranked.append((-score, asset.asset_id, asset))
        return tuple(item[2] for item in sorted(ranked))

    def place(self, brief: MusicBrief, timeline_duration_ms: int, *, asset_id: str | None = None,
              previous_asset_ids: Sequence[str] = ()) -> BgmPlacement:
        if timeline_duration_ms <= 0 or brief.start_ms + brief.duration_ms > timeline_duration_ms:
            raise ValueError("music brief falls outside a positive authoritative timeline")
        matches = self.find_matches(brief)
        if asset_id is not None:
            matches = tuple(item for item in matches if item.asset_id == asset_id)
        if not matches:
            raise LookupError(f"no approved instrumental track matches cue {brief.cue_id}")
        if asset_id is not None:
            asset = matches[0]
        else:
            previous = set(previous_asset_ids)
            fresh = tuple(item for item in matches if item.asset_id not in previous)
            if fresh:
                matches = fresh
            best_score = _bgm_match_score(brief, matches[0])
            top = tuple(item for item in matches if _bgm_match_score(brief, item) == best_score)
            seed = f"{brief.scene_id}:{brief.cue_id}:{brief.start_ms}".encode("utf-8")
            index = int.from_bytes(hashlib.sha256(seed).digest()[:8], "big") % len(top)
            asset = top[index]
        if asset.duration_ms < brief.duration_ms and not brief.loop_intent:
            raise ValueError("selected track is shorter than the cue and looping was not approved")
        return BgmPlacement(brief.cue_id, brief.scene_id, asset.asset_id, brief.start_ms,
                            brief.duration_ms, brief.loop_intent, asset.sha256, False)


def _bgm_match_score(brief: MusicBrief, asset: BgmAsset) -> int:
    terms = _terms(brief.mood, brief.style, *brief.instrumentation, brief.theme_id)
    asset_terms = _terms(asset.title, asset.mood, asset.style, *asset.tags,
                         *asset.instrumentation, asset.theme_id)
    overlap = len(terms & asset_terms)
    mood_match = int(_norm(brief.mood) == _norm(asset.mood))
    style_match = int(_norm(brief.style) == _norm(asset.style))
    theme_match = int(bool(brief.theme_id and asset.theme_id and brief.theme_id == asset.theme_id))
    return mood_match * 5 + style_match * 3 + theme_match * 4 + overlap


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()



def duplicate_asset_hashes(library) -> dict[str, tuple[str, ...]]:
    """Report byte-identical registered assets without deleting or merging them."""
    grouped: dict[str, list[str]] = {}
    for asset in library.assets:
        if asset.sha256:
            grouped.setdefault(asset.sha256, []).append(asset.asset_id)
    return {
        digest: tuple(sorted(asset_ids))
        for digest, asset_ids in sorted(grouped.items())
        if len(asset_ids) > 1
    }

def write_catalogue(path: Path, library: BgmLibrary) -> None:
    rows = [asdict(asset) for asset in library.assets]
    Path(path).write_text(json.dumps({"schema_version": "1.0", "assets": rows},
                                     ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")


def _norm(value: str) -> str:
    return " ".join(value.casefold().replace("_", " ").replace("-", " ").split())


def _terms(*values: str | None) -> set[str]:
    result: set[str] = set()
    for value in values:
        if value:
            result.update(re.findall(r"[a-z0-9]+", value.casefold()))
    return result


def verify_asset_file(asset, library_root: Path) -> str:
    """Verify a catalogue path stays in the library root and matches its recorded hash."""
    root = Path(library_root).resolve()
    target = (root / asset.path).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise ValueError("asset path escapes the configured library root") from exc
    if not target.is_file():
        raise FileNotFoundError(target)
    digest = file_sha256(target)
    if asset.sha256 is not None and digest != asset.sha256:
        raise ValueError("source asset hash changed after catalogue registration")
    return digest


def load_catalogue(path: Path) -> BgmLibrary:
    """Load a validated version-1 JSON catalogue without touching source audio."""
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or payload.get("schema_version") != "1.0":
        raise ValueError("unsupported or malformed BGM catalogue schema")
    rows = payload.get("assets")
    if not isinstance(rows, list):
        raise ValueError("catalogue assets must be a list")
    library = BgmLibrary()
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("provenance"), dict):
            raise ValueError("malformed BGM catalogue asset")
        if not isinstance(row.get("instrumental_review"), dict):
            raise ValueError("malformed instrumental review record")
        data = dict(row)
        data["tags"] = tuple(data.get("tags", ()))
        data["instrumentation"] = tuple(data.get("instrumentation", ()))
        data["provenance"] = AssetProvenance(**data["provenance"])
        data["instrumental_review"] = InstrumentalReview(**data["instrumental_review"])
        library.add(BgmAsset(**data))
    return library
