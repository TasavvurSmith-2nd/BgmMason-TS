"""Provider-neutral contracts for instrumental background music."""

from dataclasses import dataclass, field
from enum import StrEnum


class MusicMood(StrEnum):
    PEACEFUL = "peaceful"
    CURIOUS = "curious"
    TENSE = "tense"
    HORROR = "horror"
    URGENT = "urgent"
    MAGICAL = "magical"
    TRIUMPHANT = "triumphant"
    SAD = "sad"


@dataclass(frozen=True, slots=True)
class MusicCueRequest:
    cue_id: str
    scene_id: str
    mood: MusicMood
    start_ms: int
    duration_ms: int
    intensity: float = 0.5
    instrumental_only: bool = True
    allow_vocals: bool = False
    allow_lyrics: bool = False
    loop: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        if not self.cue_id.strip() or not self.scene_id.strip():
            raise ValueError("cue_id and scene_id are required")
        if self.start_ms < 0 or self.duration_ms <= 0:
            raise ValueError("cue timing must be non-negative with positive duration")
        if not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be between 0 and 1")
        if not self.instrumental_only or self.allow_vocals or self.allow_lyrics:
            raise ValueError("Phase 1 BGM must be instrumental with no vocals or lyrics")


@dataclass(frozen=True, slots=True)
class MusicPackage:
    scene_id: str
    cues: tuple[MusicCueRequest, ...] = field(default_factory=tuple)
    timeline_id: str = "scene-ms-v1"

    def __post_init__(self) -> None:
        if not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if any(cue.scene_id != self.scene_id for cue in self.cues):
            raise ValueError("all cues must belong to the package scene")
        ids = [cue.cue_id for cue in self.cues]
        if len(ids) != len(set(ids)):
            raise ValueError("cue_id values must be unique within a package")
