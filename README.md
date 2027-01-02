# BgmMason-TS

## Purpose and ownership

BgmMason-TS is a curated instrumental background-music library and selection/assembly engine. It does **not** compose or procedurally generate music in the approved Phase 1 direction.

- HyperAutomation-TS (HATS) owns story/scene decisions, approved music briefs and the authoritative timeline.
- BgmMason-TS maintains the curated BGM catalogue, matches approved briefs to suitable tracks, and prepares timed music placements/stems. Selection is deterministic but varies among equal-ranked matches; callers can pass recent asset IDs to avoid immediate repetition.
- SpeechMason-TS owns the shared final audio mix and master export.
- SfxMason-TS owns sound effects.
- BgmMason handles instrumental background music only; it must not add lyrics, vocals, singing, speech, dialogue or SFX.

## New library-first Phase 1 direction

Replace procedural music generation with a curated collection of selected, reusable instrumental tracks. The user will personally listen to and download candidate tracks, then provide only the chosen files. Do not assume every track from an approved source will be used. Selection and suitability matter more than library size.

### Approved candidate sources

The user may select tracks from:

1. [Free Music Archive (FMA)](https://freemusicarchive.org/)
2. [Kaino](https://kaino.kakkoistudio.com/)
3. [Ondrosik](https://ondrosik.com/)

These are candidate sources, not blanket licence approvals. Verify the exact licence and terms for each selected track before admitting it to the library. A free download, a public-domain claim or a royalty-free label alone is not sufficient proof. Preserve the original source URL, creator, exact licence, required attribution/notices and download date. Do not assume every track on a platform has identical terms.

The user-provided, personally selected tracks are the primary collection. Do not autonomously bulk-download or import every track from these websites.

## Library and catalogue

Each admitted track should have a stable asset ID and a catalogue record containing, where available:

- Track title, composer/creator, mood, genre/style, instrumentation and useful scene tags.
- Original filename, file format, sample rate, channel count and duration.
- Tempo/BPM and key only when reliably known or measured; do not invent metadata.
- Original source platform and URL, download date and exact licence name/version and URL.
- Attribution/notice requirements, SHA-256 content hash and catalogue/schema version.
- Technical QC result and instrumental-content/listening-review status.
- Cue suitability notes, such as suspense, mystery, emotional, calm, transition or other supported moods.

Keep original source tracks intact. Any trimming, conversion, fades, gain changes, looping or other processing must produce a clearly identified derived copy and retain a link to the original track and its provenance. Never silently overwrite the source recording.

## Selection and assembly flow

Approved MusicBrief + authoritative timeline
→ brief/request validation
→ catalogue search and track suitability ranking
→ selected instrumental track(s)
→ timeline placement and optional approved processing/transition
→ technical QC and manifest
→ listening-review/approval gate
→ timed BGM handoff to SpeechMason-TS.

Selection should consider mood, style, intensity, instrumentation, duration, scene context and transition needs. Preserve the Director-approved brief and timeline. Do not invent scene intent or claim a track matches a mood without a grounded catalogue tag or review. Reuse tracks intelligently across videos while avoiding monotonous repetition where the catalogue offers alternatives.

## Instrumental-only and quality gates

Every admitted track must be checked for suitability as instrumental background music. Do not rely solely on filename, title or platform tags to prove that a track contains no vocals, lyrics or speech. Listen or use a suitable verification process. Check mood fit, musical quality, abrupt cuts, clipping, silence, unwanted artefacts, loop seams where looping is permitted, and speech-masking risk.

A successful download or technical QC pass is not production approval. Preserve human listening-review status in the catalogue and manifest.

## Provenance, licensing and storage

- Verify each track's exact licence and commercial-use permissions before use.
- Preserve attribution, notices and other conditions where required.
- Reject unclear, incompatible or non-commercial-only terms unless the user explicitly approves a documented exception.
- Do not describe royalty-free as copyright-free.
- Do not bundle or redistribute raw third-party music as a standalone stock pack; comply with the applicable licence.
- Use bounded temporary caching and safe cleanup. Do not place audio assets or model weights in StorageMason-TS.
- Keep the library portable and avoid heavyweight generation models, hosted inference or GPU dependencies.

## Handoff

Return selected BGM cues/stems with cue IDs, scene IDs, timeline placement, duration, mood/style metadata, transition/loop details where supported, processing details, provenance, hashes, QC status and a versioned manifest. SpeechMason-TS validates the handoff, performs dialogue-aware ducking and owns final mixing/master export.

## Migration status

The procedural renderer, generation adapters, generation-only tests and preview utilities have been retired from `phase-1-foundation`. Director intake now yields approved MusicBrief records directly, and provenance contracts accept user-provided or individually approved external library assets. The retained cache and WAV-QC foundations are now integrated into the library-first ingestion, processing and handoff pipeline.

The initial in-memory catalogue, deterministic brief-to-track matching, timeline placement, versioned provenance manifest, bounded ZIP staging, PCM WAV and compressed-audio metadata inspection, and local CPU-only FFmpeg decoding are implemented. Cue handoff builders create non-destructive, cue-length PCM16 WAV derivatives at the shared 24 kHz mixer rate; trim/fade/gain/loop processing, source hashes, temporary-decoder cleanup and technical WAV QC are covered by unit tests. BGM handoff requires verified rights and an approved instrumental-content listening review. `approved_external` records require source URL, creator, licence name/version and URL, download date, attribution and restrictions; non-commercial-only terms are rejected unless the explicit exception flag is approved; `user_provided` is reserved for user-owned/recorded or directly permitted tracks; third-party selections use `approved_external` after individual licence verification. User-provided tracks still require explicit permission evidence. Compressed sources and non-24 kHz WAVs are normalized locally; no cloud service or Python model dependency is used. Real user-selected track/licence verification and human review remain pending, so this repository is not production-ready. Latest verified library-first CI run #53320981881 (run #267) passed 69 tests, including real local FFmpeg/FFprobe MP3/FLAC/OGG/M4A/AAC decode, ZIP sidecar preservation, instrumental-review persistence, the full ZIP-to-handoff pipeline and compressed-FLAC-to-handoff integration.

## Progress and release gates

Do not claim the library architecture is implemented or production-ready until catalogue ingestion, track selection, timeline handoff, licence checks, QC, tests and real-track verification are complete. Report progress only from verifiable work. Human listening approval remains distinct from technical test success.
