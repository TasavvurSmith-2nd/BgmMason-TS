# BgmMason-TS — Original Architecture v0.1

## Status and design constraints

This is an independently designed, CPU-first composition and rendering architecture. Every repository listed in the README is a **reference candidate only**. No candidate code, model, checkpoint, package, API, adapter or audio asset may be integrated, copied, forked or vendored.

The initial engine is an original symbolic-composition planner plus a lightweight synthesizer. It must not claim that a few oscillator pads constitute finished cinematic scoring. Musical structure, motif identity, rhythm, orchestration, transitions and listening review are required acceptance dimensions.

## Responsibility boundary

HyperAutomation-TS approves the scene/music brief and owns story/timeline authority. BgmMason owns instrumental composition, themes, motifs, cue structure, adaptive score planning, music QC and music export. It does not create dialogue, vocals, lyrics or SFX. AudioMason owns final mixing, dialogue ducking and master export.

## Original composition pipeline

```text
Director-approved MusicBrief
        |
        v
Brief Validator + Timeline Resolver
        |
        v
Mood / Style Interpreter
        |
        v
Theme Registry + Motif Planner
        |
        v
Composition Planner
  |-- tonal center / scale / harmony
  |-- motif contour / rhythm / variation
  |-- phrase and section map
  |-- tempo / intensity curve
  |-- instrumentation plan
        |
        v
Original Symbolic Score
        |
        v
CPU Instrument Synthesizer
  |-- plucked / struck / sustained voices
  |-- pulse / percussion layers
  |-- dynamics / articulation
        |
        v
Arrangement + Transition Engine
        |
        v
Music Analysis + QC
        |
        v
Cue / Stem Export + Manifest
        |
        v
AudioMason handoff
```

## Original modules

| Module | Responsibility | Initial implementation shape |
|---|---|---|
| `music_brief` | Validate approved mood, style, duration, constraints and timeline. | Versioned JSON-compatible contract. |
| `mood_mapper` | Map dramatic intent to transparent musical parameters. | Curated rules for harmony tension, register, density, tempo and dynamics. |
| `style_registry` | Store project-owned instrument palettes and arrangement rules. | Small declarative JSON data; no sample packs. |
| `theme_registry` | Track character/location/story theme IDs and revisions. | Versioned symbolic motifs. |
| `motif_planner` | Create and transform motif contour, rhythm and interval identity. | Original note-event representation and deterministic transformations. |
| `harmony_planner` | Plan tonal center, scale, chord progression and tension/release. | Music-theory rules with explicit constraints. |
| `phrase_planner` | Arrange musical phrases, sections, builds, climax, release and ending. | Bar/beat grid mapped to exact cue duration. |
| `tempo_curve` | Vary pulse and intensity over scene time. | Piecewise curves tied to Director timeline markers. |
| `instrument_planner` | Assign roles such as bass, pulse, motif, pad and accent. | Role-based orchestration independent of a specific soundfont. |
| `instrument_synth` | Render symbolic notes into audio. | Original additive/subtractive/plucked/struck synthesis; no candidate renderer. |
| `arrangement_editor` | Apply approved shortening, extension, variation and density changes. | Phrase-aware operations; no arbitrary destructive crop as the default. |
| `transition_engine` | Create phrase-aware endings, scene transitions and loops. | Harmonic/rhythmic compatibility checks. |
| `music_qc` | Check duration, clipping, silence, seams, loudness and structural metadata. | Signal checks plus explicit listening-review status. |
| `music_export` | Export cue/stems, timeline and provenance manifest. | PCM WAV and versioned JSON. |

## Candidate-inspired research map (reference only)

The README candidates cover generative music workflows, full-length generation, music information retrieval, beat/tonal analysis, audio effects and source-separation workflows. The original architecture may study general ideas such as:
- conditioning a score plan on structured scene instructions;
- planning long-form sections and phrase continuity;
- measuring tempo, beats, onsets and tonal descriptors;
- separating musical roles into independently controllable layers;
- non-destructive effects and processing stages;
- stem-oriented handoff and QC.

These ideas are implemented as project-owned logic. No candidate package, API, model, checkpoint, VAE, encoder, source-separation network or audio data is imported.

## Symbolic score and rendering model

A note event should include cue ID, track role, start tick, duration ticks, pitch, velocity, articulation and optional motif ID. A cue defines tempo map, meter, tonal center, sections, tracks and scene-time anchors. Tick-to-sample conversion must be deterministic and avoid cumulative rounding drift.

Initial instrument voices are synthesized from mathematical primitives rather than copyrighted recordings or downloaded soundfonts. This is lightweight and rights-clearer, but it will not automatically sound like a real orchestra or traditional acoustic instrument. Instrument identity and perceptual quality must be evaluated by listening.

## Duration, loops and stems

- The score planner fits phrase boundaries to the approved duration.
- If duration is musically incompatible with the requested structure, return a warning instead of silently truncating.
- Motif transformations must preserve a traceable identity.
- Export stems by musical role where useful (motif, harmony, pulse, bass, texture); AudioMason controls final dialogue ducking and mastering.
- Visual Only mode emits music only when the Director explicitly enables it; otherwise export silence/no cue.

## Resource and provenance policy

- CPU-first, bounded-memory block rendering; no GPU assumption.
- Avoid heavyweight analysis stacks in the initial core.
- Use project-owned code and parameterized synthesis; no downloaded sample packs in the initial phase.
- Do not store audio assets or model weights in StorageMason-TS.
- Every cue records score version, deterministic seed, tempo/structure, renderer version, output hashes and QC state.

## Build order

1. Lock the MusicBrief, symbolic score, timeline and manifest contracts.
2. Implement deterministic tempo/tick/sample conversion and motif representation.
3. Implement harmony, phrase and intensity planning.
4. Implement a small original instrument-synthesis set and layered renderer.
5. Implement adaptive arrangement, transitions, loops and role stems.
6. Implement analysis/QC, manifests and AudioMason handoff.
7. Conduct listening review for musicality, mood fit, transitions and unintended vocal-like artifacts.

## Acceptance gates

- Cue duration and timing match the approved timeline within declared tolerance.
- Harmony and phrase structure are coherent; cues have intentional beginnings/endings.
- Character/story motifs remain recognizable through approved transformations.
- Tempo and intensity follow the planned dramatic curve.
- No unintended vocals, lyrics or speech.
- No clipping, corrupt output, unexpected silence or obvious loop seam.
- CPU-only tests verify deterministic symbolic plans, rendering and manifests.
- Production musical quality is not approved without human listening review.
