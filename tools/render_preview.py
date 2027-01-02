"""Generate a short, explicitly non-production CPU draft and handoff manifest."""
from pathlib import Path
import time

from src.bgmmason_ts.asset_lifecycle import AssetCachePolicy
from src.bgmmason_ts.cache import LocalAssetCache
from src.bgmmason_ts.contracts import AssetProvenance

from src.bgmmason_ts.contracts import MusicBrief
from src.bgmmason_ts.procedural import ProceduralBgmRenderer
from src.bgmmason_ts.manifest import write_bgm_manifest


def main() -> None:
    output_dir = Path("preview-output")
    output = output_dir / "bgm-procedural-sketch.wav"
    brief = MusicBrief(
        "review-cue-01", "review-scene", 0, 12000, "suspense", "ambient",
        True, intensity=0.55, instrumentation=("strings",), loop_intent=False,
    )
    draft = ProceduralBgmRenderer().render_draft(brief, output)
    cache = LocalAssetCache(AssetCachePolicy(output_dir.resolve(), max_bytes=32 * 1024 * 1024, ttl_seconds=86400))
    cached = cache.register(
        "bgm-preview", draft.path,
        AssetProvenance(
            "bgm-preview", "procedural", "original BgmMason-TS CPU procedural renderer",
            "original generated audio; no third-party sample or model assets used",
            content_sha256=draft.sha256,
        ),
        now_epoch=int(time.time()),
    )
    cache.verify(cached, now_epoch=int(time.time()))
    manifest = write_bgm_manifest(brief, draft, output_dir / "bgm-manifest.json")
    print(f"draft={draft.path} duration_ms={draft.duration_ms} sha256={draft.sha256}")
    print(f"technical_qc={draft.qc.passed} status={draft.status}")
    print(f"manifest={manifest}")


if __name__ == "__main__":
    main()
