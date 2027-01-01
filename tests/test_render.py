import tempfile
import unittest
import wave
from pathlib import Path

from bgmmason.contracts import MusicCueRequest, MusicMood, MusicPackage
from bgmmason.render import render_cue, render_package


class RenderTests(unittest.TestCase):
    def test_instrumental_cue_renders_wav(self):
        cue = MusicCueRequest("cue-1", "scene-1", MusicMood.HORROR, 0, 1500, 0.6)
        with tempfile.TemporaryDirectory() as tmp:
            path = render_cue(cue, Path(tmp) / "horror.wav")
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 36000)

    def test_cue_contains_no_vocal_track(self):
        cue = MusicCueRequest("cue-2", "scene-1", MusicMood.SAD, 0, 500, 0.5)
        self.assertTrue(cue.instrumental_only)
        self.assertFalse(cue.allow_vocals)
        self.assertFalse(cue.allow_lyrics)

    def test_rejects_sample_rate_outside_shared_handoff_contract(self):
        cue = MusicCueRequest("rate", "scene-1", MusicMood.HORROR, 0, 100, 0.5)
        with tempfile.TemporaryDirectory() as tmp:
            for rate in (0, 16000, 48000, True, 24000.0):
                with self.subTest(rate=rate), self.assertRaisesRegex(ValueError, "24000"):
                    render_cue(cue, Path(tmp) / "bad.wav", sample_rate=rate)
                    render_package(MusicPackage("scene-1", (cue,)), Path(tmp) / "bad-package.wav", sample_rate=rate)

    def test_empty_package_is_rejected_instead_of_writing_zero_frame_wav(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "at least one instrumental cue"):
                render_package(MusicPackage("scene-1", ()), Path(tmp) / "empty.wav")

    def test_package_places_cues_on_scene_timeline(self):
        cues = (
            MusicCueRequest("one", "scene-1", MusicMood.PEACEFUL, 0, 1000, 0.4),
            MusicCueRequest("two", "scene-1", MusicMood.HORROR, 1500, 1000, 0.5),
        )
        package = MusicPackage("scene-1", cues)
        with tempfile.TemporaryDirectory() as tmp:
            path = render_package(package, Path(tmp) / "scene.wav")
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getnframes(), 60000)


if __name__ == "__main__":
    unittest.main()
