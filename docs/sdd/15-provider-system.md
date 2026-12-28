# 15 PROVIDER SYSTEM

- **Status**: Active (FASE 3 spec; registry implemented 2026-12, remainder tracked in IMPLEMENTATION_STATUS)
- **Scope**: Interchangeable providers — registration, discovery, contract validation, capability registry, selection.

## 1. Objective

Add providers without modifying central orchestration logic (NFR-002). Providers declare metadata and are invoked exclusively through typed contracts (INV-2). External plugins are a later evolution with isolation and security policies (master prompt §7); no arbitrary external code runs in the main process.

## 2. Provider descriptor (metadata)

Full metadata set declared by the spec:

- identifier (`provider_id`), version, type/kind, capabilities, configuration, dependencies, runtime requirements, healthcheck, limitations, error policy.

Implemented subset (FASE 3 initial): `provider_id`, `version`, `kind`, `capabilities`, `config`. The remaining fields (dependencies, runtime requirements, healthcheck, limitations, error policy) are registered as FASE 3 extensions in `IMPLEMENTATION_STATUS.md`; they are spec-level until an adapter needs them.

## 3. Kinds and contracts

Each kind maps to a domain contract (`typing.Protocol`, `runtime_checkable`):

| Kind | Contract |
|---|---|
| `audio` | `AudioProviderProtocol` |
| `audio_analyzer` | `AudioAnalyzerProtocol` |
| `avatar` | `AvatarProviderProtocol` |
| `lipsync` | `LipSyncProviderProtocol` |
| `avatar_animation` | `AvatarAnimationProtocol` |
| `ide` | `IDERendererProtocol` |
| `compositor` | `CompositorProtocol` |
| `transition` | `TransitionProtocol` |
| `encoder` | `OutputEncoderProtocol` |

## 4. Components

- **Provider Registry**: registers `(descriptor, instance)`; rejects duplicate ids and unknown kinds.
- **Contract Validator**: verifies the instance structurally conforms to the kind's protocol; explicit `ProviderError` otherwise (INV-8).
- **Discovery / Capability Registry**: `find_by_capability(capability)` returns descriptors whose capabilities include the requested one (base Provider Selector).
- **Provider Executor**: execution happens through protocol-typed call sites; the orchestrator (FASE 5) knows no provider internals.

## 5. Acceptance criteria

- AC-1: Registering a conformant stub makes it retrievable and discoverable by capability (contract tests, doubles only).
- AC-2: A non-conformant instance is rejected with an explicit error at registration.
- AC-3: Unknown kind and duplicate id are rejected explicitly.
- AC-4: No network/credentials/GPU in provider tests.

## 6. Traceability

NFR-002, INV-2, INV-8, master prompt §7. Tests: `tests/test_codestage_providers.py` (new seam: Seams documented in `10-testing.md` §2 as Seam P). Tasks: registry + validator + discovery; EdgeTTS/Remotion adapters (FASE 3, after T8 packaging decision for legacy wiring).