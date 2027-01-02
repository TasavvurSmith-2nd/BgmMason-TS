import unittest
from pathlib import Path

from src.bgmmason_ts.contracts import AssetProvenance, InstrumentalReview, MusicBrief
from src.bgmmason_ts.engine import (
    BgmRequest, BgmCapabilities, BgmArtifact,
    validate_bgm_request, validate_bgm_artifact,
)


class BgmEngineValidationTests(unittest.TestCase):
    def setUp(self):
        self.capabilities = BgmCapabilities(
            "bgm-demo", frozenset({"ambient", "orchestral"}),
            True, True, True, True, True,
        )
        self.brief = MusicBrief(
            "cue-1", "scene-1", 0, 12000, "suspense", "ambient", True,
            intensity=0.7, instrumentation=("strings",), loop_intent=True,
        )
        self.request = BgmRequest(self.brief)
        self.review = InstrumentalReview(
            "approved", "Listened end-to-end; instrumental only.",
            False, False, False, False,
        )
        self.provenance = AssetProvenance("asset-1", "procedural", "cpu renderer",
                                          "original procedural music", content_sha256="0" * 64)

    def test_request_requires_instrumental_only_guarantee(self):
        caps = BgmCapabilities("bgm-demo", frozenset({"ambient"}), True, True, True)
        with self.assertRaisesRegex(ValueError, "instrumental-only"):
            validate_bgm_request(self.request, caps)

    def test_request_rejects_unsupported_style(self):
        caps = BgmCapabilities("bgm-demo", frozenset({"orchestral"}), True, True, True, True, True)
        with self.assertRaisesRegex(ValueError, "style"):
            validate_bgm_request(self.request, caps)

    def test_request_rejects_unavailable_looping(self):
        caps = BgmCapabilities("bgm-demo", frozenset({"ambient"}), True, False, True, True, True)
        with self.assertRaisesRegex(ValueError, "loop"):
            validate_bgm_request(self.request, caps)

    def test_artifact_must_match_cue_and_duration(self):
        artifact = BgmArtifact(Path("music.wav"), "different-cue", "scene-1", 0, "suspense", "ambient", None,
                               "bgm-demo", 12000, 48000, self.review, self.provenance)
        with self.assertRaisesRegex(ValueError, "cue_id"):
            validate_bgm_artifact(self.request, artifact, self.capabilities)
        wrong_duration = BgmArtifact(Path("music.wav"), "cue-1", "scene-1", 0, "suspense", "ambient", None,
                                     "bgm-demo", 11000, 48000, self.review, self.provenance)
        with self.assertRaisesRegex(ValueError, "duration"):
            validate_bgm_artifact(self.request, wrong_duration, self.capabilities)

    def test_artifact_must_match_scene_timeline_mood_style_and_theme(self):
        wrong_start = BgmArtifact(
            Path("music.wav"), "cue-1", "scene-1", 500, "suspense", "ambient",
            None, "bgm-demo", 12000, 24000, self.review, self.provenance,
        )
        with self.assertRaisesRegex(ValueError, "scene/timeline/theme"):
            validate_bgm_artifact(self.request, wrong_start, self.capabilities)
        wrong_theme = BgmArtifact(
            Path("music.wav"), "cue-1", "scene-1", 0, "suspense", "ambient",
            "different-theme", "bgm-demo", 12000, 24000, self.review, self.provenance,
        )
        with self.assertRaisesRegex(ValueError, "scene/timeline/theme"):
            validate_bgm_artifact(self.request, wrong_theme, self.capabilities)

    def test_valid_reviewed_artifact_passes(self):
        artifact = BgmArtifact(Path("music.wav"), "cue-1", "scene-1", 0, "suspense", "ambient", None,
                               "bgm-demo", 12000, 24000, self.review, self.provenance)
        validate_bgm_request(self.request, self.capabilities)
        validate_bgm_artifact(self.request, artifact, self.capabilities)


if __name__ == "__main__":
    unittest.main()
