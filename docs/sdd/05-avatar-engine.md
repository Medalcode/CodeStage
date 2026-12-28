# 05 AVATAR ENGINE

- **Status**: Active (spec for FASE 1 contracts; provider selection in FASE 6)
- **Scope**: Speaking-avatar visual generation and lip-sync.

## 1. Objective

Generate visual representations of the speaker synchronized with narration audio, through provider contracts. No provider is selected by popularity.

## 2. Contracts (ARCH-001, typing.Protocol)

```python
class AvatarProviderProtocol(Protocol):
    def generate_avatar(self, element: AvatarElement, audio_artifact: Artifact) -> Artifact: ...

class LipSyncProviderProtocol(Protocol):
    def sync(self, video_artifact: Artifact, audio_artifact: Artifact) -> Artifact: ...

class AvatarAnimationProtocol(Protocol):
    def animate(self, element: AvatarElement) -> Artifact: ...
```

- Avatar identity is driven by the audio artifact hash plus element content and provider config (ARCH-002, ADR-0003).
- `sync_with_audio: true` elements pair the narration audio with the avatar generation.

## 3. Provider evaluation policy

Compare capabilities, availability, quality, costs, hardware requirements and usage terms — not popularity. Experimental reference: `feature/ltx-ai-avatar-engine` branch (LTX diffusion + Rhubarb lip-sync), isolated per ADR-0004; incorporated only through a verifiable use case passing these contracts. SadTalker/H3 Max remain documented options (SDD 01 FR-005), unimplemented.

## 4. Acceptance criteria

- AC-1: Stub conformance for all three protocols (contract tests, doubles only).
- AC-2: Avatar artifact provenance records audio artifact hash, provider id/version and config (FASE 4).
- AC-3: No GPU/network dependency in unit tests.

## 5. Traceability

FR-005, ARCH-001/ARCH-002, ADR-0003/ADR-0004. Tasks: T4 (contracts), FASE 6 provider selection.