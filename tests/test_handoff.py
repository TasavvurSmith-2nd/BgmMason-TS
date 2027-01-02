import unittest

from src.bgmmason_ts.contracts import AssetProvenance, InstrumentalReview, MusicBrief
from src.bgmmason_ts.library import BgmAsset, BgmLibrary
from src.bgmmason_ts.handoff import build_manifest


class BgmHandoffTests(unittest.TestCase):
    def test_manifest_preserves_cue_scene_track_and_rights(self):
        asset = BgmAsset("a1", "library/music.wav", "Suspense pad", "suspense",
                         "ambient", ("mystery",), 30000,
                         AssetProvenance("a1", "user_provided", "user upload", "user permission"),
                         True, InstrumentalReview("approved", "listened",
                                                  False, False, False, False),
                         sha256="b" * 64)
        library = BgmLibrary([asset])
        brief = MusicBrief("cue1", "scene-3", 1000, 10000, "suspense", "ambient", True)
        placement = library.place(brief, 20000)
        manifest = build_manifest(library, [placement], "request-1", 20000)
        self.assertEqual(manifest["placements"][0]["placement"]["scene_id"], "scene-3")
        self.assertEqual(manifest["placements"][0]["asset"]["provenance"]["license_or_permission"],
                         "user permission")
        self.assertEqual(manifest["placements"][0]["asset"]["instrumental_review"]["status"],
                         "approved")
        self.assertTrue(manifest["production_ready"])

    def test_manifest_rejects_out_of_timeline_placement(self):
        asset = BgmAsset("a1", "library/music.wav", "Suspense pad", "suspense",
                         "ambient", ("mystery",), 30000,
                         AssetProvenance("a1", "user_provided", "user upload", "user permission"),
                         True, InstrumentalReview("approved", "listened",
                                                  False, False, False, False))
        library = BgmLibrary([asset])
        brief = MusicBrief("cue1", "s1", 1000, 10000, "suspense", "ambient", True)
        placement = library.place(brief, 20000)
        with self.assertRaises(ValueError):
            build_manifest(library, [placement], "request-1", 5000)


if __name__ == "__main__":
    unittest.main()
