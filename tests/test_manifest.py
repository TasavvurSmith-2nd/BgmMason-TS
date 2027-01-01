import json
import tempfile
import unittest
from pathlib import Path

from bgmmason.contracts import MusicCueRequest, MusicMood, MusicPackage
from bgmmason.manifest import write_manifest


def valid_package():
    cue = MusicCueRequest("cue-1", "scene-1", MusicMood.PEACEFUL, 0, 1000, 0.5)
    return MusicPackage("scene-1", (cue,))


class ManifestTests(unittest.TestCase):
    def test_manifest_preserves_cue_timing_and_instrumental_policy(self):
        cue = MusicCueRequest("cue-1", "scene-1", MusicMood.HORROR, 750, 2200, 0.8, loop=True)
        package = MusicPackage("scene-1", (cue,))
        with tempfile.TemporaryDirectory() as tmp:
            path = write_manifest(package, "music.wav", Path(tmp) / "manifest.json")
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["cues"][0]["start_ms"], 750)
        self.assertTrue(data["cues"][0]["instrumental_only"])
        self.assertFalse(data["cues"][0]["allow_vocals"])
        self.assertFalse(data["cues"][0]["allow_lyrics"])

    def test_manifest_marks_oscillator_output_as_nonproduction_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_manifest(valid_package(), "music.wav", Path(tmp) / "manifest.json")
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["provenance"]["source_type"], "procedural_test_fallback")
        self.assertFalse(data["provenance"]["external_asset"])
        self.assertFalse(data["provenance"]["production_quality_approved"])
        self.assertEqual(data["provenance"]["license_review"], "not_applicable_no_external_asset")

    def test_manifest_rejects_sample_rate_that_breaks_shared_handoff_contract(self):
        package = valid_package()
        with tempfile.TemporaryDirectory() as tmp:
            for rate in (16000, 48000, 0, True, 24000.0):
                with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "24000"):
                    write_manifest(package, "music.wav", Path(tmp) / "manifest.json", sample_rate=rate)

    def test_manifest_rejects_empty_audio_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "audio_path"):
                write_manifest(valid_package(), "  ", Path(tmp) / "manifest.json")

    def test_manifest_rejects_empty_cue_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "instrumental cue"):
                write_manifest(MusicPackage("scene-1"), "music.wav", Path(tmp) / "manifest.json")

    def test_manifest_rejects_invalid_path_and_package_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp) / "manifest.json"
            package = valid_package()
            for bad_path in (None, 123, object()):
                with self.subTest(audio_path=bad_path), self.assertRaisesRegex(ValueError, "audio_path"):
                    write_manifest(package, bad_path, destination)
            with self.assertRaisesRegex(ValueError, "output_path"):
                write_manifest(package, "audio.wav", None)
            with self.assertRaisesRegex(ValueError, "package"):
                write_manifest(object(), "audio.wav", destination)


if __name__ == "__main__":
    unittest.main()
