# BgmMason-TS

> **Phase 1 authority (2027-01-01):** Active scope is instrumental-only, scene-timed background music with no lyrics, singing, vocals, or speech; validated 24 kHz mono PCM16 WAV output; provenance manifests; and handoff to AudioMason-TS. The deterministic oscillator-pad renderer is a CI/timeline fallback, not finished cinematic music. VIBE is the retained Apache-2.0 GPU research candidate (with its separately licensed Apache-2.0 SongBloom VAE dependency); it is not production-approved and has not passed real inference/listening or instrumental-only validation. Stable Audio, ACE-Step, MusicGen, Magenta RealTime, and HeartMuLa are excluded from the active integration path for licensing, hardware, or scope mismatch. Historical candidate notes below are reference only unless explicitly re-approved.


**BgmMason-TS is a modular AI music composition and cinematic background-score engine, designed by TasavvurSmith with ChatGPT as AI development partner.**

## 1. Purpose

BgmMason-TS creates story-aware instrumental background music (BGM) for films, short videos, documentaries, educational content, promos and other creative formats. It is not merely a text-to-music wrapper: it plans musical identity, generates and edits compositions, adapts scores to scene progression, validates output and hands approved music assets to AudioMason-TS.

The engine must remain provider-independent. Research repositories are candidates, not mandatory dependencies or approved production integrations.

### Scope boundaries

- **BgmMason-TS:** instrumental composition, themes, leitmotifs, scoring, music editing, music stems and music QC.
- **SfxMason-TS:** Foley, sound effects, environmental sound and cinematic effects.
- **AudioMason-TS:** voice production, dialogue/vocalization handling, final audio assembly, mixing and master export.
- **HyperAutomation-TS Director:** immutable story authority, scene plan, audio mode, music brief, approvals, timeline authority and cross-engine orchestration.
- Songs, lyrics, singing voices and dialogue are outside the initial BgmMason scope.

## 2. Core requirements

| # | Requirement | Expected capability |
|---:|---|---|
| 1 | Scene understanding | Interpret scene mood, emotion, tension, energy, genre and dramatic importance. |
| 2 | Music direction | Produce a scene-specific brief covering style, instrumentation, tempo, intensity and intended emotional effect. |
| 3 | AI music generation | Generate instrumental music from structured prompts and musical instructions. |
| 4 | Cinematic composition | Support emotional, suspense, horror, action, fantasy, documentary, educational and promotional scoring. |
| 5 | Character themes | Create distinguishable musical identities for important characters. |
| 6 | Leitmotifs | Reintroduce and transform recurring character, location or story themes. |
| 7 | Adaptive scoring | Evolve music with dramatic progression instead of using one static cue throughout a scene. |
| 8 | Instrumentation | Select and combine orchestral, acoustic, electronic and culturally appropriate instruments. |
| 9 | Music transitions | Create coherent transitions between scenes, moods, keys, tempos and arrangements. |
| 10 | Loop generation | Produce seamless or musically natural loops for scenes requiring continuous ambience. |
| 11 | Duration control | Fit, extend, shorten or restructure cues to match approved scene durations. |
| 12 | Music editing | Support continuation, variation, regeneration, remixing and arrangement changes. |
| 13 | Music analysis | Detect tempo/BPM, beats, key/tonality, onsets, sections and useful structural features. |
| 14 | Stem support | Generate or prepare separate musical layers where the selected model supports them; optionally evaluate source separation. |
| 15 | Audio QC | Check clipping, loudness, silence, artifacts, abrupt endings, loop seams and continuity. |
| 16 | Licensing and provenance | Preserve model, version, prompt, seed, source, license and attribution metadata. |
| 17 | Audio integration | Deliver approved music assets, stems and timing metadata to AudioMason-TS. |

## 3. Music design capabilities

### 3.1 Character and story musical identity

- Character themes should be recognizable and reusable across scenes.
- A leitmotif may change instrumentation, tempo, harmony, register, rhythm or intensity while retaining its identity.
- Location, faction, object or central-story themes may be introduced when approved by the Director.
- Theme continuity must be tracked across a project; unrelated scenes should not accidentally receive conflicting identities.

### 3.2 Adaptive emotional scoring

The score should follow the dramatic arc: introduction, development, tension/build-up, reveal, climax, release and resolution. These are planning patterns, not mandatory templates.

The engine should support:
- Gradual intensity changes and controlled crescendos.
- Emotional pivots and contrasting musical sections.
- Deliberate silence or no-BGM intervals.
- Scene-to-scene continuity and intentional contrast.
- Visual-beat accents when timing evidence is available from the Director/video pipeline.

### 3.3 Instrumentation and cultural context

Instrumentation should follow the story setting, period, culture, art direction and emotional intent. Avoid defaulting every project to generic orchestral music. The engine should support orchestral, acoustic, electronic, hybrid and traditional instrument palettes, subject to model capability and rights review.

### 3.4 Duration and loop intelligence

- Match the Director-approved timeline.
- Prefer musical endings and phrase-aware edits over arbitrary truncation.
- Detect and validate loop seams.
- Support extension/continuation where available.
- Report when a requested duration cannot be achieved without compromising quality.

### 3.5 Dialogue-aware handoff

BgmMason may provide intended density, frequency occupancy, intensity and ducking suggestions as metadata. AudioMason remains responsible for dialogue-aware gain changes, ducking, final EQ, mixing and mastering.

## 4. Proposed logical components

These are logical responsibilities; they do not require one repository or process per component.

| # | Component | Responsibility |
|---:|---|---|
| 1 | `scene-mood-interpreter` | Interpret approved scene emotion, tension, energy and atmosphere. |
| 2 | `music-director` | Convert the scene brief into a structured musical direction. |
| 3 | `music-style-registry` | Maintain genre, instrumentation, cultural palette and project-specific style rules. |
| 4 | `theme-manager` | Track character, location and story themes across scenes. |
| 5 | `leitmotif-engine` | Reuse and transform motifs while preserving recognizable identity. |
| 6 | `composition-planner` | Plan sections, phrase structure, build-up, climax, release and ending. |
| 7 | `ai-music-router` | Select a suitable generation backend based on task, constraints and validated capability. |
| 8 | `music-generation-adapters` | Expose provider-independent generation, continuation and editing interfaces. |
| 9 | `instrumentation-engine` | Plan instruments, layers, orchestration and musical texture. |
| 10 | `adaptive-score-engine` | Evolve score intensity and arrangement with approved dramatic progression. |
| 11 | `music-editor` | Handle extension, shortening, variation, regeneration and arrangement edits. |
| 12 | `loop-transition-engine` | Create and validate loops, phrase-aware cuts and scene transitions. |
| 13 | `music-analysis` | Analyze tempo, beats, key/tonality, onsets and musical sections. |
| 14 | `music-qc` | Validate technical quality, continuity, loudness and artifacts. |
| 15 | `music-export` | Package final cues, optional stems, manifests and AudioMason handoff metadata. |

## 5. Candidate repositories and research map

**Research only:** the projects below are candidates to inspect and benchmark. No candidate is an approved runtime dependency. Repository code licenses do not automatically grant rights to model weights, training data, generated outputs or third-party assets. Verify each applicable license and terms before adoption or commercial use.

### 5.1 AI music generation

| Candidate | Repository | Research value | Initial priority |
|---|---|---|---|
| ACE-Step | https://github.com/ace-step/ACE-Step | Music generation and editing/continuation workflows; benchmark instrumental quality and controllability. | Highest |
| AudioCraft / MusicGen | https://github.com/facebookresearch/audiocraft | Text- and melody-conditioned music generation; useful reference for conditioning and generation adapters. | High |
| Stable Audio Tools | https://github.com/Stability-AI/stable-audio-tools | Conditional audio-generation infrastructure and alternate generation backend. | High |
| DiffRhythm | https://github.com/ASLP-lab/DiffRhythm | Full-length music generation research; evaluate instrumental suitability and model requirements. | Medium |
| YuE | https://github.com/multimodal-art-projection/YuE | Long-form music generation research; primarily song-oriented, so not a core instrumental BGM dependency. | Exploratory |

### 5.2 Music analysis and intelligence

| Candidate | Repository | Research value |
|---|---|---|
| Essentia | https://github.com/MTG/essentia | Music information retrieval, rhythm, tonal and spectral descriptors. |
| Librosa | https://github.com/librosa/librosa | Audio analysis, beat/onset tracking, tempo and signal features. |

### 5.3 Audio processing and stem workflows

| Candidate | Repository | Research value |
|---|---|---|
| Spotify Pedalboard | https://github.com/spotify/pedalboard | Audio effects and processing such as EQ, compression, limiting, reverb and filters. |
| Demucs | https://github.com/facebookresearch/demucs | Music source separation; evaluate optional stem extraction and its limitations. |
| Open-Unmix | https://github.com/sigsep/open-unmix-pytorch | Alternative music source-separation implementation for comparison. |

### 5.4 Candidate evaluation checklist

Before adopting any candidate, verify:
- Repository existence, maintenance activity and compatibility with our runtime.
- Exact code license and obligations, including copyleft implications.
- Model-weight/checkpoint license, commercial-use restrictions and output terms.
- Training-data disclosures and any relevant third-party rights.
- Hardware, memory, inference time and practical generation limits.
- Instrumental quality, prompt adherence, duration control and repeatability.
- Editing/continuation quality, stem support and artifact rate.
- Whether the required feature can be isolated behind a stable adapter.

Initial benchmark focus: ACE-Step and MusicGen for core instrumental generation; Stable Audio Tools as an alternate backend; Essentia and Librosa for complementary analysis; Pedalboard for processing. This is a testing order, not a dependency decision.

## 6. Provider-independent architecture

The engine should expose stable internal contracts rather than allow provider-specific fields to leak into the Director or downstream engines.

Proposed flow:

1. HyperAutomation Director supplies an approved scene/music brief and timeline.
2. Scene Mood Interpreter and Music Director create a structured score plan.
3. Theme Manager and Leitmotif Engine retrieve or define project musical identities.
4. Composition Planner defines cue structure and transitions.
5. AI Music Router selects a validated generation adapter.
6. Music Editor and Adaptive Score Engine refine the result to fit the scene.
7. Music Analysis and Music QC inspect the cue and its timing.
8. Music Export packages approved cues, optional stems and metadata.
9. AudioMason receives the handoff for final mix and master.

### Suggested music brief fields

- `project_id`, `story_id`, `scene_id`, `cue_id`
- `director_approval_id`
- `scene_start`, `scene_end`, `duration_ms`
- `mood`, `emotion`, `tension`, `energy`
- `style`, `instrumentation`, `cultural_context`
- `theme_ids`, `leitmotif_ids`
- `tempo_target`, `key_preference` (optional)
- `structure`, `transition_in`, `transition_out`
- `visual_sync_markers` (optional, when supplied)
- `music_required`, `constraints`, `approval_status`

These are proposed contract fields, not a finalized API schema. HyperAutomation Director remains the authority for approval and timeline values.

## 7. Ownership and handoff boundaries

| System | Owns |
|---|---|
| HyperAutomation-TS | Story/scene authority, audio mode, music brief, approvals, timeline and orchestration. |
| VideoMason-TS | Visual/action timing evidence where available; does not own music composition. |
| BgmMason-TS | Instrumental BGM, themes, leitmotifs, score adaptation, music QC and music stems. |
| SfxMason-TS | Foley, environmental sound and sound effects; does not own BGM. |
| AudioMason-TS | Voice production and final audio assembly, mixing and master export. |

### Audio-mode policy

- **Story Audio:** BGM is produced or sourced only when requested and approved by the Director.
- **Visual Only:** zero narration, dialogue, vocalizations and SFX. BGM is permitted only when explicitly enabled by the Director; otherwise output must contain no music.
- BgmMason must not independently invent story events, change immutable dialogue or override Director approvals.

## 8. Quality and acceptance criteria

A cue is not considered production-ready merely because a model generated an audio file.

- It matches the approved scene brief and emotional intent.
- It fits the scene timeline with a musically acceptable beginning and ending.
- It does not introduce unintended vocals, lyrics or speech.
- Repeated themes remain recognizable where continuity is intended.
- Loops and transitions do not contain obvious clicks, gaps or abrupt musical breaks.
- Technical checks report clipping, silence, loudness and artifact findings.
- Stems and manifests are synchronized and correctly labeled when provided.
- Provenance and license metadata are retained.
- Failed QC returns the cue for correction/regeneration; it is not silently accepted.

## 9. Storage, provenance and export

- Use the existing `StorageMason-TS` and `ResourceMason-TS` infrastructure; do not introduce a new storage backend.
- Check storage quota before generation or import and follow the storage engine's reservation rules.
- Store approved music assets, optional stems, cue manifests and provenance metadata in the project asset system.
- Preserve model/provider name, model version, prompt, seed when available, generation parameters, source URL, license and attribution.
- Never treat an unverified third-party music file as cleared for production.
- Deliver AudioMason a machine-readable cue manifest with asset references, duration, timeline placement, stem labels and relevant mix guidance.

## 10. Development phases

1. **Foundation:** Director contract, music brief schema, project metadata and provenance.
2. **Generation:** benchmark candidates and implement the first provider-independent adapters.
3. **Composition intelligence:** theme registry, character themes, leitmotifs and composition planning.
4. **Adaptive scoring:** scene progression, intensity changes and emotional continuity.
5. **Editing:** duration adaptation, continuation, loops and transitions.
6. **Analysis:** tempo, beat, tonal and structural analysis.
7. **Processing:** optional stems, effects and preparation for downstream mixing.
8. **QC and rights:** acceptance tests, license review and provenance validation.
9. **Integration:** AudioMason handoff and an end-to-end scored-scene proof.

## 11. Current status

**Status: Architecture and research plan. No production implementation or repository dependency is claimed by this document.**

Implementation should begin only after the applicable roadmap priority and scope are confirmed. Candidate selection must be based on reproducible tests, license review and integration fit—not repository popularity alone.


## Phase 1 locked scope (2027-01-01)

This section supersedes the broader research roadmap below for the first production phase.

- BGM is **instrumental only**: no lyrics, singing or vocal samples.
- Create mood-appropriate background music for approved scenes, with scene timing and clean starts/ends.
- Support mood changes, suspense, urgency, peaceful passages and intentional no-music intervals.
- Deliver music assets/stems plus cue timing, provenance and QC metadata to AudioMason-TS.
- Full leitmotif libraries, complex adaptive orchestration, stem separation and advanced composition tools are deferred until a reliable basic instrumental cue path is proven.
- Provider/model selection remains open; research candidates are not integrated dependencies.

The initial code establishes validated instrumental-cue contracts only. It does not yet generate music.


## Executable prototype status

The Phase 1 branch now includes a deterministic instrumental WAV prototype with mood presets and a scene-timeline package renderer. It contains no vocals or lyrics. The current oscillator-pad timbre is a **pipeline prototype, not finished cinematic music**; a higher-quality music backend/composition layer must pass listening tests before production use.


## Instrumental BGM backend evaluation shortlist (not yet integrated)

1. **Magenta RealTime 2** — open-weights live music model steered by text, audio and MIDI. The code is Apache-2.0 and weights CC-BY-4.0. Its documented C++ low-latency engine targets Apple Silicon MacBooks, so compatibility with the intended execution environment must be demonstrated before selection. https://github.com/magenta/magenta-realtime
2. **MusicGen** — generates music from text/audio prompts, but the published facebook/musicgen-large checkpoint is CC-BY-NC-4.0; do not use it for monetized/commercial outputs without a suitable license. https://huggingface.co/facebook/musicgen-large
3. **HeartMuLa** — Apache-2.0 open music model family, but its main model is oriented toward full songs and lyrics/vocals. It is not the default Phase 1 choice for instrumental-only underscore; only reconsider if instrumental-only behavior is reliably demonstrated. https://github.com/HeartMuLa/heartlib

The current oscillator-pad renderer is a deterministic pipeline test fallback, not production music. Backend selection requires instrumental-only validation, no vocal leakage, mood suitability, clean loop/transition behavior, and licensing review.


## Phase 1 implementation clarification

The earlier status paragraph above predates the current branch implementation. The Phase 1 branch now contains music cue/package contracts and a deterministic instrumental PCM WAV prototype renderer. This oscillator-pad output is a pipeline/timing fallback, not production-quality cinematic music. No external music model or production composer backend is integrated.


## Machine-readable Phase 1 handoff

BGM now writes a versioned JSON handoff manifest containing cue IDs, mood, timing, loop hints, instrumental-only enforcement, and WAV format/sample-rate metadata.


## BGM backend feasibility update (2027-01-01)

No production BGM model is approved yet.

- **Magenta RealTime 2 (MRT2):** the code is Apache-2.0 and model weights CC-BY-4.0, so its license is materially more suitable than non-commercial checkpoints. However, the documented inference stack is JAX/MLX plus a C++ MLX engine for Apple Silicon; the prebuilt apps target Apple Silicon MacBooks. The small model is 230M parameters, while base is 2.4B. This is not currently a demonstrated fit for the project's CPU-only GitHub Actions path or Android-only workflow. Keep it as a possible later test on compatible hardware, not an integrated dependency. Sources: https://github.com/magenta/magenta-realtime and https://github.com/magenta/magenta-realtime/blob/main/MODEL-MRT2.md
- **HeartMuLa-oss-3B:** Apache-2.0 code and weights, but its primary model purpose is full-song generation from lyrics/tags with vocals and its local inference path targets NVIDIA CUDA. That does not match Phase 1's instrumental-only BGM requirement or current CPU-only execution assumption. Do not select it unless an instrumental-only mode and practical hardware path are demonstrated. Source: https://github.com/HeartMuLa/heartlib
- **MusicGen large:** do not use for monetized outputs under the published CC-BY-NC-4.0 checkpoint license.

Therefore, the current BGM implementation remains a deterministic timeline/test renderer. Next acceptable route is either a genuinely compatible permissively licensed instrumental model proven on target hardware, or an appropriately licensed instrumental library with complete attribution/provenance. No model will be added just to fill the provider slot.


## CPU-compatible instrumental BGM candidate update (2027-01-01)

### Stable Audio 3.0 Small Music — first candidate for controlled benchmark, not yet integrated

This is a materially better hardware fit than the earlier MRT2/HeartMuLa shortlist:

- Stability AI's official comparison identifies **Stable Audio 3.0 Small Music** as a 433M-parameter open-weight model for music generation up to two minutes, with CPU and consumer-hardware deployment.
- The Stable Audio 3.0 family is described by Stability AI as trained on licensed and Creative Commons material.
- The open-weight Small model is governed by the **Stability AI Community License**, not an unrestricted OSI open-source license. The free Community License covers qualifying creators/organizations below USD $1M annual revenue; above that threshold an Enterprise license is required. Check the current agreement, registration requirements and any other conditions before commercial production.
- The model's output must still pass our instrumental-only gate: no singing, lyrics, vocal samples or speech. Prompting for instrumental output is not itself proof; inspect and listen to every generated cue.
- Its documented maximum output duration is up to two minutes. Longer scene beds would need validated continuation, phrase-aware editing or looping; clean loop points are not guaranteed by generation.
- No adapter or production inference is claimed yet.

Official references:
- Model comparison, model size and CPU deployment: https://stability.ai/guides/stable-audio-3-model-comparison-guide
- Model family and licensed-data statement: https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models
- License and revenue threshold: https://stability.ai/license
- Self-hosted licensing and CPU notes: https://stability.ai/explainers/self-hosted-vs-api-generative-audio-choosing-a-deployment-model
- Loop limitations and practical workflow notes: https://stability.ai/explainers/adaptive-procedural-game-soundtrack-ai-what-it-is-and-where-the-model-fits

**Current decision:** Stable Audio 3.0 Small Music is the first Phase 1 BGM model to benchmark on CPU. It is a candidate, not a selected production dependency. The oscillator-pad renderer remains a timeline/test fallback until generated samples pass listening, instrumental-only, duration and licensing checks.



## Candidate filter and VIBE instrumental model (2027-01-01)

The earlier Stable Audio / Magenta / MusicGen shortlist is superseded for this implementation pass:

- **Stable Audio 3.0 Small Music:** skipped because it uses the Stability AI Community License rather than a straightforward permissive model license.
- **ACE-Step 1.5:** skipped for now. Its model card labels the checkpoint MIT, but the separate weights repository has had an unresolved question about whether the MIT grant explicitly covers the weights. Do not add it until that ambiguity is resolved.
- **Magenta RealTime 2:** skipped from the active pool because its weights use CC-BY-4.0 attribution terms and its documented inference path targets Apple Silicon/MLX rather than our current CPU/Android-oriented workflow.
- **MusicGen:** skipped because published checkpoints use CC-BY-NC-4.0.
- **HeartMuLa:** skipped for Phase 1 because its primary output is full songs with vocals/lyrics; instrumental-only behavior is not established as the default.
- These models are not runtime dependencies and their weights should not be downloaded for this project.

### VIBE — Video Instruction-aligned Background Music Generation

VIBE is the new instrumental BGM candidate retained for evaluation:

- Model checkpoint: `aryanvibhosale/vibe`; Apache-2.0.
- Approximately 953.5M parameters / 3.51 GB checkpoint.
- Generates short-form instrumental background music; the model card explicitly says the output is instrumental and is trained for background-music clips rather than full songs or vocals.
- Supports text-to-music and video-to-music. The video-conditioned entrypoint samples eight frames from the first ten seconds of the input clip.
- Output is 48 kHz stereo; the new adapter normalizes it to the AudioMason contract of 24 kHz mono 16-bit PCM WAV.
- Requires the upstream VIBE code checkout and external SongBloom music VAE. The model card lists the VAE as Apache-2.0 and the VIBE checkpoint as Apache-2.0; the embedded CLIP component is MIT. The CMI reward model mentioned in training is not redistributed or distilled into the released checkpoint.
- The model card labels this a research release and does not recommend production use without further testing. It is a candidate only; do not treat it as production-approved.
- Approx. 3.5 GB model weights and BF16 inference mean this is not an Android/CPU CI candidate. Use a compatible GPU host for the first real generation test.

The new `VibeBGMAdapter` and `scripts/vibe_bgm_candidate.py` support both official inference paths:
- Text-to-music: `scripts/infer_ttm.py`
- Video-to-music: `scripts/infer_v2m.py`

Example text-to-music invocation:

```bash
PYTHONPATH=src python scripts/vibe_bgm_candidate.py \
  --repo-dir ./vibe \
  --checkpoint-dir ./vibe_ckpt \
  --vae-dir ./music_vae_cache \
  --prompt "A restrained instrumental suspense cue, low strings, soft pulse, no vocals" \
  --output ./samples/vibe-suspense.wav
```

The adapter validates the generated WAV, downmixes stereo to mono, resamples to 24 kHz and writes PCM16 for AudioMason mixing. This normalization does not prove that the cue is musically suitable or free of unwanted artifacts; every output still needs listening review and instrumental-only confirmation.

Official references:
- Model card, architecture, output and Apache-2.0 license: https://huggingface.co/aryanvibhosale/vibe
- Upstream inference code: https://github.com/aryanvibhosale/vibe
- External SongBloom VAE license and location: https://huggingface.co/rsxdalv/SongBloom

**Updated decision:** VIBE is the first retained AI BGM candidate for controlled GPU evaluation. The oscillator-pad renderer remains the deterministic CI/timeline fallback. No AI-generated BGM is production-approved until real outputs pass listening, instrumental-only, duration, transition and provenance checks.



---

## Phase 1 authoritative implementation status — 2027-01-01

This section supersedes any broader future-roadmap wording above for the current implementation phase.

### Locked Phase 1 scope

BgmMason-TS generates instrumental background music only. No lyrics, singing, vocals, or speech are permitted. It owns approved scene mood cues, timing, transitions/loops, cue provenance, QC, and its versioned handoff to AudioMason-TS. SFX and voice generation belong to their separate engines.

### Current implementation

- Deterministic procedural instrumental PCM WAV cue renderer with peaceful, curious, tense, horror, urgent, magical, triumphant, and sad mood presets.
- Scene-timeline package rendering and versioned JSON manifest with cue IDs, mood, timing, loop hints, instrumental-only flags, and provenance.
- Optional Apache-2.0 VIBE adapter supports text-to-music and video-conditioned music generation through the upstream inference scripts. It normalizes generated audio to 24 kHz mono PCM16 for AudioMason compatibility.
- Unit tests validate the official command contract, input checks, timeline rendering, and manifest behavior.

### Candidate and quality status

VIBE is the retained AI BGM candidate for controlled GPU evaluation, not a production-approved composer. Its research checkpoint is approximately 953.5M parameters / 3.51 GB and requires an upstream code checkout, SongBloom music VAE, and compatible GPU runtime. Core CI does not download weights or run inference. The procedural oscillator-pad renderer is a deterministic pipeline/timing fallback, not finished cinematic music.

No cue is production-approved until actual generated samples pass listening review for instrumental-only compliance, mood fit, musical quality, clean starts/ends, loops/transitions, artifacts, duration, and provenance/license checks. Passing unit tests verifies software contracts only.
