import hashlib
import struct
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

from src.bgmmason_ts.archive import stage_audio_archive
from src.bgmmason_ts.contracts import AssetProvenance, InstrumentalReview, MusicBrief
from src.bgmmason_ts.handoff import build_handoff_artifacts, build_manifest
from src.bgmmason_ts.ingestion import register_track
from src.bgmmason_ts.library import BgmLibrary


class BgmLibraryPipelineTests(unittest.TestCase):
    def test_zip_ingestion_review_loop_processing_and_speech_handoff(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "suspense.wav"
            with wave.open(str(original), "wb") as audio:
                audio.setnchannels(2)
                audio.setsampwidth(2)
                audio.setframerate(24000)
                audio.writeframes(struct.pack("<hh", 900, -900) * 24000)
            original_bytes = original.read_bytes()
            archive = root / "bgm.zip"
            with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as bundle:
                bundle.write(original, "selected/suspense.wav")
                bundle.writestr("notes.txt", "selected instrumental track")
            staged_root = root / "staged"
            report = stage_audio_archive(archive, staged_root)
            self.assertEqual(len(report.extracted_files), 1)
            self.assertEqual(report.ignored_non_audio, ())
            self.assertEqual(len(report.extracted_sidecars), 1)
            self.assertEqual(Path(report.extracted_sidecars[0]).read_text(encoding="utf-8"),
                             "selected instrumental track")
            staged = Path(report.extracted_files[0])
            digest = hashlib.sha256(staged.read_bytes()).hexdigest()
            provenance = AssetProvenance(
                "suspense-01", "user_provided", "user-selected ZIP",
                "user-provided track with verified permission",
                content_sha256=digest,
            )
            library = BgmLibrary()
            asset = register_track(
                library, staged, asset_id="suspense-01", title="Suspense atmosphere",
                mood="suspense", style="ambient", tags=("mystery",),
                provenance=provenance, rights_verified=True,
                instrumentation=("strings", "pad"),
            )
            self.assertEqual(asset.instrumental_review.status, "pending")
            approved = InstrumentalReview(
                "approved", "Listened: instrumental only, no vocals, lyrics, speech or SFX.",
                False, False, False, False,
            )
            library.record_review(asset.asset_id, approved)
            brief = MusicBrief(
                "cue-01", "scene-01", 0, 1500, "suspense", "ambient",
                True, instrumentation=("strings", "pad"), loop_intent=True,
            )
            placement = library.place(brief, 2000)
            artifacts = build_handoff_artifacts(
                library, [placement], None, root / "handoff",
                processing_by_cue={"cue-01": {"fade_in_ms": 100,
                                                "fade_out_ms": 100, "gain_db": -3.0}},
            )
            self.assertEqual(len(artifacts), 1)
            artifact = artifacts[0]
            self.assertEqual(artifact.source_codec_name, "pcm")
            self.assertEqual(artifact.source_container_format, "wav")
            self.assertEqual(artifact.source_sample_rate_hz, 24000)
            self.assertEqual(artifact.source_channels, 2)
            self.assertGreater(artifact.source_size_bytes, 44)
            self.assertEqual(artifact.trim_start_ms, 0)
            self.assertIsNone(artifact.trim_end_ms)
            self.assertEqual(artifact.fade_in_ms, 100)
            self.assertEqual(artifact.fade_out_ms, 100)
            self.assertEqual(artifact.gain_db, -3.0)
            self.assertTrue(artifact.looped)
            manifest = build_manifest(library, [placement], "request-01", 2000)
            self.assertTrue(manifest["production_ready"])
            self.assertEqual(
                manifest["placements"][0]["asset"]["instrumental_review"]["reviewer_note"],
                approved.reviewer_note,
            )
            with wave.open(str(artifact.path), "rb") as audio:
                self.assertEqual(audio.getframerate(), 24000)
                self.assertEqual(audio.getnchannels(), 2)
                self.assertEqual(audio.getnframes(), 36000)
            self.assertEqual(original.read_bytes(), original_bytes)


if __name__ == "__main__":
    unittest.main()
