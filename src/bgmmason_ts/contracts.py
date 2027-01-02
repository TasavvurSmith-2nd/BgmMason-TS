"""Director-approved instrumental music brief and QC contracts."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Optional, Tuple


@dataclass(frozen=True)
class MusicBrief:
    cue_id: str
    scene_id: str
    start_ms: int
    duration_ms: int
    mood: str
    style: str
    approved: bool
    intensity: float = 0.5
    instrumentation: Tuple[str, ...] = ()
    transition_in: Optional[str] = None
    transition_out: Optional[str] = None
    loop_intent: bool = False
    theme_id: Optional[str] = None

    def __post_init__(self) -> None:
        for name in ("cue_id", "scene_id", "mood", "style"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} is required")
        if self.approved is not True:
            raise ValueError("only Director-approved music briefs may enter generation")
        if not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("start_ms must be a non-negative integer")
        if not isinstance(self.duration_ms, int) or self.duration_ms <= 0:
            raise ValueError("duration_ms must be a positive integer")
        if not isinstance(self.intensity, (int, float)) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if not isinstance(self.instrumentation, tuple) or any(
            not isinstance(item, str) or not item.strip() for item in self.instrumentation
        ):
            raise ValueError("instrumentation must be a tuple of non-empty strings")
        if not isinstance(self.loop_intent, bool):
            raise ValueError("loop_intent must be a boolean")
        for name in ("transition_in", "transition_out", "theme_id"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be omitted or contain non-empty text")


@dataclass(frozen=True)
class InstrumentalReview:
    status: str  # pending, approved, rejected
    reviewer_note: str = ""
    contains_vocals: Optional[bool] = None
    contains_lyrics: Optional[bool] = None
    contains_speech: Optional[bool] = None
    contains_sfx: Optional[bool] = None

    def __post_init__(self) -> None:
        if self.status not in ("pending", "approved", "rejected"):
            raise ValueError("status must be pending, approved, or rejected")
        if not isinstance(self.reviewer_note, str):
            raise ValueError("reviewer_note must be text")
        if self.status == "approved":
            checks = (self.contains_vocals, self.contains_lyrics,
                      self.contains_speech, self.contains_sfx)
            if any(value is not False for value in checks):
                raise ValueError("approval requires explicit negative vocal, lyric, speech and SFX checks")
            if not self.reviewer_note.strip():
                raise ValueError("approval requires a listening-review note")
        for value in (self.contains_vocals, self.contains_lyrics,
                      self.contains_speech, self.contains_sfx):
            if value is not None and not isinstance(value, bool):
                raise ValueError("instrumental content checks must be booleans or None")


@dataclass(frozen=True)
class AssetProvenance:
    """Rights and origin record for BGM assets acquired by this repository."""
    asset_id: str
    acquisition_route: str  # original_generation, procedural, approved_external
    source: str
    license_or_permission: str
    attribution: Optional[str] = None
    content_sha256: Optional[str] = None

    def __post_init__(self) -> None:
        if self.acquisition_route not in (
            "original_generation", "procedural", "approved_external"
        ):
            raise ValueError("unsupported acquisition_route")
        for name in ("asset_id", "source", "license_or_permission"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} and rights/permission evidence are required")
        if self.content_sha256 is not None and not re.fullmatch(
            r"[0-9a-fA-F]{64}", self.content_sha256
        ):
            raise ValueError("content_sha256 must be a 64-character hexadecimal SHA-256 digest")
        if self.attribution is not None and not self.attribution.strip():
            raise ValueError("attribution must be omitted or contain non-empty text")
