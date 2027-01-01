"""Provider-neutral contracts for instrumental background music."""
from __future__ import annotations

import math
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
        if not isinstance(self.cue_id, str) or not self.cue_id.strip():
            raise ValueError("cue_id is required")
        if not isinstance(self.scene_id, str) or not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if not isinstance(self.mood, MusicMood):
            raise ValueError("mood must be a MusicMood")
        if type(self.start_ms) is not int or self.start_ms < 0 or type(self.duration_ms) is not int or self.duration_ms <= 0:
            raise ValueError("cue timing must use integer milliseconds with non-negative start and positive duration")
        if isinstance(self.intensity, bool) or not isinstance(self.intensity, (int, float)) or not math.isfinite(self.intensity) or not 0.0 <= self.intensity <= 1.0:
            raise ValueError("intensity must be a finite number between 0 and 1")
        if type(self.instrumental_only) is not bool or type(self.allow_vocals) is not bool or type(self.allow_lyrics) is not bool or type(self.loop) is not bool:
            raise ValueError("instrumental_only, allow_vocals, allow_lyrics and loop must be boolean")
        if not isinstance(self.notes, str):
            raise ValueError("notes must be a string")
        if not self.instrumental_only or self.allow_vocals or self.allow_lyrics:
            raise ValueError("Phase 1 BGM must be instrumental with no vocals or lyrics")


@dataclass(frozen=True, slots=True)
class MusicPackage:
    scene_id: str
    cues: tuple[MusicCueRequest, ...] = field(default_factory=tuple)
    timeline_id: str = "scene-ms-v1"

    def __post_init__(self) -> None:
        if not isinstance(self.scene_id, str) or not self.scene_id.strip():
            raise ValueError("scene_id is required")
        if not isinstance(self.timeline_id, str) or not self.timeline_id.strip():
            raise ValueError("timeline_id is required")
        if not isinstance(self.cues, tuple) or any(not isinstance(cue, MusicCueRequest) for cue in self.cues):
            raise ValueError("cues must be a tuple of MusicCueRequest values")
        if any(cue.scene_id != self.scene_id for cue in self.cues):
            raise ValueError("all cues must belong to the package scene")
        ids = [cue.cue_id for cue in self.cues]
        if len(ids) != len(set(ids)):
            raise ValueError("cue_id values must be unique within a package")
