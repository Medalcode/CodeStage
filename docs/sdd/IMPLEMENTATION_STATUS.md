# IMPLEMENTATION STATUS — CodeStage platform evolution

Persistent tracking file. Update after every significant work unit. Purpose: resume work after interruption without losing context or repeating completed tasks.

## Current objective

FASE 1 — Core Foundation: domain models, contracts, script ingestion in `src/codestage/` (TDD at Seam C), legacy suite kept green (Seam L).

## Phase state

| Phase | State |
|---|---|
| FASE 0 — Baseline & SDD consolidation | **COMPLETE** (2026-12-28) |
| FASE 1 — Core Foundation | **IN PROGRESS** |
| FASE 2 — Scene & Timeline | Pending |
| FASE 3 — Provider system | Pending |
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

## Pending tasks (executable backlog)

### FASE 1 — Core Foundation (ready to implement, no human decision required)

- [ ] **T1**: Domain models per SDD 03 — `Script`, `Scene`, `NarrationElement`, `AvatarElement`, `IDEElement`, `TerminalElement`, layout positions, element type discriminated union (Pydantic 2). Test at Seam C (red-green).
- [ ] **T2**: Explicit domain errors (`ScriptValidationError`, wrapping Pydantic errors). INV-8.
- [ ] **T3**: Script ingestion use case `codestage.application.scripts.load_script(path) -> Script` — YAML/JSON, strict validation (FR-001). Tests: valid YAML, valid JSON, missing fields, invalid element type, unknown layout position.
- [ ] **T4**: Provider contracts (`contracts.py`): `AudioProviderProtocol`, `AudioAnalyzerProtocol`, `AudioProcessorProtocol`, `AvatarProviderProtocol`, `LipSyncProviderProtocol`, `AvatarAnimationProtocol`, `IDERendererProtocol`, `CompositorProtocol`, `TransitionProtocol`, `OutputEncoderProtocol`. Contract test: stub conformance.
- [ ] **T5**: Package scaffolding + pytest `pythonpath` config; verify legacy suite (13 tests) still green after changes.

### FASE 2 — Scene & Timeline (after FASE 1 exit criteria)

- [ ] Scene Engine: document parsing/validation, schema versioning, reference resolution.
- [ ] Timeline Engine: deterministic frame/timeline computation (FPS, durations, padding, transitions).
- [ ] Adapter: legacy episode YAML → canonical `Script`; Remotion payload contract preserved (`{"script": {...}}`, 7 scenes, `durationInFrames`, `segments`).
- [ ] Regression: all 6 episodes through new path produce identical payload semantics.

### Blocked / requires human decision

- None currently. (Provider selection for Avatar Engine — FASE 6+ — will need capability comparison review; recorded when reached.)

## Decisions taken

- Evolution work on branch `feat/platform-evolution` (dedicated branch per master prompt §17; no force push, no automatic merges, no commits to main).
- Pydantic 2 adopted for domain validation (ADR-0005); declared in requirements/pyproject when FASE 1 lands.
- SDD stubs kept as stubs until their phase is scheduled (no empty documentation).
- TDD seams agreed in `10-testing.md` §2 (Seam L legacy, Seam C core). Assumption recorded: seams are the public use-case boundaries defined in the spec; autonomy mandate covers confirmation per master prompt §16.2.
- Experimental branches untouched (ADR-0004).

## Relevant ADRs

ADR-0001 modular monolith · ADR-0002 legacy preservation · ADR-0003 artifact identity · ADR-0004 branch isolation · ADR-0005 pydantic/src-layout. All in `docs/sdd/adr/`.

## Implemented contracts

| Contract | Status |
|---|---|
| Legacy pipeline public API (`pipeline/__init__.py` exports) | Implemented, tested (Seam L) |
| Remotion props contract `{script: VerticalScript}` | Implemented (remotion-app, tsc-checked) |
| `AudioProviderProtocol` + others (ARCH-001) | Pending — FASE 1 T4 |
| Artifact `IdentityKey` (ARCH-002) | Pending — FASE 4 |
| `ProductionManifest` (ARCH-003) | Pending — FASE 4/5 |

## Tests executed (real results)

| Date | Command | Result |
|---|---|---|
| 2026-12-28 | `python -m pytest tests/ -v` (baseline, before changes) | 13 passed, 0.62s, no warnings |

Limitations: audio synthesis/ffprobe/Remotion render paths untested by design (network/external binaries); remotion-app has no unit tests (tsc only).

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
| FR-001 script ingestion | `01` FR-001, `03` | ADR-0005, `02` §2.1 | T1–T3 | `src/codestage/` (FASE 1) | Seam C tests | pending |
| FR-002 scene sequencing | `01` FR-002 | `02` §2.2 | FASE 2 tasks | pending | pending | pending |
| FR-003 asset orchestration | `01` FR-003 | `02` §2.2 | FASE 5 | pending | pending | pending |
| FR-004 audio generation | `01` FR-004, `02` ARCH-001 | ADR-0003 | T4 contract; FASE 3 adapter | `pipeline/audio.py` (legacy, functional) | partial (`dividir_en_frases`) | baseline 13 passed |
| FR-005 avatar generation | `01` FR-005 | ADR-0004 (LTX branch) | FASE 3/6 | none | none | none |
| FR-006 deterministic code rendering | `01` FR-006 | ADR-0004 (VS Code branch) | FASE 3 | Remotion SqlEditor (visual only) | tsc | manual |
| FR-007 cache management | `01` FR-007, ARCH-002 | ADR-0003 | FASE 4 | partial (audio filename SHA-256 cache) | none | none |
| FR-008 scene composition | `01` FR-008 | `02` §2.3 | FASE 3/5 | Remotion render (legacy path) | manual only | MP4 verified manually historically |
| NFR-001 reproducibility | `01` | ADR-0003 | FASE 4 | none | none | none |
| NFR-002 extensibility | `01` | ARCH-001 | T4, FASE 3 | none | pending | pending |
| NFR-003 domain decoupling | `01` | ADR-0005 | T1 | pending | pending | pending |
| INV-3 legacy preserved | `00` §5 | ADR-0002 | T5 gate | `pipeline/`, `producir.py` | 13 regression tests | baseline green |

## Next executable task

**T1** — domain models (SDD 03) with red-green tests at Seam C. Then T2, T3, T4, T5 in order. After FASE 1 exit criteria, FASE 2 adapter tasks.

## Session log

- 2026-12-28: Phase 0 completed (audit, baseline, inventory, ADRs, roadmap, status file). Branch `feat/platform-evolution` created.