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

    def test_reviewed_looping_cue_handoff_creates_exact_length_derivative(self):
        import hashlib
        import struct
        import tempfile
        import wave
        from pathlib import Path
        from src.bgmmason_ts.handoff import build_handoff_artifacts
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "music.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(2)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(struct.pack("<hh", 800, -800) * 72000)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            provenance = AssetProvenance("music", "user_provided", "user upload", "permission")
            review = InstrumentalReview("approved", "Listened and confirmed instrumental.",
                                        False, False, False, False)
            asset = BgmAsset("music", str(source), "Suspense pad", "suspense",
                             "ambient", ("mystery",), 3000, provenance, True,
                             review, sha256=digest)
            library = BgmLibrary([asset])
            brief = MusicBrief("cue-loop", "scene-1", 0, 5000,
                               "suspense", "ambient", True, loop_intent=True)
            placement = library.place(brief, 6000)
            artifacts = build_handoff_artifacts(library, [placement],
                                                  {"music": review}, root / "handoff")
            self.assertEqual(len(artifacts), 1)
            artifact = artifacts[0]
            self.assertEqual(artifact.duration_ms, 5000)
            self.assertTrue(artifact.review.status == "approved")
            self.assertEqual(artifact.provenance.content_sha256,
                             hashlib.sha256(artifact.path.read_bytes()).hexdigest())
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getnframes(), 120000)


if __name__ == "__main__":
    unittest.main()
