import tempfile
import unittest
import wave
from pathlib import Path

from bgmmason.contracts import MusicCueRequest, MusicMood
from bgmmason.render import render_cue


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


if __name__ == "__main__":
    unittest.main()
