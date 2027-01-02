# BgmMason-TS

## Five governing rules
1. Study candidates as research inspiration; design and implement original methods.
2. Candidates are reference-only: never integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or adapters.
3. All audio rendering and inference must execute locally on CPU, including on GitHub Actions runners; no GPU requirement or hosted inference/API. Keep it lightweight, reproducible and Android-practical.
4. Pause and ask the user about material blockers, trade-offs, unclear requirements and licensing concerns.
5. Report verifiable per-repository and overall progress with milestone notes; percentages are not time estimates.

Candidate lists remain preserved as REFERENCE ONLY. ARCHITECTURE.md has been synchronized with this locked README.

## Purpose and ownership
BgmMason-TS generates story-aware **instrumental background music only**. HyperAutomation-TS owns story, scene brief, approvals and authoritative timeline. SpeechMason-TS owns final mixing and master export. SfxMason-TS owns sound effects. BgmMason must not generate lyrics, songs, singing, vocals, speech or SFX.

## Locked Phase 1 scope
- Instrumental BGM only; no lyrics, singing, vocals or spoken material.
- Accept approved scene/music briefs and timeline values.
- Support mood, style, intensity, duration, instrumentation, transitions and optional loop intent.
- Preserve recurring themes/motifs where requested and approved.
- Generate music through an original architecture informed by candidate research, not by integrating candidates.
- Return music assets/stems and a versioned manifest to SpeechMason-TS for final mixing.
- Each repository owns its own asset acquisition mechanism. Do not store audio assets or model weights in StorageMason-TS; use temporary caching/cleanup and rights/provenance checks.

## Generation architecture
Approved MusicBrief → BgmRequest validation → ProceduralBgmEngineAdapter → original CPU instrumental renderer → PCM16 WAV sketch + technical QC → instrumental listening-review gate → approved artifact and manifest handoff.

Core responsibilities: music brief validation, mood/style registry, theme/motif planning, composition and phrase structure, tempo/intensity curves, instrumentation, original music generation, arrangement/transitions, duration/loop handling, QC and export.

A simple oscillator-pad renderer is not finished cinematic BGM. It may support deterministic contract tests, but production readiness requires actual instrumental music output and listening review. Reject or flag any output containing unintended vocals, lyrics or speech.

## Candidate research pool — reference only
Preserve and study VIBE and all other candidates already listed in repository research notes. Candidate methods may inspire independently written ideas; no candidate repository, model, package, API adapter, code or weights may be integrated, forked, vendored or copied. Do not assume a candidate is suitable for CPU/Android or GitHub Actions.

## Output and handoff
- Export instrumental BGM cues, optional stems where supported, and a versioned manifest.
- Include scene/timeline/cue IDs, mood, timing, duration, loop/transition metadata, format, provenance and QC status.
- SpeechMason performs final mixing, dialogue-aware ducking and master export.
- Use bounded memory and temporary caching; clean temporary assets according to retention policy.
- Do not place audio assets or model weights in StorageMason-TS.

## Quality and release gates
Review instrumental-only compliance by listening; prompt text or model descriptions are not proof. Check mood fit, musical quality, duration, transitions, loop seams, clipping, silence, artifacts and manifest integrity. Preserve exact licenses, notices, attribution and generation provenance. A successful render is not production approval.

## Verified repository status
The phase-1-foundation branch contains approved MusicBrief/instrumental-review contracts, an original standard-library CPU renderer, PCM16 WAV technical QC, and a concrete `ProceduralBgmEngineAdapter` that validates `BgmRequest` values before producing a `BgmDraft`. The renderer now uses layered harmonic string/piano-like tones, articulated upper motifs, mood-specific four-chord harmonic progressions and controlled envelopes; a recurring `theme_id` now reuses deterministic musical seed material across separate cues rather than a bare oscillator pad. An earlier 12-second ambient strings preview was mono PCM16 at 24 kHz with technical QC passing (RMS −25.04 dBFS, no clipped samples; Actions run #7 on 2027-01-02). Loop intent and unsupported instrumentation are explicitly rejected. This remains an arrangement sketch, not finished cinematic music; instrumental/naturalness listening review is pending, and only an approved review can create a final `BgmArtifact`. A repository-owned `LocalAssetCache` now registers temporary generated/acquired assets with size limits, SHA-256/provenance checks, expiry metadata and cleanup; cache integrity, aggregate size caps, provenance-bound safe cleanup and expiry tests run in CI; the preview workflow registers the generated WAV in this cache and deletes the temporary audio/cache metadata after the review artifact is uploaded (48 tests passed in the latest run). Temporary preview WAVs and manifests are retained only as one-day Actions artifacts, not in ResourceMason-TS or StorageMason-TS.

**Phase 1 music policy: instrumental BGM only.**

## Preserved candidate research list — reference only

### AI music generation
| Candidate | Research direction |
|---|---|
| [ACE-Step](https://github.com/ace-step/ACE-Step) | Music generation and editing/continuation workflows; evaluate instrumental quality and control. |
| [AudioCraft / MusicGen](https://github.com/facebookresearch/audiocraft) | Text- and melody-conditioned music generation research. |
| [Stable Audio Tools](https://github.com/Stability-AI/stable-audio-tools) | Conditional audio-generation infrastructure research. |
| [DiffRhythm](https://github.com/ASLP-lab/DiffRhythm) | Full-length music generation research; instrumental suitability must be checked. |
| [YuE](https://github.com/multimodal-art-projection/YuE) | Long-form music generation research; song-oriented and not a Phase 1 vocals route. |
| VIBE | Text/video-conditioned short-form instrumental BGM research. |

### Analysis and processing
| Candidate | Research direction |
|---|---|
| [Essentia](https://github.com/MTG/essentia) | Music information retrieval, rhythm, tonal and spectral descriptors. |
| [Librosa](https://github.com/librosa/librosa) | Beat/onset tracking, tempo and audio analysis. |
| [Spotify Pedalboard](https://github.com/spotify/pedalboard) | Audio effects and processing such as EQ, compression, limiting, reverb and filters. |
| [Demucs](https://github.com/facebookresearch/demucs) | Music source separation research. |
| [Open-Unmix](https://github.com/sigsep/open-unmix-pytorch) | Alternative music source-separation research. |

All entries remain research references only. Do not integrate, depend on, fork, vendor, copy or ship candidate code, models, weights, packages or adapters. Check exact licenses, hardware needs, instrumental-only compliance and output quality before considering any independently implemented method.


Latest verified CPU workflow run #53286584969 passed all 48 tests, generated and uploaded a 12-second WAV sketch plus manifest, and removed the temporary local audio asset after upload. Mood-specific harmonic progressions are still sketches pending human musicality review.