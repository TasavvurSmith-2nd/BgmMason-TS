"""Optional adapters for permissively licensed BGM research candidates."""
from __future__ import annotations

import math
import subprocess
import sys
import wave
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class GeneratedMusic:
    candidate: str
    output_path: Path
    sample_rate: int
    channels: int
    duration_seconds: float


class VibeBGMAdapter:
    """CLI adapter for the Apache-2.0 VIBE short-form instrumental BGM model.

    The upstream model and VAE are kept outside this repository. Inference
    requires the upstream VIBE checkout, checkpoint directory and SongBloom VAE.
    """

    candidate_id = "vibe-bgm"

    def __init__(
        self,
        repo_dir: str | Path,
        checkpoint_dir: str | Path,
        vae_dir: str | Path,
        *,
        python: str = sys.executable,
        timeout_seconds: int = 3600,
    ) -> None:
        if not isinstance(python, str) or not python.strip():
            raise ValueError("python executable is required")
        if type(timeout_seconds) is not int or timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be a positive integer")
        self.repo_dir = Path(repo_dir).expanduser().resolve()
        self.checkpoint_dir = Path(checkpoint_dir).expanduser().resolve()
        self.vae_dir = Path(vae_dir).expanduser().resolve()
        self.python = python
        self.timeout_seconds = timeout_seconds

    def build_command(
        self,
        prompt: str,
        output_path: str | Path,
        *,
        video_path: str | Path | None = None,
    ) -> list[str]:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("prompt must not be empty")
        output = Path(output_path).expanduser().resolve()
        script = "scripts/infer_v2m.py" if video_path is not None else "scripts/infer_ttm.py"
        argv = [
            self.python,
            str(self.repo_dir / script),
            "--ckpt_dir", str(self.checkpoint_dir),
            "--audiovae_path", str(self.vae_dir),
            "--text", prompt,
        ]
        if video_path is not None:
            argv.extend(["--video_path", str(Path(video_path).expanduser().resolve())])
        argv.extend(["--output", str(output)])
        return argv

    def generate(
        self,
        prompt: str,
        output_path: str | Path,
        *,
        video_path: str | Path | None = None,
    ) -> GeneratedMusic:
        if not self.repo_dir.is_dir():
            raise FileNotFoundError(f"VIBE repository not found: {self.repo_dir}")
        if not self.checkpoint_dir.is_dir():
            raise FileNotFoundError(f"VIBE checkpoint directory not found: {self.checkpoint_dir}")
        if not self.vae_dir.is_dir():
            raise FileNotFoundError(f"VIBE music VAE directory not found: {self.vae_dir}")
        if video_path is not None and not Path(video_path).expanduser().is_file():
            raise FileNotFoundError(f"VIBE input video not found: {video_path}")

        output = Path(output_path).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        if output.exists():
            if not output.is_file():
                raise ValueError(f"Audio output path is not a regular file: {output}")
            output.unlink()
        argv = self.build_command(prompt, output, video_path=video_path)
        subprocess.run(
            argv,
            cwd=self.repo_dir,
            check=True,
            timeout=self.timeout_seconds,
            capture_output=True,
            text=True,
        )
        if not output.is_file() or output.stat().st_size == 0:
            raise RuntimeError("VIBE did not create a non-empty WAV output")

        try:
            import torch
            import torchaudio
        except ImportError as exc:
            raise RuntimeError("VIBE output normalization requires torch and torchaudio") from exc

        waveform, sample_rate = torchaudio.load(str(output))
        if (
            not isinstance(sample_rate, int)
            or isinstance(sample_rate, bool)
            or sample_rate <= 0
            or waveform.ndim != 2
            or waveform.shape[0] <= 0
            or waveform.shape[1] <= 0
            or waveform.numel() == 0
            or not bool(torch.isfinite(waveform).all())
        ):
            raise RuntimeError("VIBE returned an empty, malformed, or non-finite audio tensor")
        waveform = waveform.mean(dim=0, keepdim=True)
        if sample_rate != 24000:
            waveform = torchaudio.functional.resample(waveform, sample_rate, 24000)
            sample_rate = 24000
        waveform = torch.clamp(waveform, -1.0, 1.0)
        torchaudio.save(
            str(output),
            waveform,
            sample_rate,
            encoding="PCM_S",
            bits_per_sample=16,
        )

        with wave.open(str(output), "rb") as wav:
            channels = wav.getnchannels()
            frames = wav.getnframes()
            width = wav.getsampwidth()
            if channels != 1 or width != 2 or wav.getframerate() != 24000 or frames <= 0:
                raise RuntimeError("VIBE output failed AudioMason 24 kHz mono PCM16 normalization")
            return GeneratedMusic(
                self.candidate_id,
                output,
                wav.getframerate(),
                channels,
                frames / wav.getframerate(),
            )
