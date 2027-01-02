"""Request adapter for the local CPU procedural instrumental BGM renderer.

The adapter returns an unapproved draft. Instrumental listening review and
the approval helper remain mandatory before producing a BgmArtifact.
"""
from __future__ import annotations

from pathlib import Path

from .engine import BgmCapabilities, BgmRequest, validate_bgm_request
from .procedural import BgmDraft, ProceduralBgmRenderer


class ProceduralBgmAdapter:
    """Adapt Director BgmRequest contracts to the local procedural renderer."""

    engine_id = ProceduralBgmRenderer.engine_id
    execution_device = "cpu"
    execution_location = "local"

    def __init__(self, renderer: ProceduralBgmRenderer | None = None) -> None:
        self._renderer = renderer or ProceduralBgmRenderer()
        self._capabilities = BgmCapabilities(
            engine_id=self.engine_id,
            styles=ProceduralBgmRenderer.supported_styles,
            supports_duration_control=True,
            supports_looping=False,
            supports_instrumentation_control=True,
            # The renderer is built only from pitched instrumental DSP primitives;
            # it has no speech, vocal, lyric or embedded-SFX synthesis path.
            instrumental_only_guarantee=True,
            supports_intensity_control=True,
        )

    @property
    def capabilities(self) -> BgmCapabilities:
        return self._capabilities

    def generate_draft(self, request: BgmRequest, output_path: Path) -> BgmDraft:
        """Validate a Director cue and generate an unapproved local WAV draft."""
        if not isinstance(request, BgmRequest):
            raise TypeError("request must be a BgmRequest")
        validate_bgm_request(request, self.capabilities)
        if request.output_format != "wav":
            raise ValueError("local procedural BGM adapter supports WAV only")
        if request.sample_rate_hz != self._renderer.sample_rate_hz:
            raise ValueError("local procedural BGM adapter is fixed at 24000 Hz")
        draft = self._renderer.render_draft(request.brief, output_path)
        if draft.cue_id != request.brief.cue_id:
            raise RuntimeError("BGM renderer returned a draft for a different cue")
        if draft.sample_rate_hz != request.sample_rate_hz:
            raise RuntimeError("BGM renderer sample rate does not match the request")
        if draft.duration_ms != request.brief.duration_ms:
            raise RuntimeError("BGM renderer duration does not match the approved cue")
        return draft


# Explicit architecture-facing adapter name.
ProceduralBgmEngineAdapter = ProceduralBgmAdapter
