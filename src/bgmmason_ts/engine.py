"""Replaceable instrumental music generation boundary; no music model bundled."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from .contracts import InstrumentalReview, MusicBrief


@dataclass(frozen=True)
class BgmCapabilities:
    engine_id: str
    styles: frozenset[str]
    supports_duration_control: bool
    supports_looping: bool
    supports_instrumentation_control: bool
    instrumental_only_guarantee: bool = False

    def __post_init__(self) -> None:
        if not self.engine_id.strip() or not self.styles:
            raise ValueError("engine_id and at least one supported style are required")


@dataclass(frozen=True)
class BgmRequest:
    brief: MusicBrief
    output_format: str = "wav"
    sample_rate_hz: int = 48000

    def __post_init__(self) -> None:
        if not self.brief.approved:
            raise ValueError("unapproved music briefs cannot enter generation")
        if self.output_format not in {"wav", "flac"}:
            raise ValueError("BGM output must be wav or flac")
        if self.sample_rate_hz not in {22050, 24000, 44100, 48000}:
            raise ValueError("unsupported sample rate")


@dataclass(frozen=True)
class BgmArtifact:
    path: Path
    cue_id: str
    engine_id: str
    duration_ms: int
    sample_rate_hz: int
    review: InstrumentalReview

    def __post_init__(self) -> None:
        if not self.cue_id or not self.engine_id or not self.path.name:
            raise ValueError("cue_id, engine_id and artifact path are required")
        if self.duration_ms <= 0 or self.sample_rate_hz <= 0:
            raise ValueError("audio duration and sample rate must be positive")
        if self.review.status != "approved":
            raise ValueError("BGM artifact cannot be accepted before listening review approval")
        checks = (
            self.review.contains_vocals, self.review.contains_lyrics,
            self.review.contains_speech, self.review.contains_sfx,
        )
        if any(value is not False for value in checks):
            raise ValueError("approved instrumental artifact must pass all content checks")


@runtime_checkable
class BgmEngine(Protocol):
    @property
    def capabilities(self) -> BgmCapabilities: ...

    def generate(self, request: BgmRequest) -> BgmArtifact: ...
