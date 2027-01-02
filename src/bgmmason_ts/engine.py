"""Production BGM artifact contract; procedural sketches require instrumental review before handoff."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, runtime_checkable

from .contracts import AssetProvenance, InstrumentalReview, MusicBrief


@dataclass(frozen=True)
class BgmCapabilities:
    engine_id: str
    styles: frozenset[str]
    supports_duration_control: bool
    supports_looping: bool
    supports_instrumentation_control: bool
    instrumental_only_guarantee: bool = False
    supports_intensity_control: bool = False

    def __post_init__(self) -> None:
        if not self.engine_id.strip() or not self.styles:
            raise ValueError("engine_id and at least one supported style are required")


@dataclass(frozen=True)
class BgmRequest:
    brief: MusicBrief
    output_format: str = "wav"
    sample_rate_hz: int = 24000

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
    scene_id: str
    start_ms: int
    mood: str
    style: str
    theme_id: str | None
    engine_id: str
    duration_ms: int
    sample_rate_hz: int
    review: InstrumentalReview
    provenance: AssetProvenance

    def __post_init__(self) -> None:
        if not self.cue_id or not self.scene_id or not self.mood or not self.style or not self.engine_id or not self.path.name:
            raise ValueError("cue, scene, mood, style, engine and artifact path metadata are required")
        if isinstance(self.start_ms, bool) or not isinstance(self.start_ms, int) or self.start_ms < 0:
            raise ValueError("artifact start_ms must be a non-negative integer")
        if self.theme_id is not None and not self.theme_id.strip():
            raise ValueError("theme_id must be omitted or non-empty")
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
        if not self.provenance.source.strip() or not self.provenance.license_or_permission.strip():
            raise ValueError("BGM artifact provenance and rights evidence are required")
        if not self.provenance.content_sha256:
            raise ValueError("BGM artifact output SHA-256 is required in provenance")


@runtime_checkable
class BgmEngine(Protocol):
    @property
    def capabilities(self) -> BgmCapabilities: ...

    def generate(self, request: BgmRequest) -> BgmArtifact: ...


def validate_bgm_request(request: BgmRequest, capabilities: BgmCapabilities) -> None:
    """Reject cues the selected engine cannot deliver as instrumental music."""
    brief = request.brief
    if not capabilities.instrumental_only_guarantee:
        raise ValueError("engine must guarantee instrumental-only generation")
    if brief.style not in capabilities.styles:
        raise ValueError(f"engine does not support music style: {brief.style}")
    if not capabilities.supports_duration_control:
        raise ValueError("engine cannot honour requested cue duration")
    if brief.loop_intent and not capabilities.supports_looping:
        raise ValueError("engine cannot honour loop intent")
    if brief.instrumentation and not capabilities.supports_instrumentation_control:
        raise ValueError("engine cannot honour requested instrumentation")
    if brief.intensity != 0.5 and not capabilities.supports_intensity_control:
        raise ValueError("engine cannot honour requested music intensity")


def validate_bgm_artifact(request: BgmRequest, artifact: BgmArtifact,
                          capabilities: BgmCapabilities) -> None:
    """Bind reviewed instrumental audio to its approved cue, duration and provenance."""
    if artifact.engine_id != capabilities.engine_id:
        raise ValueError("artifact engine_id does not match selected engine")
    if artifact.cue_id != request.brief.cue_id:
        raise ValueError("artifact cue_id does not match approved brief")
    if (
        artifact.scene_id != request.brief.scene_id
        or artifact.start_ms != request.brief.start_ms
        or artifact.mood != request.brief.mood
        or artifact.style != request.brief.style
        or artifact.theme_id != request.brief.theme_id
    ):
        raise ValueError("artifact scene/timeline/theme metadata does not match approved brief")
    if artifact.duration_ms != request.brief.duration_ms:
        raise ValueError("artifact duration does not match approved cue duration")
    if artifact.sample_rate_hz != request.sample_rate_hz:
        raise ValueError("artifact sample rate does not match request")
    if not capabilities.instrumental_only_guarantee:
        raise ValueError("selected engine lacks instrumental-only guarantee")
    if not artifact.provenance.content_sha256:
        raise ValueError("BGM artifact output hash is required in provenance")
