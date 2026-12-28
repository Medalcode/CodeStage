# ADR-0003: Artifact identity, hashing and cache strategy

- **Status**: Accepted (2026-12-28)
- **Scope**: Artifact system (FASE 4), engine outputs.

## Context

Engines produce media (audio, video, images, animations, data). Re-rendering generative assets is expensive and AI generation is not deterministic. Caching must prevent waste while remaining traceable.

## Decision

- Every engine output is an `Artifact` managed by CodeStage (type: audio/video/image/animation/data/intermediate/final-render).
- **IdentityKey** incorporates: normalized content of the request, provider id + version, configuration (voice, resolution, …), and hashes of dependency artifacts (e.g., audio artifact hash drives avatar identity). Per ARCH-002.
- **Two distinct identities**: generation identity (what was requested, by whom, with what config) vs content hash (what was actually produced). Never assume deterministic generation.
- Provenance must answer: which request produced the artifact, which provider/version generated it, what inputs it received, what content resulted.
- Storage: local first; `ArtifactStorage` interface abstracted for remote (S3-compatible later).
- Cache handles: integrity verification, invalidation, concurrent access, write failures.
- Every final production emits a `ProductionManifest` (ARCH-003, INV-7).

## Consequences

- Cache hits require exact config match; config changes invalidate deterministically.
- Partial failures leave artifacts in defined states (written/verified/failed), never silent corruption.
- Manifests grow; storage budgeting considered in FASE 9 hardening.