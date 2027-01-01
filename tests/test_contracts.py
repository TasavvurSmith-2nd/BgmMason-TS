import unittest

from src.bgmmason_ts.contracts import MusicBrief, InstrumentalReview


class BgmContractTests(unittest.TestCase):
    def test_approved_instrumental_brief_is_accepted(self):
        brief = MusicBrief("cue1", "scene1", 0, 30000, "suspense", "ambient",
                           True, instrumentation=("strings", "low percussion"))
        self.assertEqual(brief.duration_ms, 30000)

    def test_unapproved_brief_is_rejected(self):
        with self.assertRaises(ValueError):
            MusicBrief("cue1", "scene1", 0, 10000, "mood", "style", False)

    def test_invalid_intensity_is_rejected(self):
        with self.assertRaises(ValueError):
            MusicBrief("cue1", "scene1", 0, 10000, "mood", "style", True, intensity=2)

    def test_instrumental_approval_requires_explicit_clean_checks(self):
        with self.assertRaises(ValueError):
            InstrumentalReview("approved", contains_vocals=False)

    def test_approved_review_requires_listening_note(self):
        with self.assertRaises(ValueError):
            InstrumentalReview("approved", "", False, False, False, False)

    def test_clean_instrumental_review_is_accepted(self):
        review = InstrumentalReview("approved", "listening reviewed",
                                    False, False, False, False)
        self.assertEqual(review.status, "approved")

    def test_invalid_instrumentation_entry_is_rejected(self):
        with self.assertRaises(ValueError):
            MusicBrief("cue1", "scene1", 0, 10000, "mood", "style", True,
                       instrumentation=("strings", ""))


if __name__ == "__main__":
    unittest.main()
