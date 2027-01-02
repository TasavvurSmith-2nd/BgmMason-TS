import tempfile
import unittest
import wave
from pathlib import Path

from src.bgmmason_ts.contracts import MusicBrief
from src.bgmmason_ts.procedural import ProceduralBgmRenderer
from src.bgmmason_ts.wav_qc import inspect_wav


class ProceduralBgmTests(unittest.TestCase):
    def test_approved_ambient_brief_generates_instrumental_draft_wav(self):
        brief = MusicBrief("cue-1", "scene-1", 0, 5000, "suspense", "ambient",
                           True, intensity=0.7, instrumentation=("strings",))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cue.wav"
            draft = ProceduralBgmRenderer().render_draft(brief, path)
            self.assertTrue(path.is_file())
            self.assertEqual(draft.status, "draft_requires_listening_review")
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(draft.qc.passed)
            self.assertGreater(draft.qc.peak_abs, 1000)
            self.assertGreater(draft.qc.rms_dbfs, -42.0)
            self.assertEqual(draft.qc.duration_ms, 5000)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 120000)
                self.assertGreater(wav.getnframes(), 0)

    def test_unsupported_loop_and_instrumentation_are_rejected(self):
        renderer = ProceduralBgmRenderer()
        with tempfile.TemporaryDirectory() as directory:
            loop_brief = MusicBrief("loop", "s", 0, 1000, "calm", "ambient",
                                    True, loop_intent=True)
            with self.assertRaisesRegex(ValueError, "loop intent"):
                renderer.render_draft(loop_brief, Path(directory) / "loop.wav")
            instrument_brief = MusicBrief("inst", "s", 0, 1000, "calm", "ambient",
                                          True, instrumentation=("flute",))
            with self.assertRaisesRegex(ValueError, "instrumentation"):
                renderer.render_draft(instrument_brief, Path(directory) / "inst.wav")

    def test_seeded_cue_is_reproducible(self):
        brief = MusicBrief("stable-cue", "scene", 0, 2000, "suspense", "ambient",
                           True, intensity=0.5, instrumentation=("strings",))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralBgmRenderer()
            first = renderer.render_draft(brief, root / "first.wav")
            second = renderer.render_draft(brief, root / "second.wav")
            self.assertEqual(first.sha256, second.sha256)

    def test_theme_id_reuses_musical_seed_across_cues(self):
        first_brief = MusicBrief(
            "cue-a", "scene-a", 0, 1600, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="main-theme",
        )
        same_theme = MusicBrief(
            "cue-b", "scene-b", 0, 1600, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="main-theme",
        )
        new_theme = MusicBrief(
            "cue-c", "scene-c", 0, 1600, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="secondary-theme",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralBgmRenderer()
            first = renderer.render_draft(first_brief, root / "a.wav")
            repeated = renderer.render_draft(same_theme, root / "b.wav")
            distinct = renderer.render_draft(new_theme, root / "c.wav")
            self.assertEqual(first.sha256, repeated.sha256)
            self.assertNotEqual(first.sha256, distinct.sha256)

    def test_mood_changes_harmonic_progression(self):
        suspense = MusicBrief(
            "same-cue", "scene", 0, 3200, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="shared-theme",
        )
        calm = MusicBrief(
            "same-cue", "scene", 0, 3200, "calm", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="shared-theme",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralBgmRenderer()
            dark_draft = renderer.render_draft(suspense, root / "suspense.wav")
            calm_draft = renderer.render_draft(calm, root / "calm.wav")
            self.assertNotEqual(dark_draft.sha256, calm_draft.sha256)
            self.assertTrue(dark_draft.qc.passed)
            self.assertTrue(calm_draft.qc.passed)


    def test_instrumentation_selects_distinct_melodic_timbre(self):
        strings = MusicBrief(
            "same-cue", "scene", 0, 4000, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("strings",), theme_id="same-theme",
        )
        piano = MusicBrief(
            "same-cue", "scene", 0, 4000, "suspense", "ambient", True,
            intensity=0.6, instrumentation=("piano",), theme_id="same-theme",
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            renderer = ProceduralBgmRenderer()
            string_draft = renderer.render_draft(strings, root / "strings.wav")
            piano_draft = renderer.render_draft(piano, root / "piano.wav")
            self.assertNotEqual(string_draft.sha256, piano_draft.sha256)
            self.assertTrue(string_draft.qc.passed)
            self.assertTrue(piano_draft.qc.passed)

    def test_duration_and_format_limits_are_explicit(self):
        renderer = ProceduralBgmRenderer()
        with tempfile.TemporaryDirectory() as directory:
            long_brief = MusicBrief("long", "s", 0, 60001, "suspense", "ambient", True)
            with self.assertRaisesRegex(ValueError, "limited"):
                renderer.render_draft(long_brief, Path(directory) / "long.wav")
            normal = MusicBrief("format", "s", 0, 1000, "suspense", "ambient", True)
            with self.assertRaisesRegex(ValueError, "WAV only"):
                renderer.render_draft(normal, Path(directory) / "music.flac")

    def test_unapproved_and_unsupported_briefs_are_rejected(self):
        renderer = ProceduralBgmRenderer()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "Director-approved"):
                renderer.render_draft(MusicBrief("c", "s", 0, 1000, "calm", "ambient", False),
                                      Path(directory) / "x.wav")
            with self.assertRaisesRegex(ValueError, "unsupported"):
                renderer.render_draft(MusicBrief("c", "s", 0, 1000, "epic", "cinematic", True),
                                      Path(directory) / "x.wav")


if __name__ == "__main__":
    unittest.main()
