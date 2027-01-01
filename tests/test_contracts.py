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
        for kwargs in ({"duration_ms": 0}, {"intensity": -0.1},
                       {"start_ms": 1.5}, {"duration_ms": True},
                       {"intensity": float("nan")}, {"intensity": float("inf")},
                       {"intensity": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.make_cue(**kwargs)

    def test_rejects_nonboolean_flags_and_invalid_notes(self):
        for kwargs in ({"loop": 1}, {"loop": "yes"}, {"instrumental_only": 1}, {"notes": None}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.make_cue(**kwargs)

    def test_package_requires_nonempty_timeline_identity_and_typed_cues(self):
        with self.assertRaisesRegex(ValueError, "timeline_id"):
            MusicPackage("scene-01", timeline_id="  ")
        with self.assertRaisesRegex(ValueError, "MusicCueRequest"):
            MusicPackage("scene-01", cues=("not-a-cue",))


if __name__ == "__main__":
    unittest.main()
