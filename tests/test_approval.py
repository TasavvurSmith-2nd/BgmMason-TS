import tempfile
import unittest
from pathlib import Path

from src.bgmmason_ts.approval import approve_procedural_bgm_draft
from src.bgmmason_ts.contracts import InstrumentalReview, MusicBrief
from src.bgmmason_ts.procedural import ProceduralBgmRenderer


class BgmApprovalTests(unittest.TestCase):
    def test_clean_instrumental_review_converts_draft_to_provenanced_artifact(self):
        brief = MusicBrief("cue-1", "scene-1", 0, 2000, "suspense", "ambient", True)
        review = InstrumentalReview("approved", "Listened end-to-end; no vocals, lyrics, speech or SFX.",
                                    False, False, False, False)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralBgmRenderer().render_draft(brief, Path(directory) / "cue.wav")
            artifact = approve_procedural_bgm_draft(brief, draft, review)
            self.assertEqual(artifact.cue_id, brief.cue_id)
            self.assertEqual(artifact.provenance.content_sha256, draft.sha256)
            self.assertEqual(artifact.review.status, "approved")

    def test_approval_rejects_audio_changed_after_qc(self):
        brief = MusicBrief("cue-2", "scene-1", 0, 2000, "suspense", "ambient", True)
        review = InstrumentalReview("approved", "Approved fixture.", False, False, False, False)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "tampered.wav"
            draft = ProceduralBgmRenderer().render_draft(brief, path)
            path.write_bytes(path.read_bytes() + b"tamper")
            with self.assertRaisesRegex(ValueError, "bytes changed after technical QC"):
                approve_procedural_bgm_draft(brief, draft, review)

    def test_pending_review_cannot_approve_draft(self):
        brief = MusicBrief("cue-1", "scene-1", 0, 2000, "suspense", "ambient", True)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralBgmRenderer().render_draft(brief, Path(directory) / "cue.wav")
            with self.assertRaisesRegex(ValueError, "must be approved"):
                approve_procedural_bgm_draft(brief, draft, InstrumentalReview("pending"))


if __name__ == "__main__":
    unittest.main()
