"""Director-approved instrumental music brief and QC contracts."""

from __future__ import annotations

from dataclasses import dataclass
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
        if not self.cue_id.strip() or not self.scene_id.strip():
            raise ValueError("cue_id and scene_id are required")
        if not self.approved:
            raise ValueError("only Director-approved music briefs may enter generation")
        if self.start_ms < 0 or self.duration_ms <= 0:
            raise ValueError("music timing must be non-negative with positive duration")
        if not self.mood.strip() or not self.style.strip():
            raise ValueError("mood and style are required")
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0.0 and 1.0")
        if any(not item.strip() for item in self.instrumentation):
            raise ValueError("instrumentation entries cannot be empty")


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
        if self.status == "approved":
            checks = (self.contains_vocals, self.contains_lyrics,
                      self.contains_speech, self.contains_sfx)
            if any(value is not False for value in checks):
                raise ValueError("approval requires explicit negative vocal, lyric, speech and SFX checks")
