import unittest

from src.bgmmason_ts.contracts import AssetProvenance, MusicBrief, InstrumentalReview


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

    def test_external_asset_requires_complete_licence_provenance(self):
        with self.assertRaisesRegex(ValueError, "complete source"):
            AssetProvenance("a1", "approved_external", "external source", "CC-BY")

    def test_complete_external_asset_provenance_is_accepted(self):
        item = AssetProvenance(
            "a1", "approved_external", "Free Music Archive track",
            "CC0 1.0 Universal",
            attribution="No attribution required under CC0",
            source_url="https://freemusicarchive.org/example-track",
            creator="Example Artist",
            license_url="https://creativecommons.org/publicdomain/zero/1.0/",
            downloaded_on="2027-01-02",
            content_sha256="b" * 64,
            license_name="CC0 1.0 Universal",
            license_version="1.0",
            restrictions="No additional restrictions",
        )
        self.assertEqual(item.license_version, "1.0")

    def test_external_asset_rejects_invalid_download_date(self):
        with self.assertRaisesRegex(ValueError, "ISO date"):
            AssetProvenance(
                "a2", "approved_external", "Approved external audio",
                "CC0 1.0 Universal", attribution="No attribution required",
                source_url="https://example.org/track", creator="Example Artist",
                license_url="https://creativecommons.org/publicdomain/zero/1.0/",
                downloaded_on="yesterday", license_name="CC0 1.0 Universal",
                license_version="1.0", restrictions="No additional restrictions",
            )


if __name__ == "__main__":
    unittest.main()
