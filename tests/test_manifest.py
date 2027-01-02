import json
import tempfile
import unittest
from pathlib import Path

from src.bgmmason_ts.contracts import MusicBrief
from src.bgmmason_ts.procedural import ProceduralBgmRenderer
from src.bgmmason_ts.manifest import write_bgm_manifest


class BgmManifestTests(unittest.TestCase):
    def test_manifest_preserves_cue_timing_instrumental_review_and_qc(self):
        brief = MusicBrief("cue-1", "scene-1", 500, 3000, "suspense", "ambient",
                           True, intensity=0.5, instrumentation=("strings",))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            draft = ProceduralBgmRenderer().render_draft(brief, root / "cue.wav")
            manifest_path = write_bgm_manifest(brief, draft, root / "manifest.json")
            payload = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["cue"]["cue_id"], "cue-1")
            self.assertEqual(payload["cue"]["start_ms"], 500)
            self.assertEqual(payload["output"]["sha256"], draft.sha256)
            self.assertEqual(payload["provenance"]["content_sha256"], draft.sha256)
            self.assertTrue(payload["provenance"]["asset_id"])
            self.assertTrue(payload["technical_qc"]["passed"])
            self.assertGreater(payload["technical_qc"]["rms_dbfs"], -42.0)
            self.assertEqual(payload["instrumental_review"]["status"], "pending")

    def test_manifest_rejects_mismatched_cue(self):
        brief = MusicBrief("cue-1", "scene-1", 0, 1000, "calm", "ambient", True)
        other = MusicBrief("cue-2", "scene-1", 0, 1000, "calm", "ambient", True)
        with tempfile.TemporaryDirectory() as directory:
            draft = ProceduralBgmRenderer().render_draft(brief, Path(directory) / "cue.wav")
            with self.assertRaisesRegex(ValueError, "cue_id"):
                write_bgm_manifest(other, draft, Path(directory) / "manifest.json")


if __name__ == "__main__":
    unittest.main()
