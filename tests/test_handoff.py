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
            artifacts = build_handoff_artifacts(
                library, [placement], {"music": review}, root / "handoff",
                processing_by_cue={"cue-loop": {"fade_in_ms": 100,
                                                 "fade_out_ms": 100, "gain_db": -3.0}},
            )
            self.assertEqual(len(artifacts), 1)
            artifact = artifacts[0]
            self.assertEqual(artifact.duration_ms, 5000)
            self.assertTrue(artifact.review.status == "approved")
            self.assertEqual(artifact.provenance.content_sha256,
                             hashlib.sha256(artifact.path.read_bytes()).hexdigest())
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getnframes(), 120000)
                samples = struct.unpack("<" + "h" * 240000, audio.readframes(120000))
                self.assertLess(abs(samples[0]), abs(samples[24000]))
                self.assertLess(abs(samples[-1]), abs(samples[24000]))

    def test_handoff_resamples_non_24khz_source_to_mixer_contract(self):
        import hashlib
        import struct
        import tempfile
        import wave
        from pathlib import Path
        from unittest.mock import patch
        from src.bgmmason_ts.handoff import build_handoff_artifacts
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "theme.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(2)
                audio.setsampwidth(2)
                audio.setframerate(48000)
                audio.writeframes(struct.pack("<hh", 800, -800) * 48000)
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            review = InstrumentalReview("approved", "Instrumental.", False, False, False, False)
            asset = BgmAsset("music", str(source), "Mystery", "mystery", "ambient", (),
                             1000, AssetProvenance("music", "user_provided",
                             "user upload", "permission"), True, review, sha256=digest)
            library = BgmLibrary([asset])
            placement = library.place(MusicBrief("cue", "scene", 0, 500, "mystery",
                                      "ambient", True), 1000)
            def fake_decode(src, dst, *, sample_rate_hz=24000, **kwargs):
                self.assertEqual(sample_rate_hz, 24000)
                with wave.open(str(dst), "wb") as audio:
                    audio.setnchannels(2)
                    audio.setsampwidth(2)
                    audio.setframerate(sample_rate_hz)
                    audio.writeframes(struct.pack("<hh", 800, -800) * 24000)
            with patch("src.bgmmason_ts.handoff.decode_to_pcm16_wav", side_effect=fake_decode):
                artifact = build_handoff_artifacts(library, [placement],
                    {"music": review}, root / "handoff")[0]
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 24000)
                self.assertEqual(audio.getnframes(), 12000)

    def test_handoff_rejects_pending_instrumental_review(self):
        import tempfile
        import wave
        from pathlib import Path
        from src.bgmmason_ts.handoff import build_handoff_artifacts
        from src.bgmmason_ts.library import BgmPlacement
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "music.wav"
            with wave.open(str(source), "wb") as audio:
                audio.setnchannels(2)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(bytes([0x20, 0x00, 0x20, 0x00]) * 24000)
            pending = InstrumentalReview("pending")
            asset = BgmAsset("music", str(source), "Mystery", "mystery",
                             "ambient", (), 1000,
                             AssetProvenance("music", "user_provided",
                             "user upload", "permission"), True, pending)
            library = BgmLibrary([asset])
            placement = BgmPlacement("cue", "scene", "music", 0, 500,
                                     False, None, True)
            with self.assertRaisesRegex(ValueError, "approved instrumental review"):
                build_handoff_artifacts(library, [placement],
                    {"music": pending}, root / "handoff")

    def test_manifest_respects_explicit_placement_review_gate(self):
        from src.bgmmason_ts.library import BgmPlacement
        asset = BgmAsset("a1", "library/music.wav", "Suspense pad", "suspense",
                         "ambient", ("mystery",), 30000,
                         AssetProvenance("a1", "user_provided", "user upload", "permission"),
                         True, InstrumentalReview("approved", "listened",
                                                  False, False, False, False))
        library = BgmLibrary([asset])
        placement = BgmPlacement("cue1", "scene-3", "a1", 1000, 10000,
                                 False, "b" * 64, True)
        manifest = build_manifest(library, [placement], "request-1", 20000)
        self.assertFalse(manifest["production_ready"])
        self.assertEqual(manifest["review_required_asset_ids"], ["a1"])


if __name__ == "__main__":
    unittest.main()
