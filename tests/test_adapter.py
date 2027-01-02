import tempfile
import unittest
from pathlib import Path

from src.bgmmason_ts.adapter import ProceduralBgmEngineAdapter
from src.bgmmason_ts.approval import approve_procedural_bgm_draft
from src.bgmmason_ts.contracts import InstrumentalReview, MusicBrief
from src.bgmmason_ts.engine import BgmRequest


class ProceduralBgmAdapterTests(unittest.TestCase):
    def test_approved_brief_runs_through_adapter_to_reviewed_artifact(self):
        brief = MusicBrief("cue-adapter", "scene-1", 0, 1800, "suspense",
                           "ambient", True, intensity=0.6,
                           instrumentation=("strings",))
        with tempfile.TemporaryDirectory() as tmp:
            adapter = ProceduralBgmEngineAdapter()
            draft = adapter.generate_draft(BgmRequest(brief), Path(tmp) / "cue.wav")
            self.assertTrue(draft.path.is_file())
            self.assertEqual(draft.cue_id, brief.cue_id)
            self.assertEqual(draft.duration_ms, brief.duration_ms)
            self.assertEqual(draft.sample_rate_hz, 24000)
            self.assertTrue(draft.qc.passed)
            review = InstrumentalReview(
                "approved", "Synthetic test approval fixture",
                contains_vocals=False, contains_lyrics=False,
                contains_speech=False, contains_sfx=False,
            )
            artifact = approve_procedural_bgm_draft(brief, draft, review)
            self.assertEqual(artifact.cue_id, brief.cue_id)
            self.assertEqual(artifact.scene_id, brief.scene_id)
            self.assertEqual(artifact.start_ms, brief.start_ms)
            self.assertEqual(artifact.mood, brief.mood)
            self.assertEqual(artifact.style, brief.style)
            self.assertEqual(artifact.theme_id, brief.theme_id)
            self.assertEqual(artifact.provenance.content_sha256, draft.sha256)
            self.assertTrue(adapter.capabilities.instrumental_only_guarantee)

    def test_rejects_unsupported_sample_rate_and_format(self):
        brief = MusicBrief("cue-invalid", "scene-1", 0, 1000, "calm",
                           "ambient", True)
        with tempfile.TemporaryDirectory() as tmp:
            adapter = ProceduralBgmEngineAdapter()
            with self.assertRaisesRegex(ValueError, "fixed at 24000"):
                adapter.generate_draft(BgmRequest(brief, sample_rate_hz=48000), Path(tmp) / "x.wav")
            with self.assertRaisesRegex(ValueError, "WAV only"):
                adapter.generate_draft(BgmRequest(brief, output_format="flac"), Path(tmp) / "x.wav")


if __name__ == "__main__":
    unittest.main()
