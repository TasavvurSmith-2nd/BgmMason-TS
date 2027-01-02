# BgmMason-TS — Locked Original Architecture

## Status and governing rules

This document is synchronized with the locked scope in README. Candidate repositories and tools listed there are **REFERENCE ONLY**. Their code, models, weights, packages, APIs, adapters, and assets must not be integrated, depended on, forked, vendored, copied, or shipped.

1. Study candidate methods only as inspiration for original design.
2. Do not integrate any candidate or candidate-derived implementation.
3. All audio rendering and inference must execute locally on CPU, including on GitHub Actions runners; no GPU requirement or hosted inference/API. Keep it lightweight, reproducible, Android-phone compatible and GitHub Actions-friendly.
4. Raise material blockers and decisions to the user; do not silently change locked requirements.
5. Report evidence-based progress per repository and overall. Percentages represent verified milestones, not time estimates.

The current phase-1-foundation implementation includes an original standard-library CPU procedural instrumental renderer, a PCM16 WAV technical-QC inspector, and a concrete ProceduralBgmEngineAdapter that validates BgmRequest values before producing BgmDraft output. GitHub Actions verifies generated WAVs and technical checks; this does not establish finished cinematic music or human listening approval.

## Purpose and ownership

BgmMason generates **instrumental background music only** from Director-approved scene/music briefs. It owns music cue planning, themes/motifs, generation or approved asset acquisition, music-specific QC, stems, and provenance manifests.

- HyperAutomation-TS / Director owns story decisions, scene/music brief approval, and authoritative timeline.
- BgmMason owns instrumental music generation/acquisition, arrangement, transitions, cue QC, and music export.
- SpeechMason owns final mixing, dialogue-aware ducking, and master export.
- SfxMason owns SFX/Foley/ambience.

BgmMason must not generate dialogue, narration, lyrics, singing, vocals, or sound effects.

## Hard output boundary

Every exported cue must be instrumental. Reject or flag any output containing lyrics, singing, vocals, speech, or embedded SFX. A music model's general ability to generate audio does not make every output suitable for this repository.

A simple oscillator-pad renderer is not finished cinematic BGM. Production music must demonstrate intentional musical structure, arrangement, instrumentation, mood fit, transitions, and a listenable result. Lightweight synthesis may be useful for tests, sketches, or suitable textures, but must not be misrepresented as a complete cinematic score.

## Original cue-to-music pipeline

```text
Director-approved MusicBrief + authoritative timeline
        |
        v
Brief / Approval Validator
        |
        v
Mood, Style and Instrumentation Interpreter
        |
        v
Theme Registry + Motif Planner
        |
        v
Composition / Arrangement Planner
  |-- structure, harmony, rhythm, motif
  |-- instrumentation and role layers
  |-- intensity and tempo curve
  |-- duration, transition and loop intent
        |
        v
Generation / Acquisition Planner
  |-- original AI instrumental-generation route where approved
  |-- original symbolic / procedural route where appropriate
  |-- approved external instrumental asset acquisition where appropriate
        |
        v
Instrumental / Rights Validation
        |
        v
Arrangement, Timeline Fit + Stem Preparation
        |
        v
Music QC + Human Listening Review
        |
        v
Cue / Stem Export + Provenance Manifest
        |
        v
SpeechMason handoff
```

## Original module boundaries

| Module | Responsibility | Initial design |
|---|---|---|
| `music_brief` | Validate approved mood, style, duration, constraints, and timeline. | Versioned JSON-compatible contract. |
| `mood_mapper` | Translate dramatic intent into musical parameters. | Project-owned rules for harmony tension, register, density, tempo, and dynamics. |
| `style_registry` | Store project-owned style and instrumentation profiles. | Declarative metadata, independent of candidate assets. |
| `theme_registry` | Track character/location/story theme IDs and revisions. | Versioned theme identity. |
| `motif_planner` | Create and transform motifs while preserving traceability. | Original symbolic representation. |
| `composition_planner` | Plan structure, harmony, rhythm, phrases, and intensity. | Deterministic planning contracts. |
| `generation_router` | Select a suitable approved music-generation/acquisition route. | Replaceable internal boundary; no candidate adapter. |
| `instrumental_guard` | Enforce instrumental-only output. | Metadata checks plus audio review/classification evidence; uncertain cases require human review. |
| `asset_acquisition` | Generate or obtain approved instrumental assets when required. | Repo-owned acquisition path with rights/provenance validation. |
| `arrangement_editor` | Fit, vary, extend, or shorten cues without destructive arbitrary cropping. | Phrase-aware operations and timeline constraints. |
| `transition_engine` | Create intentional endings, scene transitions, and loops. | Phrase/harmony-aware checks. |
| `stem_builder` | Prepare independently controllable music roles where available. | Role metadata and stem validation. |
| `music_qc` | Check duration, clipping, silence, seams, format, and instrumental status. | Deterministic checks plus listening-review state. |
| `music_export` | Export cue/stems, timeline, and provenance manifest. | Documented PCM WAV and versioned JSON. |

## MusicBrief and cue contracts

A Director-approved MusicBrief should retain:
- cue and scene IDs plus approval evidence;
- authoritative start/end or duration constraints;
- mood, style, intensity, and dramatic progression;
- instrumentation and exclusions;
- tempo/rhythm intent where specified;
- theme/motif references and allowed transformations;
- transition, loop, and ending intent;
- any instrumental-only restrictions (always enforced regardless of brief).

A cue result records generation/acquisition route, renderer/model/build identifier where applicable, configuration hash, theme/motif references, measured duration, output hashes, sample properties, stem roles, rights/provenance evidence, instrumental-validation result, technical QC, listening-review state, and warnings.

## Generation, acquisition, and resource policy

BgmMason owns its own asset acquisition mechanism. It may generate instrumental assets through its supported, independently implemented AI route(s) and/or download required assets from approved external sources. No candidate model/API/package is integrated by virtue of being listed in README.

Every acquired or generated asset must record source, creator/provider where applicable, license/permission, attribution requirements, intended-use limits, and integrity hash. Reject assets whose rights or permitted use cannot be established.

Do not store audio assets or model weights in StorageMason-TS. Use temporary, size-bounded caches and clean them after packaging or failed runs. Do not make large model-weight downloads part of ordinary CI.

Prefer CPU-first and bounded-memory processing. If a proposed generation route cannot run on the available Android/GitHub environment, quantify the resource limitation and bring the tradeoff to the user before changing the architecture.

## Audio handoff and SpeechMason boundary

- Export instrumental-only cues and role stems where the chosen route supports them.
- Preserve cue IDs, scene references, timeline placement, duration, transition/loop metadata, and provenance.
- SpeechMason performs final dialogue-aware ducking, final mix, master QC, and master export.
- BgmMason must not independently modify dialogue or SFX stems.

## Build order

1. Lock MusicBrief, approval, timeline, cue, stem, and manifest contracts.
2. Implement deterministic timeline/duration handling and theme/motif identity contracts.
3. Implement mood/style/instrumentation and composition planning.
4. Design and evaluate original instrumental-generation routes; raise material resource/quality tradeoffs before selecting one.
5. Implement approved generation/acquisition and instrumental-only validation.
6. Add arrangement, transitions, loops, stem export, and bounded-memory processing.
7. Add rights/provenance checks, music QC, manifests, and SpeechMason handoff.
8. Conduct human listening review for musicality, mood fit, transitions, and absence of vocals/SFX.

## Acceptance gates

- Only Director-approved music briefs render or acquire music.
- All output is instrumental: no lyrics, singing, vocals, speech, or SFX.
- Cue timing and duration meet approved constraints or return explicit warnings.
- Musical structure, arrangement, motif continuity, and transitions are intentional.
- Simple pads/tones are not labelled as finished cinematic BGM.
- Every external asset has verifiable rights/provenance evidence.
- No audio assets or model weights are stored in StorageMason-TS.
- Temporary cache cleanup is tested.
- CPU CI verifies contracts, deterministic planning, timeline math, export, and manifests.
- Production musical quality requires human listening approval.


## Verified implementation status — 2027-01-02

- `ProceduralBgmEngineAdapter` validates Director-approved BgmRequest contracts, supported styles/instrumentation, WAV-only output and the fixed 24 kHz handoff rate before invoking the renderer.
- The original CPU renderer creates deterministic ambient/orchestral instrumental sketches with layered harmonic string/piano-like timbres, mood-specific four-chord harmonic progressions, articulated upper motifs and controlled envelopes. A recurring `theme_id` reuses deterministic seed material across separate cues, with tests confirming same-theme consistency and distinct-theme variation. It rejects loop intent and unsupported instrumentation.
- The latest Actions preview run #7 generated a 12-second ambient strings WAV. Technical QC passed at 24 kHz mono PCM16, RMS −25.04 dBFS, with no clipped samples.
- `BgmDraft` remains explicitly pending instrumental listening review. The adapter does not bypass the approval gate; only a human-approved InstrumentalReview can create a final BgmArtifact; the approval gate re-hashes actual WAV bytes after QC and rejects post-render modification.
- This remains an arrangement sketch, not finished cinematic music. Musicality, mood fit and instrumental-only content still require human review. The repository-owned `LocalAssetCache` now enforces cache-root containment, aggregate size caps, SHA-256/provenance integrity, provenance-bound safe cleanup and expiry metadata; these lifecycle behaviours are covered by passing CPU CI tests (48 tests passed in the latest run). No audio assets or model weights are stored in StorageMason-TS or ResourceMason-TS.


Latest verified CPU workflow run #53286584969 passed all 48 tests, generated and uploaded a 12-second WAV sketch and manifest, and removed the temporary local audio asset after upload. Mood-specific harmonic progressions remain draft composition work pending human listening review.