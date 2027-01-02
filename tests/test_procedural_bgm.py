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
            qc = inspect_wav(path)
            self.assertTrue(path.is_file())
            self.assertEqual(draft.status, "draft_requires_listening_review")
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(qc.passed)
            self.assertEqual(qc.duration_ms, 5000)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual(wav.getframerate(), 24000)
                self.assertEqual(wav.getnframes(), 120000)
                self.assertGreater(wav.getnframes(), 0)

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
