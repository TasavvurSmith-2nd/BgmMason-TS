# BgmMason-TS

## Five governing rules

1. **Original architecture from candidate research:** Study the methods, workflows and tools of every listed reference candidate, then design and implement our own independently written architecture and methods inspired by useful general ideas.
2. **No candidate integration:** Candidates are research references only. Do not integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or runtime adapters. No candidate is an implementation dependency.
3. **Phone and GitHub compatibility:** Keep code and architecture practical for the user's Android-phone workflow and GitHub-based development: lightweight, CPU-first where feasible, minimal setup, reproducible tests and GitHub Actions compatibility. Do not assume desktop GPU access.
4. **Consult on complications:** If a blocker, material trade-off, unclear requirement, licensing/copyright concern or architecture decision arises, pause the affected decision and ask the user. Do not silently expand scope or make a risky assumption.
5. **Verifiable progress reporting:** Report per-repository and overall progress percentages with milestone notes. Percentages must represent completed, verifiable work, identify blockers and pending decisions, and must not be presented as time estimates. Give realistic remaining-time ranges only when evidence supports them.

These rules govern planning, code, tests, dependencies, documentation and future integrations. Candidate lists are preserved as **REFERENCE ONLY**; their presence does not authorize integration.

**Architecture document:** [ARCHITECTURE.md](./ARCHITECTURE.md) is the current original, CPU-first design. It supersedes any older wording below that might imply candidate adapters, model routers, candidate benchmarking for adoption, or direct provider integration. Candidate tables remain preserved as research references only.


**Phase 1 status — 2027-01-01**

BgmMason-TS owns instrumental background music for approved scenes, including mood cues, scene timing, loop hints, provenance and a versioned handoff to AudioMason-TS. Phase 1 permits no lyrics, singing, vocals or speech.

## Locked Phase 1 scope
- Instrumental-only background music.
- Scene-timed cues with mood, duration, intensity and optional loop hint.
- 24 kHz mono PCM16 WAV output for AudioMason compatibility.
- Versioned JSON handoff manifest with cue timing and provenance.
- AudioMason-TS performs final mixing; SFX and voice generation remain separate.

## Current repository state after reset

The implementation files have been cleared. Earlier Phase 1 implementation notes are superseded by this reset. No candidate adapter, model integration or production workflow is currently present. Work restarts from the approved scope and the five governing rules above.

## Generation paths

### Procedural renderer
The oscillator-pad renderer is deterministic and useful for CI, timing and integration tests. It is **not finished cinematic music** and is not production-approved.

### VIBE reference candidate — not an integration
- Apache-2.0 VIBE checkpoint; the separately required SongBloom music VAE is also published under Apache-2.0. Retain all upstream notices and verify the exact files/dependencies used.
- Supports text-conditioned and video-conditioned short-form instrumental BGM generation.
- Approximately 953.5M parameters / 3.51 GB checkpoint; requires an upstream code checkout, VAE and compatible GPU runtime.
- The upstream release describes itself as research-stage. The adapter does not guarantee musical quality or prove that a generated clip contains no unintended vocal material.
- No real inference/listening acceptance has yet been completed. VIBE is not production-approved.

Other candidates were excluded from the active path where licensing, hardware or instrumental-only requirements did not fit Phase 1. Do not reintroduce a candidate without reviewing its exact code, weights and dependency terms.

## Basic API
~~~python
from bgmmason import MusicCueRequest, MusicMood, MusicPackage
from bgmmason import render_package, write_manifest

cue = MusicCueRequest(
    cue_id="suspense-01",
    scene_id="scene-01",
    mood=MusicMood.HORROR,
    start_ms=0,
    duration_ms=12000,
    intensity=0.55,
    instrumental_only=True,
)
package = MusicPackage(scene_id="scene-01", cues=(cue,))
render_package(package, "scene-01-bgm.wav")
write_manifest(package, "scene-01-bgm.wav", "scene-01-bgm.json")
~~~

## Validation
Run the repository test suite with:

~~~bash
python -m pytest
~~~

Core CI does not download model weights or run GPU inference. VIBE is reference material only and must not be integrated or run as a project dependency. Every sample must be listened to for mood fit, musical quality, unwanted vocals/speech, duration, artifacts and clean transitions.

## Handoff contract
The manifest identifies engine BgmMason-TS, schema version 1.0, scene ID, timeline ID, audio path, 24 kHz mono PCM16 WAV format, cue IDs, mood, timing, intensity, loop hints and instrumental-only flags. AudioMason-TS validates the referenced WAV and checks scene/timeline compatibility when combining BGM and SFX.

## Explicit limitations
- No project-generated BGM is production-approved.
- Procedural oscillator output is a test/timing fallback, not a cinematic score.
- VIBE remains reference-only; no GPU inference or integration is part of this project.
- Full leitmotif systems, adaptive orchestration, stem separation, advanced music editing and automated perceptual QC are not claimed as completed Phase 1 features.

## Release and licensing gate
Preserve exact license and NOTICE files for the model, VAE, code and dependencies. Verify commercial-use and attribution conditions before distribution. Check instrumental-only compliance by listening; a prompt or model-card description is not sufficient proof.

**Current branch:** phase-1-foundation. No production BGM quality sign-off has been made.
