"""Generate a candidate VIBE instrumental BGM cue using an installed upstream checkout."""
from __future__ import annotations

import argparse
from pathlib import Path

from bgmmason.candidates import VibeBGMAdapter


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-dir", type=Path, required=True)
    parser.add_argument("--checkpoint-dir", type=Path, required=True)
    parser.add_argument("--vae-dir", type=Path, required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--video", type=Path)
    args = parser.parse_args()

    adapter = VibeBGMAdapter(args.repo_dir, args.checkpoint_dir, args.vae_dir)
    result = adapter.generate(args.prompt, args.output, video_path=args.video)
    print(
        f"candidate={result.candidate} sample_rate={result.sample_rate} "
        f"channels={result.channels} duration_seconds={result.duration_seconds:.3f} "
        f"output={result.output_path}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
