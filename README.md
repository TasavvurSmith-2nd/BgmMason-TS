# BgmMason-TS

**Phase 1 status — 2027-01-01**

BgmMason-TS owns instrumental background music for approved scenes, including mood cues, scene timing, loop hints, provenance and a versioned handoff to AudioMason-TS. Phase 1 permits no lyrics, singing, vocals or speech.

## Locked Phase 1 scope
- Instrumental-only background music.
- Scene-timed cues with mood, duration, intensity and optional loop hint.
- 24 kHz mono PCM16 WAV output for AudioMason compatibility.
- Versioned JSON handoff manifest with cue timing and provenance.
- AudioMason-TS performs final mixing; SFX and voice generation remain separate.

## Implemented
- Typed music contracts and eight mood presets: peaceful, curious, tense, horror, urgent, magical, triumphant and sad.
- Strict cue timing, intensity, scene identity and instrumental-only validation.
- Deterministic procedural cue and scene-package WAV renderer.
- Empty cue packages are rejected.
- Versioned JSON manifest writer.
- Optional VIBE text-to-music and video-conditioned music adapter, including WAV validation and normalization to 24 kHz mono PCM16.
- Unit tests for contracts, renderer, manifests and candidate adapter behavior.

## Generation paths

### Procedural renderer
The oscillator-pad renderer is deterministic and useful for CI, timing and integration tests. It is **not finished cinematic music** and is not production-approved.

### VIBE candidate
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

Core CI does not download model weights or run GPU inference. VIBE must be evaluated on compatible hardware. Every sample must be listened to for mood fit, musical quality, unwanted vocals/speech, duration, artifacts and clean transitions.

## Handoff contract
The manifest identifies engine BgmMason-TS, schema version 1.0, scene ID, timeline ID, audio path, 24 kHz mono PCM16 WAV format, cue IDs, mood, timing, intensity, loop hints and instrumental-only flags. AudioMason-TS validates the referenced WAV and checks scene/timeline compatibility when combining BGM and SFX.

## Explicit limitations
- No AI-generated BGM is production-approved.
- Procedural oscillator output is a test/timing fallback, not a cinematic score.
- VIBE is a research candidate pending real GPU inference and listening validation.
- Full leitmotif systems, adaptive orchestration, stem separation, advanced music editing and automated perceptual QC are not claimed as completed Phase 1 features.

## Release and licensing gate
Preserve exact license and NOTICE files for the model, VAE, code and dependencies. Verify commercial-use and attribution conditions before distribution. Check instrumental-only compliance by listening; a prompt or model-card description is not sufficient proof.

**Current branch:** phase-1-foundation. No production BGM quality sign-off has been made.
