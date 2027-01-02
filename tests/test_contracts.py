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

    def test_non_commercial_external_licence_requires_explicit_exception(self):
        fields = dict(
            attribution="Attribution required",
            source_url="https://example.org/track",
            creator="Example Artist",
            license_url="https://creativecommons.org/licenses/by-nc/4.0/",
            downloaded_on="2027-01-02",
            license_name="CC BY-NC 4.0",
            license_version="4.0",
            restrictions="Non-commercial use only",
        )
        with self.assertRaisesRegex(ValueError, "explicit exception"):
            AssetProvenance("nc-track", "approved_external", "Example source",
                            "CC BY-NC 4.0", **fields)

    def test_explicit_non_commercial_exception_is_preserved(self):
        fields = dict(
            attribution="Attribution required",
            source_url="https://example.org/track",
            creator="Example Artist",
            license_url="https://creativecommons.org/licenses/by-nc/4.0/",
            downloaded_on="2027-01-02",
            license_name="CC BY-NC 4.0",
            license_version="4.0",
            restrictions="Non-commercial use only",
            non_commercial_exception_approved=True,
        )
        item = AssetProvenance("nc-track", "approved_external", "Example source",
                               "CC BY-NC 4.0", **fields)
        self.assertTrue(item.non_commercial_exception_approved)

    def test_non_commercial_user_provided_asset_is_also_gated(self):
        with self.assertRaisesRegex(ValueError, "explicit exception"):
            AssetProvenance(
                "user-nc", "user_provided", "user upload", "CC BY-NC 4.0",
                license_name="CC BY-NC 4.0",
                restrictions="Non-commercial use only",
            )

    def test_non_commercial_permission_text_cannot_bypass_gate(self):
        with self.assertRaisesRegex(ValueError, "explicit exception"):
            AssetProvenance(
                "user-nc-text", "user_provided", "user upload", "CC BY-NC 4.0",
            )

    def test_no_non_commercial_restriction_statement_is_not_misclassified(self):
        item = AssetProvenance(
            "commercial-ok", "user_provided", "user upload", "CC BY 4.0",
            license_name="CC BY 4.0",
            restrictions="No non-commercial restrictions",
        )
        self.assertFalse(item.non_commercial_exception_approved)


if __name__ == "__main__":
    unittest.main()
