"""Generate a short, explicitly non-production CPU draft for human listening review."""
from pathlib import Path

from src.bgmmason_ts.contracts import MusicBrief
from src.bgmmason_ts.procedural import ProceduralBgmRenderer


def main() -> None:
    output = Path("preview-output") / "bgm-procedural-sketch.wav"
    brief = MusicBrief(
        "review-cue-01", "review-scene", 0, 12000, "suspense", "ambient",
        True, intensity=0.55, instrumentation=("strings",), loop_intent=False,
    )
    draft = ProceduralBgmRenderer().render_draft(brief, output)
    print(f"draft={draft.path} duration_ms={draft.duration_ms} sha256={draft.sha256}")
    print(f"technical_qc={draft.qc.passed} status={draft.status}")


if __name__ == "__main__":
    main()
