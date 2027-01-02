# BgmMason-TS — Library-First Architecture

## Architecture status

The approved Phase 1 direction is a curated instrumental music library plus brief-aware track selection and timeline assembly. Procedural music composition/generation is superseded and is not part of the target architecture.

The procedural renderer, generation adapters, generation-only tests and preview utilities have been retired from phase-1-foundation. The approved-brief contract, provenance model, catalogue/matcher, timeline placement, local audio decoding, non-destructive PCM16 processing, review-gated handoff artifacts and technical WAV QC are implemented with deterministic unit tests. Real user-selected track/licence verification and human instrumental-content approval remain pending.

## Governing boundaries

- HATS / Director owns story/scene decisions, approved MusicBriefs and the authoritative timeline.
- BgmMason owns selected-track ingestion, catalogue, licence/provenance records, music-brief matching, timeline placement and BGM handoff.
- SpeechMason owns final audio mixing, dialogue-aware ducking and master export.
- SfxMason owns sound effects.
- Instrumental background music only: no lyrics, vocals, singing, speech, dialogue or SFX.
- No procedural composition, AI music generation or hosted music-generation service in the approved Phase 1 target.
- The user personally auditions and selects tracks; do not bulk-import every track from an approved source.
- Keep runtime lightweight, local/CPU and Android-practical. Do not store audio assets or model weights in StorageMason-TS.

## Approved candidate sources

The user may personally select tracks from:

1. Free Music Archive (FMA)
2. Kaino
3. Ondrosik

These are candidate sources, not blanket licence approvals. Verify the exact licence and terms for every selected track before admission. Preserve original source URL, creator, exact licence name/version and URL, acquisition date, attribution/notices and use restrictions. Do not assume all tracks on a platform share one licence. Reject unclear, incompatible or non-commercial-only terms unless the user explicitly approves a documented exception. Do not call royalty-free copyright-free.

The user-selected tracks are the primary collection. Do not autonomously bulk-download/import all tracks from these sites.

## Target pipeline

```text
Director-approved MusicBrief + authoritative timeline
        |
        v
Brief / approval contract validation
        |
        v
Curated catalogue query and track suitability ranking
        |
        v
Selected instrumental track(s)
        |
        v
Timeline fit + optional non-destructive processing
        |
        v
Instrumental-content check + technical QC + listening review
        |
        v
Versioned provenance manifest + BGM cue handoff
        |
        v
SpeechMason final mix and dialogue-aware ducking
```

## Target module responsibilities

| Module | Responsibility |
|---|---|
| Music brief contract | Validate approved cue/scene, mood, style, intensity, duration, exclusions and timeline. |
| Track ingestion | Inspect user-provided selected tracks, validate decodability and register eligible tracks. |
| Licence gate | Require exact per-track rights/provenance evidence before catalogue admission. |
| Catalogue/index | Store stable track IDs, creator, mood/style/instrumentation tags, format metadata, hash and review state. |
| Track selector | Rank existing tracks against the approved brief; return no-match/review-needed rather than inventing a score. |
| Instrumental guard | Verify no vocals, lyrics, speech or embedded SFX; uncertain tracks require human review. |
| Timeline resolver | Place selected music against the authoritative timeline with exact start/end/duration constraints. |
| Arrangement/fit | Support non-destructive trim, fade, gain, transition and permitted loop operations; preserve source identity. Do not promise stems if source track does not contain them. |
| Music QC | Check integrity, duration, format, clipping, silence, abrupt cuts, loop seams, speech-masking risk and musical suitability. |
| Manifest/handoff | Export cue/scene/timing, selected track ID, processing, hashes, provenance, licence, instrumental check and review status. |

## Track catalogue record

Every admitted track should have a stable ID and, where available:

- Title, composer/creator, mood, genre/style, instrumentation and scene tags.
- Original filename, format, sample rate, channel count and duration.
- Tempo/BPM and key only when reliably supplied or measured; never invent metadata.
- Original source platform and URL, acquisition date and exact licence name/version and URL.
- Attribution/notice requirements and use restrictions.
- SHA-256 hash, catalogue/schema version, technical QC and instrumental/listening-review status.
- Suitability notes for moods such as suspense, mystery, emotional, calm or transitions.

Original tracks remain immutable. Any trim, conversion, fades, gain changes, looping or other processing creates a separately identified derived asset linked to the original track ID and hash.

## Current implementation note

The local ingestion foundation safely stages WAV/MP3/FLAC/OGG/M4A/AAC members from ZIP archives and preserves licence/provenance sidecars (.txt/.md/.json/.pdf/.html/.htm/.csv/.xml plus extensionless LICENSE/LICENSES/NOTICE/ATTRIBUTION/README/CREDITS/COPYRIGHT) under a separate metadata folder. It rejects path traversal, links, encrypted entries and oversized archives, and reports unsupported files. FFprobe inspects WAV and supported compressed formats; registration records source duration, sample rate, channels, size and SHA-256 without modifying originals. At handoff, local FFmpeg decodes compressed or non-24 kHz sources to 24 kHz PCM16 WAV, then non-destructive cue-length trim/loop processing and technical WAV QC run before an artifact is emitted. Instrumental review always begins pending and its detailed decision is persisted in the catalogue. Pending or rejected tracks are excluded from selection; only an approved instrumental review can pass handoff. Technical metadata cannot establish that a track is instrumental, so human listening review remains mandatory.

## Instrumental and quality gates

- Verify instrumental-only content by listening or a suitable evidence-backed check; filename and platform tags are not proof.
- Reject or flag lyrics, singing, vocals, speech and embedded SFX.
- Review mood fit, musical quality, duration, transitions, abrupt cuts, clipping, silence, unwanted artefacts, loop seams where looping is permitted, and risk of masking dialogue.
- A successful download or technical QC pass is not production approval.

## Processing and resource policy

- Preserve original source tracks and provenance; do not destructively edit originals.
- Use bounded temporary caching, hash verification and safe cleanup.
- Do not store audio assets or model weights in StorageMason-TS.
- Do not bundle or redistribute raw third-party music as a standalone stock pack.
- Ordinary CI must not bulk-download music. Use small deterministic test fixtures or user-approved test assets with clear rights.
- External acquisition is an explicit user-selected ingestion operation, not a hidden network dependency during ordinary tests.

## Migration and acceptance gates

1. Preserve and inspect MusicBrief/timeline contracts, cue identity, QC, manifest, cache integrity and approval foundations.
2. Replace generation-oriented request/adapter boundaries with selected-track ingestion and catalogue/selection contracts.
3. Add per-track licence/provenance validation and immutable source registration.
4. Add deterministic brief-to-track selection and sample-accurate timeline fit.
5. Adapt instrumental verification, processing, QC, manifest and SpeechMason handoff to selected tracks.
6. Replace generation-specific tests and preview workflow steps with library-focused tests and safe fixtures.
7. Verify real user-selected tracks, rights records, mood matching, instrumental content and listening approval before production readiness.

Production readiness requires an approved brief; suitable existing instrumental track; verified licence/provenance; correct cue/scene/timeline identity and duration; valid output/hash; instrumental-only check; QC pass; human listening approval; and compatible SpeechMason handoff.
