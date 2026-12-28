# 04 AUDIO ENGINE

- **Status**: Active (spec for FASE 1 contracts; EdgeTTS adapter migration in FASE 3)
- **Scope**: Narration audio synthesis, duration measurement, phrase processing.

## 1. Objective

Turn narration text into audio artifacts, with deterministic duration measurement, behind provider contracts so the TTS technology is swappable (NFR-002).

## 2. Contracts (ARCH-001, typing.Protocol)

```python
class AudioProviderProtocol(Protocol):
    def synthesize(self, text: str, voice_id: str, output_dir: Path) -> Artifact: ...
    def supported_voices(self) -> list[str]: ...

class AudioAnalyzerProtocol(Protocol):
    def measure_duration_seconds(self, artifact: Artifact) -> float: ...

class AudioProcessorProtocol(Protocol):
    def split_into_phrases(self, text: str, max_chars: int) -> list[str]: ...
```

- `synthesize` produces an `ArtifactType.AUDIO` artifact; cache/identity handled by the Artifact system (FASE 4, ADR-0003).
- `measure_duration_seconds` is deterministic for the same artifact content.
- `split_into_phrases` keeps the legacy `dividir_en_frases` behavior contract (short phrases respecting punctuation).

## 3. Initial provider

EdgeTTS (legacy `pipeline/audio.py`). Migrates through an adapter in FASE 3; the legacy implementation is NOT removed until adapter compatibility tests pass (ADR-0002, INV-3).

## 4. Acceptance criteria

- AC-1: A new TTS provider can be added without orchestrator changes (stub conformance test).
- AC-2: Duration of the same artifact is stable across calls (analyzer tested with doubles/fixtures, no network).
- AC-3: Unit tests never require internet or credentials (doubles only).

## 5. Traceability

FR-004, NFR-002, INV-1/INV-2. Tasks: T4 (contracts), FASE 3 adapter. Tests: `tests/test_codestage_contracts.py` (contract conformance).