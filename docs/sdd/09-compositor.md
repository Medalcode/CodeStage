# 09 COMPOSITOR

- **Status**: Active (spec for FASE 1 contracts; Remotion remains the initial implementation)
- **Scope**: Assembly of audio/visual artifacts into the final production, transitions and output encoding.

## 1. Objective

Compose scene artifacts into a single deterministic output video, with explicit transitions and output encoding contracts.

## 2. Contracts (typing.Protocol)

```python
class CompositorProtocol(Protocol):
    def compose(self, script: Script) -> Artifact: ...

class TransitionProtocol(Protocol):
    def duration_frames(self, kind: str) -> int: ...

class OutputEncoderProtocol(Protocol):
    def encode(self, artifact: Artifact, output_path: Path, format: str = "mp4") -> Artifact: ...
```

- `compose` consumes the validated `Script` (plus timeline data from FASE 2) and produces the final artifact; it knows no provider internals.
- `duration_frames` is deterministic per transition kind (INV-5); unknown kinds are explicit errors.
- `encode` maps an artifact to an output path/format; final render is `ArtifactType.FINAL_RENDER`.

## 3. Initial implementation

Remotion (`remotion-app/`, composition `CodeStageVertical`, props `{script: VerticalScript}`) stays as the initial compositor through FASE 3. FFmpeg, Manim (`feature/manim-vector-engine`) and the sprite compositor (`feature/python-sprite-compositor`) are incorporated only when they satisfy these contracts with a verifiable use case (ADR-0004).

## 4. Acceptance criteria

- AC-1: Stub conformance for the three protocols.
- AC-2: Final production emits a `ProductionManifest` with artifact provenance (ARCH-003, FASE 4/5).
- AC-3: Legacy Remotion payload contract unchanged during migration (ADR-0002).

## 5. Traceability

FR-008, NFR-001, ARCH-003, INV-3/INV-5. Tasks: T4 (contracts), FASE 3 adapter, FASE 5 orchestration.