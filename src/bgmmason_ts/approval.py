"""Human-review approval gate for procedural instrumental BGM drafts."""
from __future__ import annotations

import hashlib

from .contracts import AssetProvenance, InstrumentalReview, MusicBrief
from .engine import BgmArtifact
from .procedural import BgmDraft


def approve_procedural_bgm_draft(
    brief: MusicBrief, draft: BgmDraft, review: InstrumentalReview
) -> BgmArtifact:
    """Convert a technical draft to a handoff artifact only after instrumental review."""
    if draft.cue_id != brief.cue_id:
        raise ValueError("draft cue_id does not match approved MusicBrief")
    if not draft.qc.passed or draft.sha256 != draft.qc.sha256:
        raise ValueError("BGM draft failed technical QC or hash verification")
    if not draft.path.is_file():
        raise FileNotFoundError(f"generated BGM draft is missing: {draft.path}")
    digest = hashlib.sha256()
    with draft.path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != draft.sha256.lower():
        raise ValueError("BGM draft bytes changed after technical QC")
    if review.status != "approved":
        raise ValueError("instrumental listening review must be approved before BGM handoff")
    provenance = AssetProvenance(
        asset_id=f"bgm-{brief.cue_id}-{draft.sha256[:12]}",
        acquisition_route="procedural",
        source=draft.engine_id,
        license_or_permission="original procedural instrumental synthesis; no third-party sample or model assets used",
        content_sha256=draft.sha256,
    )
    return BgmArtifact(
        draft.path, brief.cue_id, brief.scene_id, brief.start_ms, brief.mood,
        brief.style, brief.theme_id, draft.engine_id, draft.duration_ms,
        draft.sample_rate_hz, review, provenance,
    )
