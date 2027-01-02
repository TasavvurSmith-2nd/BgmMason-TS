import tempfile
import unittest
import wave
from pathlib import Path

from src.bgmmason_ts.contracts import AssetProvenance
from src.bgmmason_ts.ingestion import inspect_source, register_track
from src.bgmmason_ts.library import BgmLibrary


def make_wav(path):
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(2)
        audio.setsampwidth(2)
        audio.setframerate(48000)
        audio.writeframes(b"\x01\x00\x02\x00" * 4800)


class BgmIngestionTests(unittest.TestCase):
    def test_inspects_pcm_wav_without_modifying_source(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "music.wav"
            make_wav(path)
            before = path.read_bytes()
            info = inspect_source(path)
            self.assertEqual(info.duration_ms, 100)
            self.assertEqual(info.sample_rate_hz, 48000)
            self.assertEqual(info.channels, 2)
            self.assertEqual(path.read_bytes(), before)

    def test_registers_track_pending_instrumental_review(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "music.wav"
            make_wav(path)
            provenance = AssetProvenance("music", "user_provided", "user upload", "user permission")
            library = BgmLibrary()
            track = register_track(library, path, asset_id="music", title="Suspense",
                                   mood="suspense", style="ambient", tags=("mystery",),
                                   provenance=provenance, rights_verified=True)
            self.assertEqual(track.sha256, inspect_source(path).sha256)
            self.assertEqual(track.instrumental_review.status, "pending")
            self.assertEqual(len(library.assets), 1)

    def test_rejects_unverified_rights_and_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "music.wav"
            make_wav(path)
            library = BgmLibrary()
            provenance = AssetProvenance("music", "user_provided", "user upload", "permission",
                                         content_sha256="f" * 64)
            with self.assertRaises(ValueError):
                register_track(library, path, asset_id="music", title="Suspense",
                               mood="suspense", style="ambient", tags=("mystery",),
                               provenance=provenance, rights_verified=True)
            with self.assertRaises(ValueError):
                register_track(library, path, asset_id="music", title="Suspense",
                               mood="suspense", style="ambient", tags=("mystery",),
                               provenance=AssetProvenance("music", "user_provided", "user upload", "permission"),
                               rights_verified=False)

    def test_rejects_non_wav(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.wav"
            path.write_bytes(b"not audio")
            with self.assertRaises(ValueError):
                inspect_source(path)


if __name__ == "__main__":
    unittest.main()
