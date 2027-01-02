"""Generate a short, explicitly non-production CPU draft and handoff manifest."""
from pathlib import Path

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
    manifest = write_bgm_manifest(brief, draft, output_dir / "bgm-manifest.json")
    print(f"draft={draft.path} duration_ms={draft.duration_ms} sha256={draft.sha256}")
    print(f"technical_qc={draft.qc.passed} status={draft.status}")
    print(f"manifest={manifest}")


if __name__ == "__main__":
    main()
