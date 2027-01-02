"""Versioned HATS Director intake for approved instrumental music jobs.

This is an instruction/validation boundary only; it does not compose music.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .contracts import MusicBrief
from .engine import BgmRequest


ISSUER = "HyperAutomation-TS/Director"
SCHEMA_VERSION = "1.0"


def _required_text(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} is required")
    return value


def _positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


@dataclass(frozen=True)
class DirectorBgmJob:
    request_id: str
    instruction_id: str
    timeline_duration_ms: int
    requests: tuple[BgmRequest, ...]


def parse_director_instruction(payload: dict[str, Any]) -> DirectorBgmJob:
    """Convert one HATS music instruction packet into validated cue requests."""
    if not isinstance(payload, dict):
        raise ValueError("Director instruction must be a JSON object")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("unsupported Director instruction schema_version")
    if payload.get("issued_by") != ISSUER:
        raise ValueError("instruction must be issued by HyperAutomation-TS/Director")
    if payload.get("approved") is not True:
        raise ValueError("unapproved Director BGM jobs cannot be accepted")

    request_id = _required_text(payload, "request_id")
    instruction_id = _required_text(payload, "instruction_id")
    timeline_ms = _positive_int(payload.get("timeline_duration_ms"), "timeline_duration_ms")
    output = payload.get("output", {})
    if not isinstance(output, dict):
        raise ValueError("output must be an object")
    output_format = output.get("format", "wav")
    sample_rate = output.get("sample_rate_hz", 48000)
    cues = payload.get("cues")
    if not isinstance(cues, list) or not cues:
        raise ValueError("cues must be a non-empty array")

    requests: list[BgmRequest] = []
    seen: set[str] = set()
    allowed = {"cue_id", "scene_id", "start_ms", "duration_ms", "mood",
               "style", "approved", "intensity", "instrumentation",
               "transition_in", "transition_out", "loop_intent", "theme_id"}
    for item in cues:
        if not isinstance(item, dict):
            raise ValueError("each cue must be an object")
        unknown = set(item) - allowed
        if unknown:
            raise ValueError("unsupported cue fields: " + ", ".join(sorted(unknown)))
        cue_id = _required_text(item, "cue_id")
        if cue_id in seen:
            raise ValueError(f"duplicate cue_id: {cue_id}")
        seen.add(cue_id)
        values = dict(item)
        if isinstance(values.get("instrumentation", ()), list):
            values["instrumentation"] = tuple(values["instrumentation"])
        brief = MusicBrief(**values)
        if brief.start_ms >= timeline_ms or brief.start_ms + brief.duration_ms > timeline_ms:
            raise ValueError(f"cue {cue_id} falls outside the authoritative timeline")
        requests.append(BgmRequest(brief, output_format, sample_rate))

    return DirectorBgmJob(request_id, instruction_id, timeline_ms, tuple(requests))
