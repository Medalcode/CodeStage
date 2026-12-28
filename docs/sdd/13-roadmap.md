# 13 ROADMAP

Order follows dependencies. A phase starts only when its specification exists and its predecessor's exit criteria are met. Status is tracked in `IMPLEMENTATION_STATUS.md`.

## FASE 0 — Baseline and SDD consolidation

Goals: full audit, test baseline, branch inventory, code analysis, SDD review, target architecture, ADRs, backlog, acceptance criteria. No pipeline rewrite.

Deliverables:
- Technical audit (`14-technical-inventory.md`)
- Test baseline (13 passed, recorded in `10-testing.md`)
- Branch inventory (experimental branches cataloged, not merged — ADR-0004)
- Target architecture + initial ADRs (`adr/`)
- Implementation backlog (`IMPLEMENTATION_STATUS.md`)
- OpenCode rules (this roadmap + SDD cycle in `00-overview.md`)

Exit criteria: inventory written, baseline executed and recorded, ADRs accepted, backlog decomposed into executable tasks, contradictions documented. **Status: COMPLETE (2026-12-28).**

## FASE 1 — Core Foundation

Implement in `src/codestage/`:
- Domain models (`Script`, `Scene`, audio/visual elements) per `03-scene-engine.md`, Pydantic 2 (ADR-0005).
- Value objects (layout positions, element types).
- Contracts: `AudioProviderProtocol`, avatar/lip-sync/animation protocols, `IDERendererProtocol`, `CompositorProtocol`, `TransitionProtocol`, `OutputEncoderProtocol` per `02-system-architecture.md` ARCH-001.
- Script ingestion use case: `load_script` (YAML/JSON, strict validation) — FR-001.
- Explicit domain errors.

Constraints: domain stays pure (INV-1/NFR-003); compatibility preserved (legacy pipeline untouched).

Exit criteria: models + contracts + ingestion implemented; contract/unit tests green at agreed seams (Seam C); legacy suite (Seam L) still green.

## FASE 2 — Scene and Timeline engines

- Scene Engine: parse/validate declarative documents (YAML/JSON), schema versioning, reference resolution (extends FASE 1 models).
- Timeline Engine: FPS, frames, durations, sync, transitions, overlays, layers, temporal dependencies — deterministic (INV-5).
- **Adapter**: legacy SQL-evidence episodes (`episodios/*.yaml`) → canonical `Script`, preserving the Remotion payload contract (`{"script": {...}}`, 7-scene shape, `durationInFrames`, `segments`).
- Verify all 6 existing episodes still produce valid scripts through the new path.

Exit criteria: every existing episode works through Scene+Timeline engines; legacy CLI output format unchanged or migration documented (ADR required if incompatible).

## FASE 3 — Provider system

- Provider Registry, Discovery, Contract Validator, Capability Registry, Selector, Executor.
- Provider metadata: id, version, type, capabilities, configuration, dependencies, runtime requirements, healthcheck, limitations, error policy.
- Migrate edge-tts (Audio Engine) and Remotion (Compositor) through adapters; existing implementations stay until compatibility tests pass.

Exit criteria: adding a provider requires no orchestrator changes (NFR-002); adapter compatibility tests green with doubles.

## FASE 4 — Artifact system

- `Artifact`, `ArtifactType`, `ArtifactIdentity`, `IdentityKey`, `ArtifactMetadata`, `ArtifactDependency`, `ArtifactManager`, `ArtifactCache`, `ArtifactStorage`, `ProductionManifest`.
- Identity = normalized content hash + provider id/version + config + dependency hashes (ARCH-002); generation identity distinct from content hash (INV-4).
- Local storage first; storage interface abstracted for remote. Cache: integrity, invalidation, concurrency, write failures.

Exit criteria: provenance checkable (which request/provider/version/inputs produced an artifact); cache hit/miss/integrity tests green.

## FASE 5 — Production Engine

- Orchestrator: validation, planning, dependencies, execution, retries, cancellations, progress, errors, results, manifests.
- Explicit states: PENDING, VALIDATING, PLANNING, QUEUED, RUNNING, COMPOSITING, COMPLETED, FAILED, CANCELLED — transitions validated (INV-6).
- Full production from script to final video; orchestrator knows no provider internals.

Exit criteria: end-to-end production executed with manifest; state machine tests green.

## FASE 6 — Platform backend

- FastAPI + PostgreSQL + SQLAlchemy + Alembic + Redis + RQ/Celery + S3-compatible storage — **each justified by concrete requirements before introduction**.
- Organization → Members/Workspaces; Workspace → Projects/ProviderConfigurations; Project → Scripts/Productions/Artifacts; Production → ExecutionPlan/Jobs/Results/Manifest.
- Async productions (no long-open HTTP); org/workspace isolation; API via use cases only.

Exit criteria: API integration tests green; isolation tests green.

## FASE 7 — AI autonomous production

- Agents: Production Planner, Script, Scene Designer, Provider Selector, Execution, Quality Control, Repair.
- Agents use public tools/use cases only; bounded by budget, authorized providers, retries, time, concurrency, permissions; no destructive ops without authorization.

Exit criteria: agent execution with decision log, budgets and limits tested.

## FASE 8 — Studio

- Web UI: projects, scripts, timeline, providers, productions, artifacts, results — built on API/use cases.

## FASE 9 — Hardening and launch

- Security (`12-security.md`), observability, performance (`11-performance.md`), reproducible deploy, examples, full test suite, user/dev guides.

## Cross-cutting rules

- Experimental branches (LTX avatar, Manim vector, sprite compositor, VS Code IDE) are cataloged in `14-technical-inventory.md` and incorporated only when their capability passes an engine contract with a verifiable use case (ADR-0004).
- Security spec (`12-security.md`) must exist before FASE 6; interim hard rules are recorded in `IMPLEMENTATION_STATUS.md`.