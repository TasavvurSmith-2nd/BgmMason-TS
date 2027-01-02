import tempfile
import unittest
from pathlib import Path

from src.bgmmason_ts.contracts import MusicBrief
from src.bgmmason_ts.engine import BgmRequest
from src.bgmmason_ts.procedural_adapter import ProceduralBgmAdapter, ProceduralBgmEngineAdapter


class ProceduralBgmAdapterTests(unittest.TestCase):
    def brief(self):
        return MusicBrief(
            "theme-cue-01", "scene-01", 0, 1800, "suspense", "ambient", True,
            intensity=0.65, instrumentation=("strings",), theme_id="main-theme",
        )

    def test_architecture_engine_adapter_name_is_exported(self):
        self.assertIs(ProceduralBgmEngineAdapter, ProceduralBgmAdapter)

    def test_adapter_generates_a_real_unapproved_instrumental_cpu_draft(self):
        with tempfile.TemporaryDirectory() as directory:
            adapter = ProceduralBgmAdapter()
            draft = adapter.generate_draft(BgmRequest(self.brief()), Path(directory) / "cue.wav")
            self.assertEqual(adapter.execution_device, "cpu")
            self.assertEqual(adapter.execution_location, "local")
            self.assertEqual(adapter.capabilities.engine_id, draft.engine_id)
            self.assertEqual(draft.cue_id, "theme-cue-01")
            self.assertEqual(draft.sample_rate_hz, 24000)
            self.assertEqual(draft.duration_ms, 1800)
            self.assertEqual(len(draft.sha256), 64)
            self.assertTrue(draft.qc.passed)
            self.assertEqual(draft.status, "draft_requires_listening_review")
            self.assertTrue(adapter.capabilities.instrumental_only_guarantee)

    def test_adapter_rejects_unavailable_export_settings(self):
        adapter = ProceduralBgmAdapter()
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "fixed at 24000"):
                adapter.generate_draft(
                    BgmRequest(self.brief(), sample_rate_hz=48000),
                    Path(directory) / "wrong-rate.wav",
                )
            with self.assertRaisesRegex(ValueError, "WAV only"):
                adapter.generate_draft(
                    BgmRequest(self.brief(), output_format="flac"),
                    Path(directory) / "wrong-format.flac",
                )

    def test_adapter_rejects_unsupported_style_and_looping(self):
        adapter = ProceduralBgmAdapter()
        with tempfile.TemporaryDirectory() as directory:
            wrong_style = MusicBrief(
                "bad-style", "scene", 0, 1000, "epic", "cinematic", True
            )
            with self.assertRaisesRegex(ValueError, "engine does not support music style"):
                adapter.generate_draft(BgmRequest(wrong_style), Path(directory) / "style.wav")
            looping = MusicBrief(
                "loop", "scene", 0, 1000, "calm", "ambient", True, loop_intent=True
            )
            with self.assertRaisesRegex(ValueError, "loop intent"):
                adapter.generate_draft(BgmRequest(looping), Path(directory) / "loop.wav")


if __name__ == "__main__":
    unittest.main()
