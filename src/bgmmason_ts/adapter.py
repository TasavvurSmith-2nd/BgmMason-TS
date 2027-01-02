"""Request-to-draft adapter for the original CPU instrumental renderer.

A draft is deliberately not a final BgmArtifact: human instrumental review
remains mandatory before any downstream handoff.
"""
from __future__ import annotations

from pathlib import Path

from .engine import BgmCapabilities, BgmRequest, validate_bgm_request
from .procedural import BgmDraft, ProceduralBgmRenderer


class ProceduralBgmEngineAdapter:
    engine_id = ProceduralBgmRenderer.engine_id
    sample_rate_hz = ProceduralBgmRenderer.sample_rate_hz

    def __init__(self, renderer: ProceduralBgmRenderer | None = None) -> None:
        self.renderer = renderer or ProceduralBgmRenderer()
        self._capabilities = BgmCapabilities(
            engine_id=self.engine_id,
            styles=self.renderer.supported_styles,
            supports_duration_control=True,
            supports_looping=False,
            supports_instrumentation_control=True,
            instrumental_only_guarantee=True,
            supports_intensity_control=True,
        )

    @property
    def capabilities(self) -> BgmCapabilities:
        return self._capabilities

    def generate_draft(self, request: BgmRequest, output_path: Path) -> BgmDraft:
        validate_bgm_request(request, self.capabilities)
        if request.output_format != "wav":
            raise ValueError("procedural BGM adapter currently exports WAV only")
        if request.sample_rate_hz != self.sample_rate_hz:
            raise ValueError(
                f"procedural BGM output is fixed at {self.sample_rate_hz} Hz; resampling is not implicit"
            )
        draft = self.renderer.render_draft(request.brief, output_path)
        if draft.sample_rate_hz != request.sample_rate_hz:
            raise RuntimeError("BGM renderer output sample rate does not match request")
        if draft.duration_ms != request.brief.duration_ms:
            raise RuntimeError("BGM renderer output duration does not match approved cue")
        return draft
