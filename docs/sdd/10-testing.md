# 10 TESTING

## 1. Strategy

Tests verify behavior through **public interfaces (seams)**, never implementation internals (`.agents/skills/tdd/SKILL.md` applies to all changes in tests). Work in vertical slices: one test → one minimal implementation → repeat.

Categories:

| Category | Scope | External deps allowed |
|---|---|---|
| Unit | Domain logic, parsing, validation, formatting | None |
| Contract | Protocol conformance of adapters vs `typing.Protocol` | Doubles/fixtures only |
| Integration | Module composition (episode → execution → script payload) | In-memory SQLite only |
| Acceptance | CLI behavior end-to-end without network | In-memory SQLite only |
| Regression | Existing episodes keep producing valid scripts | None |
| End-to-end | Full render (MP4) | ffprobe/ffmpeg/Remotion — run manually or in CI, never in unit tests |

Hard rules:

- Unit/contract/integration/acceptance tests MUST NOT require internet, real credentials or paid services.
- edge-tts synthesis, ffprobe duration measurement and Remotion rendering live behind adapters/seams and are tested with controlled doubles or excluded from the fast suite.
- Expected values come from an independent source of truth (known-good literals from the spec), never recomputed the way the code does.

## 2. Agreed seams

Seams under test (public boundaries):

**Seam L — legacy pipeline (preserved, ADR-0002):**
- `pipeline.cargar_episodio(path) -> Episodio`
- `pipeline.ejecutar_episodio(episodio) -> EjecucionResult`
- `pipeline.validar_aserciones(episodio, ejecucion)`
- `pipeline.generar_guion(episodio, ejecucion) -> dict` (contract: `{"script": {...}}` consumed by Remotion)
- `pipeline.audio.dividir_en_frases(texto, max_chars)`
- `producir.main(argv)` (CLI acceptance)

**Seam C — CodeStage core (new, `src/codestage`):**
- `codestage.application.scripts.load_script(path) -> Script` (YAML/JSON ingestion + strict validation; FR-001)
- Domain model construction through that seam only (models are validated by Pydantic at the boundary).
- Provider protocol conformance: a stub implementing `AudioProviderProtocol` (and later avatar/IDE/compositor protocols) is exercised through protocol-typed call sites.

**Seam A — audio adapter (`codestage.providers.edge_tts`):**
- `EdgeTTSAdapter.synthesize/supported_voices/measure_duration_seconds` with injected doubles (`TTSSynthesizer`, `DurationProbe`); no network, no real ffprobe.
- Expected hashes are precomputed literals (independent source of truth).

**Seam P — provider system (new, `src/codestage.providers`):**
- `ProviderRegistry.register/get/descriptor/find_by_capability/registered_ids`
- `ContractValidator.validate` via registration; explicit `ProviderError` on non-conformance.

Tests written at unconfirmed seams are forbidden; new seams must be added to this section before testing them.

## 3. Tooling

- Runner: `pytest` from repository root. Local baseline: Python 3.14.6, pytest 9.1.1.
- CI (`.github/workflows/ci.yml`): Python 3.10/3.11, installs `requirements.txt` + pytest, runs `py_compile`, `tsc --noEmit` (remotion-app) and `pytest -v --tb=short`.
- Python 3.10 compatibility is mandatory for all new code (`from __future__ import annotations`, no 3.11+ syntax).
- No linter/formatter configured for Python yet (debt: add ruff when touched; CI currently only syntax-checks).

## 4. Baseline evidence (2026-12-28)

Command: `python -m pytest tests/ -v` (repo root, branch `feat/platform-evolution`)

Result: **13 passed in 0.62s**, 0 failed, 0 warnings.

- 7 unit/acceptance tests on the legacy pipeline (execution values, script payload shape, CLI failure modes, missing fields, SQL syntax errors, CLI JSON output, phrase splitting).
- 6 parametrized regression tests: every YAML in `episodios/` passes SQL execution + assertions + 7-scene script generation.

Coverage gaps (registered debt, not hidden):

- `pipeline.audio.sintetizar_frase` / `medir_duracion_segundos` / `sincronizar_audio_guion`: untested (network + ffprobe). Needs adapter seam + doubles.
- Remotion render path (`producir.py` subprocess): untested by design; verified manually only.
- `remotion-app/`: no unit tests, only `tsc --noEmit`.
- Legacy `utils/`, `logger.py`: untested, unused on `main`.

## 5. Evidence recording rule

Every significant change registers: command, result, test count, failures, warnings, limitations — in `IMPLEMENTATION_STATUS.md` §"Pruebas ejecutadas". A test is never claimed as passing unless the command was executed and the result checked.