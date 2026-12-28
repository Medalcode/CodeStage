# IMPLEMENTATION STATUS — CodeStage platform evolution

Persistent tracking file. Update after every significant work unit. Purpose: resume work after interruption without losing context or repeating completed tasks.

## Current objective

FASE 3 remainder: EdgeTTS and Remotion adapters (blocked on T8 packaging decision) + provider metadata extensions. Canonical dialect schema versioning/reference resolution is the next independent design task.

## Phase state

| Phase | State |
|---|---|
| FASE 0 — Baseline & SDD consolidation | **COMPLETE** (2026-12-28) |
| FASE 1 — Core Foundation | **COMPLETE** (2026-12-28; exit criteria met: models+contracts+ingestion, Seam C green, Seam L green) |
| FASE 2 — Scene & Timeline | **IN PROGRESS** (T6–T7 done; T8 wiring blocked — see below) |
| FASE 3 — Provider system | **IN PROGRESS** (registry+validator+discovery done; adapters blocked on T8) |
| FASE 4 — Artifact system | Pending |
| FASE 5 — Production Engine | Pending |
| FASE 6 — Platform backend | Pending |
| FASE 7 — AI autonomous production | Pending |
| FASE 8 — Studio | Pending |
| FASE 9 — Hardening & launch | Pending |

## Completed tasks (FASE 0)

- [x] Git inspection: branch `main` clean (only untracked `output/`); evolution branch `feat/platform-evolution` created from `main` @ `5e44c27`.
- [x] SDD read: `01`, `02`, `03` real; `00`, `04`–`13` TODO stubs (documented in `00-overview.md` §3).
- [x] TDD skill read: `.agents/skills/tdd/SKILL.md` — seams, vertical slices, red-green, anti-patterns. Applied to all test work.
- [x] Code audit: `pipeline/`, `producir.py`, `episodios/`, `remotion-app/`, `tests/`, `utils/`, `logger.py`, Docker/env configs.
- [x] Branch inventory: 4 experimental remote branches cataloged (ADR-0004); local `feat/sql-evidence-pipeline` already merged.
- [x] Test baseline executed: `python -m pytest tests/ -v` → **13 passed in 0.62s** (2026-12-28, Python 3.14.6, pytest 9.1.1). Recorded in `10-testing.md` §4.
- [x] Contradictions documented: `14-technical-inventory.md` §4 (7 items).
- [x] Technical inventory + dependency map: `14-technical-inventory.md`.
- [x] Target architecture + ADRs: `adr/ADR-0001`..`ADR-0005`.
- [x] Roadmap with exit criteria: `13-roadmap.md`.
- [x] This status file created.

## Completed tasks (FASE 1 — committed `6d4ba9b`, `45a46ca`)

- [x] **T1**: Domain models per SDD 03 (`Script`, `Scene`, `NarrationElement`, `AvatarElement`, `IDEElement`, `TerminalElement`, `LayoutPosition`, discriminated visual union, Pydantic 2, `extra="forbid"`). 14 tests at Seam C.
- [x] **T2**: Explicit errors (`CodeStageError`, `ScriptValidationError`). INV-8.
- [x] **T3**: `codestage.application.scripts.load_script` — YAML/JSON strict ingestion (FR-001); rejects missing file, unsupported extension, broken YAML/JSON, empty scenes/title/id, unknown element type, unknown layout position, extra fields, empty narration text, missing layout_position.
- [x] **T4**: Engine contracts (`contracts.py`): AudioProvider/AudioAnalyzer/AudioProcessor, AvatarProvider/LipSync/AvatarAnimation, IDERenderer, Compositor, Transition, OutputEncoder — `typing.Protocol` + `runtime_checkable`; minimal `Artifact`/`ArtifactType` domain model. 5 stub-conformance contract tests. Engine specs written first: `04`, `05`, `06`, `09`.
- [x] **T5**: Package scaffolding (`src/codestage/`), pytest `pythonpath = ["src", "."]`, pydantic declared in requirements.txt; legacy suite (13 tests) green after all changes.

## Completed tasks (FASE 2 partial — committed `2a977c3`)

- [x] **T6**: Timeline Engine (`engines/timeline.py`): deterministic pure frame computation (`compute_segment_frames`, `compute_scene_timing`, `build_timeline`), constants documented (fps 30, min 15 frames, padding 8/18, empty scene 90). 6 tests with hand-computed literals (independent source of truth), determinism check.
- [x] **T7**: Scene Engine legacy dialect validation (`engines/scene.py`): strict Pydantic schema v1 of the Remotion payload `{"script": {...}}` (hook/sql_editor/result_table/outro discriminated union, camelCase aliases, post-sync `segments`/`durationInFrames` optional). `LegacyPayloadError` explicit. Compatibility gate: all 6 legacy episodes validate (7 tests).

## Completed tasks (FASE 3 partial — committed `ae83410` + this session)

- [x] **T9**: Provider system spec (`docs/sdd/15-provider-system.md`) written before implementation (SDD cycle).
- [x] **T10**: Provider Registry (`providers/registry.py`): `ProviderDescriptor` (id/version/kind/capabilities/config), `ContractValidator` (structural conformance vs kind→protocol mapping, explicit `ProviderError`), `ProviderRegistry` (register/get/descriptor/find_by_capability/registered_ids; duplicate-id and unknown-kind rejection). 7 contract tests at new Seam P (registered in `10-testing.md` §2).
- [x] **T11**: EdgeTTS adapter (`providers/edge_tts.py`) conforming to `AudioProviderProtocol` + `AudioAnalyzerProtocol`; cache by voice+text identity (legacy convention), `content_hash` of produced file (ADR-0003 distinction); injectable `TTSSynthesizer`/`DurationProbe` doubles; registry kind `audio_analyzer` added. 7 tests at Seam A (registered in `10-testing.md` §2) with precomputed literal hashes. Legacy CLI re-verified after changes: `python producir.py episodios/join-infla-ingresos.yaml --solo-guion` → exit 0, values correct.

## Pending tasks (executable backlog)

### FASE 2 remainder

- [ ] **T8 (BLOCKED — packaging decision)**: Wire the legacy CLI to the new engines (`pipeline.audio.sincronizar_audio_guion` frame math → `codestage.engines.timeline`; payload validation → `codestage.engines.scene.validate_legacy_payload`) plus an equivalence regression test using a controlled double for `sintetizar_frase` (no network). Blocked reason: `python producir.py` runs from repo root without `src/` on `sys.path`; wiring requires a packaging decision — (a) `pip install -e .`, (b) `sys.path` shim in the CLI entry, or (c) keep engines standalone until FASE 3 adapters land. Material decision reserved; legacy CLI untouched meanwhile (ADR-0002).
- [ ] Schema versioning + reference resolution for the canonical dialect (Scene Engine extension).
- [ ] Timeline engine consumption by the Production Engine (FASE 5).

### FASE 3 — Provider system (registry + EdgeTTS adapter done; remainder)

- [x] Registry, Contract Validator, capability discovery, base selector (T10).
- [x] EdgeTTS adapter conforming to audio contracts with doubles (T11).
- [ ] Provider metadata extensions: dependencies, runtime requirements, healthcheck, limitations, error policy (spec-level in `15-provider-system.md`; implement when an adapter needs them).
- [ ] Remotion adapter conforming to `CompositorProtocol`/`OutputEncoderProtocol` — **contract gap discovered**: `CompositorProtocol.compose(script: Script)` takes the canonical dialect, but the actual Remotion implementation consumes the legacy payload `{"script": {...}}`. Resolution required before implementing: revise `09-compositor.md` (explicit legacy-dialect method or payload union) — conservative path documented here; do not advance on contradictory contracts.
- [ ] Full edge-tts voice catalog discovery (`supported_voices` currently declares configured voice only; full catalog needs network — runtime concern, not test).
- Note: adapter implementation does NOT depend on T8; only legacy CLI wiring does.

### Blocked / requires human decision

- **T8 packaging decision** (see above): install package vs sys.path shim vs defer. Legacy CLI stays functional either way; no regression risk while deferred.
- Provider selection for Avatar/IDE/Compositor (FASE 3/6): capability comparison review reserved when reached.

## Decisions taken

- Evolution work on branch `feat/platform-evolution` (dedicated branch per master prompt §17; no force push, no automatic merges, no commits to main).
- Pydantic 2 adopted for domain validation (ADR-0005); declared in requirements/pyproject when FASE 1 lands.
- SDD stubs kept as stubs until their phase is scheduled; engine specs `04/05/06/09` written before their contracts (SDD cycle: specification before implementation).
- TDD seams agreed in `10-testing.md` §2 (Seam L legacy, Seam C core). Assumption recorded: seams are the public use-case boundaries defined in the spec; autonomy mandate covers confirmation per master prompt §16.2.
- Experimental branches untouched (ADR-0004).
- **Script dialects kept separate** (conservative assumption, recorded): legacy Remotion dialect (`legacy-remotion` v1, validated by `engines/scene.py`) vs canonical SDD 03 dialect (`canonical` v1, validated by `load_script`). Forcing legacy episodes into the canonical model would lose SQL-evidence scene types (hook/result_table/outro) — a lossy mapping contradicts ADR-0002; unification is a FASE 5+ design question.
- Transition/Encoder contracts included in FASE 1; `TransitionProtocol` kept minimal (`duration_frames`) because full transitions need the Timeline (FASE 5 consumption).

## Relevant ADRs

ADR-0001 modular monolith · ADR-0002 legacy preservation · ADR-0003 artifact identity · ADR-0004 branch isolation · ADR-0005 pydantic/src-layout. All in `docs/sdd/adr/`.

## Implemented contracts

| Contract | Status |
|---|---|
| Legacy pipeline public API (`pipeline/__init__.py` exports) | Implemented, tested (Seam L) |
| Remotion props contract `{script: VerticalScript}` | Implemented (remotion-app, tsc-checked) |
| Canonical script ingestion `load_script` (FR-001) | Implemented, tested (Seam C) |
| `AudioProviderProtocol`, `AudioAnalyzerProtocol`, `AudioProcessorProtocol` | Implemented (contracts + stub conformance tests) |
| `AvatarProviderProtocol`, `LipSyncProviderProtocol`, `AvatarAnimationProtocol` | Implemented (contracts + stub conformance tests) |
| `IDERendererProtocol` | Implemented (contracts + stub conformance test) |
| `CompositorProtocol`, `TransitionProtocol`, `OutputEncoderProtocol` | Implemented (contracts + stub conformance test) |
| Legacy Remotion payload dialect (schema v1) | Implemented, validated for all 6 episodes |
| Timeline computation (deterministic) | Implemented, tested with literals |
| Artifact `IdentityKey` (ARCH-002) | Pending — FASE 4 (minimal `Artifact` model exists) |
| `ProductionManifest` (ARCH-003) | Pending — FASE 4/5 |

## Tests executed (real results)

| Date | Command | Result |
|---|---|---|
| 2026-12-28 | `python -m pytest tests/ -v` (baseline, before changes) | 13 passed, 0.62s, no warnings |
| 2026-12-28 | `python -m pytest -v` (after T1–T3) | 27 passed, 0.20s (13 legacy + 14 ingestion) |
| 2026-12-28 | `python -m pytest -v` (after T4) | 32 passed, 0.21s (+5 contract conformance) |
| 2026-12-28 | `python -m pytest` (after T6–T7) | 49 passed, 0.26s (+6 timeline, +11 legacy dialect) |
| 2026-12-28 | `python -m pytest -v` (after T9–T10) | 56 passed, 0.27s (+7 provider registry) |
| 2026-12-28 | `python -m pytest -v` (after T11) | 63 passed, 0.29s (+7 EdgeTTS adapter) |
| 2026-12-28 | `python producir.py episodios/join-infla-ingresos.yaml --solo-guion` | exit 0, real=35000/mala=75000/buena=35000 (legacy CLI regression check) |

Limitations: audio synthesis/ffprobe/Remotion render paths untested by design (network/external binaries); remotion-app has no unit tests (tsc only); legacy `sincronizar_audio_guion` frame math still untested (T8 equivalence test pending).

## Technical debt (visible, not hidden)

- `output/` untracked and not gitignored (fix in config alignment commit).
- Legacy dead code on main: `utils/`, `utils.py`, `logger.py`, `Dockerfile`, `docker-compose.yml`, `.env.example` — kept, removal only after migration proof.
- No Python linter/formatter; CI syntax-checks only.
- ffprobe/ffmpeg/Node undeclared in dependency manifests.
- `pipeline/audio.py` synthesis/sync untested.

## Risks

- SQL from YAML executed with process privileges — safe for trusted local episodes; mandatory isolation/limits before external scripts (FASE 6, `12-security.md`).
- Python version drift (local 3.14 vs CI 3.10/3.11) — all new code 3.10-compatible.
- Legacy/new dialect coexistence during migration — adapter + regression tests are the gate.

## Interim security rules (until `12-security.md` is written)

- Never store credentials in the repo; never modify real `.env`; never publish secrets.
- Episode SQL stays in in-memory SQLite (already isolated from filesystem); no file writes from SQL.
- No external plugin code executed in the main process.
- Path inputs validated before use (`cargar_episodio` checks existence; future ingestion must reject traversal outside project roots).

## Traceability (Requirement → Spec → Design → Task → Code → Test → Evidence)

| Req | Spec | Design | Task | Code | Test | Evidence |
|---|---|---|---|---|---|---|
| FR-001 script ingestion | `01` FR-001, `03` | ADR-0005, `02` §2.1 | T1–T3 | `src/codestage/application/scripts.py`, `domain/models.py` | `tests/test_codestage_scripts.py` (14) | 27 passed (2026-12-28) |
| FR-002 scene sequencing | `01` FR-002 | `02` §2.2 | T6–T7 | `src/codestage/engines/timeline.py`, `engines/scene.py` | `tests/test_codestage_timeline.py` (6), `tests/test_codestage_scene_legacy.py` (11) | 49 passed; wiring (T8) pending |
| FR-003 asset orchestration | `01` FR-003 | `02` §2.2 | FASE 5 | pending | pending | pending |
| FR-004 audio generation | `01` FR-004, `02` ARCH-001, `04` | ADR-0003 | T4 contract, T11 adapter; FASE 3 legacy migration | `domain/contracts.py`, `providers/edge_tts.py`; `pipeline/audio.py` (legacy, functional) | contract stubs + 7 adapter tests; legacy partial | 63 passed; legacy migration pending |
| FR-005 avatar generation | `01` FR-005, `05` | ADR-0004 (LTX branch) | T4 contract; FASE 6 selection | `domain/contracts.py` | contract stub | 32 passed; provider pending |
| FR-006 deterministic code rendering | `01` FR-006, `06` | ADR-0004 (VS Code branch) | T4 contract; FASE 3 renderer | `domain/contracts.py`; Remotion SqlEditor (visual, legacy) | contract stub; tsc | manual render history |
| FR-007 cache management | `01` FR-007, ARCH-002, ADR-0003 | ADR-0003 | FASE 4 | partial (audio filename SHA-256 cache, legacy) | none | none |
| FR-008 scene composition | `01` FR-008, `09` | `02` §2.3, ADR-0002 | T4 contracts; FASE 3/5 | `domain/contracts.py`; Remotion render (legacy path) | contract stub | MP4 verified manually historically |
| NFR-001 reproducibility | `01` | ADR-0003 | FASE 4 | timeline determinism (T6) | determinism test | 49 passed |
| NFR-002 extensibility | `01` | ARCH-001, `15-provider-system` | T4, T9–T10 | `domain/contracts.py`, `providers/registry.py` | stub conformance + registry tests | 56 passed |
| NFR-003 domain decoupling | `01` | ADR-0005 | T1 | domain imports only pydantic/stdlib | — | verified by import audit |
| INV-3 legacy preserved | `00` §5 | ADR-0002 | T5/T7 gate | `pipeline/`, `producir.py` untouched | 13 regression + 6 dialect compatibility | 49 passed |

## Next executable task

1. Resolve the `09-compositor.md` contract gap (legacy payload vs canonical Script) — spec revision, conservative path: add an explicit legacy-dialect composition method.
2. Then Remotion adapter (`providers/remotion.py`) with injected render-runner double.
3. Then T8 packaging decision (reserved) unlocks legacy CLI wiring (timeline math + payload validation into `producir.py`/`pipeline.audio`).

## Session log

- 2026-12-28: Phase 0 completed (audit, baseline, inventory, ADRs, roadmap, status file). Branch `feat/platform-evolution` created.
- 2026-12-28: FASE 1 completed (T1–T5): domain models, errors, ingestion, contracts, minimal artifacts; 32 tests green; commits `6d4ba9b`, `45a46ca`.
- 2026-12-28: FASE 2 partial (T6–T7): timeline engine + legacy dialect validation; 49 tests green; commit `2a977c3`. T8 blocked on packaging decision.
- 2026-12-28: FASE 3 partial (T9–T11): provider spec + registry/validator/discovery + EdgeTTS adapter; 63 tests green; commits `ae83410` + adapter commit. Legacy CLI regression-verified.