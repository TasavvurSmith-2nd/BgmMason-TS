import tempfile
import unittest
from pathlib import Path

from bgmmason.candidates import VibeBGMAdapter


class VibeCandidateTests(unittest.TestCase):
    def test_text_to_music_uses_official_cli_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adapter = VibeBGMAdapter(root / "vibe", root / "weights", root / "vae")
            argv = adapter.build_command("An instrumental tense forest cue", root / "out.wav")
        self.assertTrue(argv[1].endswith("scripts/infer_ttm.py"))
        self.assertIn("--ckpt_dir", argv)
        self.assertIn("--audiovae_path", argv)
        self.assertIn("--text", argv)
        self.assertNotIn("--video_path", argv)
        self.assertIn("--output", argv)

    def test_video_to_music_uses_video_conditioned_entrypoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adapter = VibeBGMAdapter(root / "vibe", root / "weights", root / "vae")
            argv = adapter.build_command(
                "Instrumental suspense cue, no vocals",
                root / "out.wav",
                video_path=root / "scene.mp4",
            )
        self.assertTrue(argv[1].endswith("scripts/infer_v2m.py"))
        self.assertIn("--video_path", argv)
        self.assertIn(str((root / "scene.mp4").resolve()), argv)

    def test_rejects_empty_or_non_text_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            adapter = VibeBGMAdapter(root / "vibe", root / "weights", root / "vae")
            for prompt in ("   ", None, 42):
                with self.subTest(prompt=prompt), self.assertRaisesRegex(ValueError, "prompt"):
                    adapter.build_command(prompt, root / "out.wav")

    def test_rejects_non_positive_or_boolean_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for timeout in (0, -1, 1.5, True):
                with self.subTest(timeout=timeout), self.assertRaisesRegex(ValueError, "timeout_seconds"):
                    VibeBGMAdapter(root / "vibe", root / "weights", root / "vae", timeout_seconds=timeout)

    def test_rejects_missing_python_executable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "python executable"):
                VibeBGMAdapter(root / "vibe", root / "weights", root / "vae", python=" ")


if __name__ == "__main__":
    unittest.main()
