"""Director-approved instrumental briefs, listening reviews and library provenance."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import date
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
            raise ValueError("only Director-approved music briefs may enter library selection")
        if isinstance(self.start_ms, bool) or not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("start_ms must be a non-negative integer")
        if isinstance(self.duration_ms, bool) or not isinstance(self.duration_ms, int) or self.duration_ms <= 0:
            raise ValueError("duration_ms must be a positive integer")
        if not isinstance(self.intensity, (int, float)) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if not isinstance(self.instrumentation, tuple) or any(not isinstance(x, str) or not x.strip() for x in self.instrumentation):
            raise ValueError("instrumentation must be a tuple of non-empty strings")
        if not isinstance(self.loop_intent, bool):
            raise ValueError("loop_intent must be a boolean")
        for name in ("transition_in", "transition_out", "theme_id"):
            value = getattr(self, name)
            if getattr(self, name) is not None and not getattr(self, name).strip():
                raise ValueError(f"{name} must be omitted or contain non-empty text")

@dataclass(frozen=True)
class InstrumentalReview:
    status: str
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
        checks = (self.contains_vocals, self.contains_lyrics, self.contains_speech, self.contains_sfx)
        if any(x is not None and not isinstance(x, bool) for x in checks):
            raise ValueError("instrumental content checks must be booleans or None")
        if self.status == "approved":
            if any(x is not False for x in checks):
                raise ValueError("approval requires explicit negative vocal, lyric, speech and SFX checks")
            if not self.reviewer_note.strip():
                raise ValueError("approval requires a listening-review note")

@dataclass(frozen=True)
class AssetProvenance:
    asset_id: str
    acquisition_route: str
    source: str
    license_or_permission: str
    attribution: Optional[str] = None
    source_url: Optional[str] = None
    creator: Optional[str] = None
    license_url: Optional[str] = None
    downloaded_on: Optional[str] = None
    content_sha256: Optional[str] = None
    license_name: Optional[str] = None
    license_version: Optional[str] = None
    restrictions: Optional[str] = None
    non_commercial_exception_approved: bool = False

    def __post_init__(self) -> None:
        if self.acquisition_route not in ("user_provided", "approved_external"):
            raise ValueError("library assets must be user_provided or approved_external")
        for name in ("asset_id", "source", "license_or_permission"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} and rights/permission evidence are required")
        if self.content_sha256 is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", self.content_sha256):
            raise ValueError("content_sha256 must be a 64-character hexadecimal SHA-256 digest")
        for name in ("attribution", "source_url", "creator", "license_url", "downloaded_on",
                     "license_name", "license_version", "restrictions"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be omitted or contain non-empty text")
        if not isinstance(self.non_commercial_exception_approved, bool):
            raise ValueError("non_commercial_exception_approved must be a boolean")
        license_terms = (self.license_name or "").casefold()
        restriction_terms = (self.restrictions or "").casefold()
        permission_terms = self.license_or_permission.casefold()
        no_non_commercial_restriction = any(
            phrase in restriction_terms for phrase in (
                "no non-commercial restrictions", "no non commercial restrictions",
                "no noncommercial restrictions",
            )
        )
        non_commercial = (
            "non-commercial" in license_terms or "non commercial" in license_terms
            or "noncommercial" in license_terms
            or bool(self.license_name and re.search(r"\bnc\b", self.license_name, flags=re.IGNORECASE))
            or (not no_non_commercial_restriction and (
                "non-commercial" in restriction_terms or "non commercial" in restriction_terms
                or "noncommercial" in restriction_terms
            ))
            or "non-commercial use only" in permission_terms
            or "non commercial use only" in permission_terms
            or "noncommercial use only" in permission_terms
            or bool(re.search(r"\bcc\s*by-nc\b", self.license_or_permission, flags=re.IGNORECASE))
        )
        if non_commercial and not self.non_commercial_exception_approved:
            raise ValueError("non-commercial-only licences require explicit exception approval")
        if self.acquisition_route == "approved_external":
            required = (
                self.source_url, self.creator, self.license_name, self.license_version,
                self.license_url, self.downloaded_on, self.attribution, self.restrictions,
            )
            if any(value is None for value in required):
                raise ValueError("approved external assets require complete source, creator, licence, date, attribution and restrictions provenance")
            if not re.match(r"^https?://", self.source_url, flags=re.IGNORECASE):
                raise ValueError("approved external source_url must be HTTP(S)")
            if not re.match(r"^https?://", self.license_url, flags=re.IGNORECASE):
                raise ValueError("approved external license_url must be HTTP(S)")
            try:
                date.fromisoformat(self.downloaded_on)
            except ValueError as exc:
                raise ValueError("downloaded_on must be an ISO date (YYYY-MM-DD)") from exc
