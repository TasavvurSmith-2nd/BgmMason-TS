import tempfile
import unittest
import zipfile
from pathlib import Path

from src.bgmmason_ts.archive import stage_audio_archive


class BgmArchiveTests(unittest.TestCase):
    def test_stages_audio_and_preserves_licence_sidecars(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "bgm.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("tracks/theme.mp3", b"mp3-data")
                bundle.writestr("notes.txt", "ignore")
                bundle.writestr("LICENSE", "terms")
                bundle.writestr("attribution.csv", "asset,creator\\nclip,Example Artist")
            report = stage_audio_archive(archive, Path(directory) / "stage")
            self.assertEqual(len(report.extracted_files), 1)
            self.assertEqual(report.ignored_non_audio, ())
            self.assertEqual(len(report.extracted_sidecars), 3)
            sidecars = {Path(item).name: Path(item).read_text(encoding="utf-8")
                        for item in report.extracted_sidecars}
            self.assertEqual(sidecars, {
                "notes.txt": "ignore", "LICENSE": "terms",
                "attribution.csv": "asset,creator\\nclip,Example Artist",
            })
            self.assertEqual(Path(report.extracted_files[0]).read_bytes(), b"mp3-data")

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "bad.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("../escape.mp3", b"bad")
            with self.assertRaises(ValueError):
                stage_audio_archive(archive, Path(directory) / "stage")

    def test_rejects_backslash_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "bad.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("..\\escape.mp3", b"bad")
            with self.assertRaises(ValueError):
                stage_audio_archive(archive, Path(directory) / "stage")

    def test_rejects_too_many_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "many.zip"
            with zipfile.ZipFile(archive, "w") as bundle:
                bundle.writestr("a.mp3", b"a")
                bundle.writestr("b.mp3", b"b")
            with self.assertRaises(ValueError):
                stage_audio_archive(archive, Path(directory) / "stage", max_files=1)


if __name__ == "__main__":
    unittest.main()
