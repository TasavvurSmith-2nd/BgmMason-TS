import unittest

from bgmmason.contracts import MusicCueRequest, MusicMood, MusicPackage


class MusicContractTests(unittest.TestCase):
    def make_cue(self, **changes):
        values = dict(
            cue_id="music-001", scene_id="scene-01", mood=MusicMood.HORROR,
            start_ms=0, duration_ms=30000, intensity=0.7,
        )
        values.update(changes)
        return MusicCueRequest(**values)

    def test_instrumental_horror_cue_is_valid(self):
        cue = self.make_cue()
        self.assertTrue(cue.instrumental_only)
        self.assertFalse(cue.allow_vocals)
        self.assertFalse(cue.allow_lyrics)

    def test_rejects_vocals_or_lyrics(self):
        with self.assertRaises(ValueError):
            self.make_cue(allow_vocals=True)
        with self.assertRaises(ValueError):
            self.make_cue(allow_lyrics=True)
        with self.assertRaises(ValueError):
            self.make_cue(instrumental_only=False)

    def test_package_rejects_cross_scene_cues(self):
        with self.assertRaises(ValueError):
            MusicPackage("scene-01", (self.make_cue(scene_id="scene-02"),))

    def test_rejects_invalid_timing_and_intensity(self):
        with self.assertRaises(ValueError):
            self.make_cue(duration_ms=0)
        with self.assertRaises(ValueError):
            self.make_cue(intensity=-0.1)


if __name__ == "__main__":
    unittest.main()
