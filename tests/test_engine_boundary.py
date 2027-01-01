import unittest
from pathlib import Path

from src.bgmmason_ts.contracts import InstrumentalReview, MusicBrief
from src.bgmmason_ts.engine import BgmRequest, BgmCapabilities, BgmArtifact


class BgmBoundaryTests(unittest.TestCase):
    def test_unapproved_brief_is_rejected_before_request_creation(self):
        with self.assertRaises(ValueError):
            MusicBrief("c1", "s1", 0, 10000, "suspense", "ambient", False)

    def test_request_accepts_approved_brief(self):
        brief = MusicBrief("c1", "s1", 0, 10000, "suspense", "ambient", True)
        self.assertEqual(BgmRequest(brief).output_format, "wav")

    def test_capabilities_require_style(self):
        with self.assertRaises(ValueError):
            BgmCapabilities("demo", frozenset(), True, True, True)

    def test_approved_artifact_requires_clean_review(self):
        review = InstrumentalReview("approved", "listening checked",
                                    False, False, False, False)
        artifact = BgmArtifact(Path("cue.wav"), "c1", "demo", 10000, 48000, review)
        self.assertEqual(artifact.review.status, "approved")

    def test_artifact_rejects_pending_review(self):
        with self.assertRaises(ValueError):
            BgmArtifact(Path("cue.wav"), "c1", "demo", 10000, 48000,
                        InstrumentalReview("pending"))


if __name__ == "__main__":
    unittest.main()
