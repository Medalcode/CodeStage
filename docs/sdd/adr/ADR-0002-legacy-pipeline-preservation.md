# ADR-0002: Preserve the legacy SQL-evidence pipeline; migrate via adapters

- **Status**: Accepted (2026-12-28)
- **Scope**: `pipeline/`, `producir.py`, `episodios/`, Remotion payload contract.

## Context

The legacy pipeline is functional, tested (13 green tests) and represents real work. The new Engine architecture (SDD 01–03) specifies a different declarative model. A indiscriminate rewrite would destroy verified functionality and break the six existing episodes and the Remotion composition contract.

## Decision

- Keep observable functionality: YAML episode load/validation, SQL execution, assertion validation, script generation, TTS synthesis, duration measurement, scene sync, Remotion integration, MP4 generation.
- Preserve public interfaces, CLI commands (`producir.py` flags), episode YAML structure, input/output formats and expected results.
- Migrate incrementally: FASE 2 introduces an adapter mapping legacy episodes → canonical `Script` while keeping the Remotion payload `{"script": {...}}` contract and the 7-scene shape unchanged.
- The legacy pipeline is removed only after its responsibilities are covered by the new system AND a verifiable migration path exists.
- Any incompatible change requires: documented motive, ADR, migration strategy, temporary compatibility, updated examples and tests, consumer documentation.

## Consequences

- Two script dialects coexist during migration (legacy episode YAML vs canonical SDD 03 script); the adapter is the bridge.
- Regression tests on all 6 episodes act as the compatibility gate for every engine change.
- Slower consolidation, but zero silent functionality loss (INV-3).