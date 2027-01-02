import tempfile
import unittest
from pathlib import Path

from src.bgmmason_ts.contracts import AssetProvenance, InstrumentalReview, MusicBrief
from src.bgmmason_ts.library import BgmAsset, BgmLibrary, file_sha256, write_catalogue


def asset(asset_id="suspense-pad", duration=60000, review=None):
    return BgmAsset(asset_id, "library/suspense.wav", "Suspense atmospheric pad",
                    "suspense", "ambient", ("mystery", "dark atmosphere"), duration,
                    AssetProvenance(asset_id, "user_provided", "user upload", "user permission"),
                    True, review or InstrumentalReview("approved", "listened; clean instrumental",
                                                       False, False, False, False),
                    ("strings", "pad"), "main-theme", "b" * 64)


class BgmLibraryTests(unittest.TestCase):
    def test_matching_is_ranked_and_stable(self):
        library = BgmLibrary([asset("z-track"), asset("a-track")])
        brief = MusicBrief("c1", "s1", 1000, 20000, "suspense", "ambient", True,
                           instrumentation=("strings",), theme_id="main-theme")
        self.assertEqual([x.asset_id for x in library.find_matches(brief)],
                         ["a-track", "z-track"])

    def test_pending_instrumental_review_is_not_selectable(self):
        library = BgmLibrary([asset(review=InstrumentalReview("pending"))])
        brief = MusicBrief("c1", "s1", 0, 10000, "suspense", "ambient", True)
        with self.assertRaises(LookupError):
            library.place(brief, 20000)

    def test_short_track_requires_explicit_loop_intent(self):
        library = BgmLibrary([asset(duration=5000)])
        brief = MusicBrief("c1", "s1", 0, 10000, "suspense", "ambient", True)
        with self.assertRaises(ValueError):
            library.place(brief, 20000)
        looped = MusicBrief("c2", "s1", 0, 10000, "suspense", "ambient", True,
                            loop_intent=True)
        self.assertTrue(library.place(looped, 20000).loop_required)

    def test_no_match_fails_closed(self):
        library = BgmLibrary([asset()])
        brief = MusicBrief("c1", "s1", 0, 10000, "cheerful", "orchestral", True)
        with self.assertRaises(LookupError):
            library.place(brief, 20000)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            BgmLibrary([asset(), asset()])

    def test_catalogue_export_is_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            write_catalogue(target, BgmLibrary([asset()]))
            first = target.read_bytes()
            write_catalogue(target, BgmLibrary([asset()]))
            self.assertEqual(first, target.read_bytes())

    def test_hash_helper(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample.bin"
            target.write_bytes(b"sample")
            self.assertEqual(len(file_sha256(target)), 64)

    def test_source_path_must_stay_inside_library_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "library"
            root.mkdir()
            outside = Path(directory) / "outside.wav"
            outside.write_bytes(b"source")
            item = asset()
            from src.bgmmason_ts.library import verify_asset_file
            item = BgmAsset(item.asset_id, "../outside.wav", item.title, item.mood,
                            item.style, item.tags, item.duration_ms, item.provenance,
                            item.rights_verified, item.instrumental_review,
                            item.instrumentation, item.theme_id)
            with self.assertRaises(ValueError):
                verify_asset_file(item, root)


    def test_catalogue_round_trip(self):
        from src.bgmmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            original = BgmLibrary([asset()])
            write_catalogue(target, original)
            loaded = load_catalogue(target)
            self.assertEqual(loaded.assets, original.assets)

    def test_catalogue_rejects_unknown_schema(self):
        from src.bgmmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            target.write_text('{"schema_version":"99","assets":[]}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_catalogue(target)

    def test_duplicate_content_hashes_are_reported_without_mutation(self):
        from src.bgmmason_ts.library import duplicate_asset_hashes
        library = BgmLibrary([asset("copy-a"), asset("copy-b")])
        before = tuple(item.asset_id for item in library.assets)
        duplicates = duplicate_asset_hashes(library)
        self.assertEqual(duplicates, {"b" * 64: ("copy-a", "copy-b")})
        self.assertEqual(tuple(item.asset_id for item in library.assets), before)

    def test_record_review_persists_instrumental_decision_and_rejects_bad_track(self):
        from src.bgmmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            library = BgmLibrary([asset(review=InstrumentalReview("pending"))])
            approved = InstrumentalReview("approved", "Listened; clean instrumental.",
                                           False, False, False, False)
            updated = library.record_review("suspense-pad", approved)
            self.assertEqual(updated.instrumental_review, approved)
            write_catalogue(target, library)
            loaded = load_catalogue(target)
            self.assertEqual(loaded.assets[0].instrumental_review, approved)
            rejected = InstrumentalReview("rejected", "Contains speech.",
                                          True, False, True, False)
            library.record_review("suspense-pad", rejected)
            brief = MusicBrief("c1", "s1", 0, 10000, "suspense", "ambient", True)
            with self.assertRaises(LookupError):
                library.place(brief, 20000)

    def test_cue_selection_varies_deterministically_and_avoids_recent_tracks(self):
        library = BgmLibrary([asset("a-track"), asset("b-track"), asset("c-track")])
        first_brief = MusicBrief("cue-1", "scene-1", 0, 20000, "suspense", "ambient",
                                 True, instrumentation=("strings",), theme_id="main-theme")
        second_brief = MusicBrief("cue-2", "scene-1", 25000, 20000, "suspense", "ambient",
                                  True, instrumentation=("strings",), theme_id="main-theme")
        first = library.place(first_brief, 60000)
        second = library.place(second_brief, 60000, previous_asset_ids=(first.asset_id,))
        repeated = library.place(second_brief, 60000, previous_asset_ids=(first.asset_id,))
        self.assertNotEqual(first.asset_id, second.asset_id)
        self.assertEqual(second, repeated)

    def test_source_media_metadata_survives_catalogue_roundtrip(self):
        from src.bgmmason_ts.library import load_catalogue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "catalogue.json"
            item = BgmAsset(
                "compressed", "library/theme.m4a", "Theme", "suspense", "ambient",
                ("mystery",), 12000,
                AssetProvenance("compressed", "user_provided", "user upload", "permission"),
                True, InstrumentalReview("approved", "Instrumental.",
                                         False, False, False, False),
                ("strings",), "theme", "d" * 64,
                source_codec_name="aac", source_container_format="mov,mp4,m4a",
                source_sample_rate_hz=44100, source_channels=2, source_size_bytes=123456,
            )
            write_catalogue(target, BgmLibrary([item]))
            restored = load_catalogue(target).assets[0]
            self.assertEqual(restored.source_codec_name, "aac")
            self.assertEqual(restored.source_container_format, "mov,mp4,m4a")
            self.assertEqual(restored.source_sample_rate_hz, 44100)
            self.assertEqual(restored.source_channels, 2)
            self.assertEqual(restored.source_size_bytes, 123456)


if __name__ == "__main__":
    unittest.main()
