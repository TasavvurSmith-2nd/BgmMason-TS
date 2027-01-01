import json
import tempfile
import unittest
from pathlib import Path

from bgmmason.contracts import MusicCueRequest, MusicMood, MusicPackage
from bgmmason.manifest import write_manifest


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
        cue = MusicCueRequest("cue-1", "scene-1", MusicMood.HORROR, 0, 1000, 0.5)
        package = MusicPackage("scene-1", (cue,))
        with tempfile.TemporaryDirectory() as tmp:
            path = write_manifest(package, "music.wav", Path(tmp) / "manifest.json")
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["provenance"]["source_type"], "procedural_test_fallback")
        self.assertFalse(data["provenance"]["external_asset"])
        self.assertFalse(data["provenance"]["production_quality_approved"])
        self.assertEqual(data["provenance"]["license_review"], "not_applicable_no_external_asset")


if __name__ == "__main__":
    unittest.main()
