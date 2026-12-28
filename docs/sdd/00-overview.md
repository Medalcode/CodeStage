# 00 OVERVIEW

## 1. Product Vision

CodeStage is a **declarative audiovisual production platform**. A user or an autonomous agent defines a production through a structured document (YAML/JSON); the platform interprets it, plans it, generates its resources (audio, avatars, IDE simulations, vector graphics), synchronizes them, composes them, and produces the final video.

Target surfaces:

1. **Studio** — web interface to manage projects, scripts, scenes, productions and artifacts.
2. **API** — programmatic interface for integrations and automations.
3. **Engine** — the core that interprets, plans, executes and composes productions. **The Engine is the architectural priority**; Studio and API must be built on its contracts and use cases, never on independent business logic.

Strategic decisions (immutable):

- **PLATFORM**, not a personal video tool nor a SQL-tutorial-specific pipeline.
- **SDD** — Specification-Driven Development governs implementation.
- **AUTONOMOUS AI** production, bounded by budgets, authorized providers, retries, time limits, concurrency and permissions.
- **Modular monolith** with Control Plane / Execution Plane separation and hexagonal architecture (see ADR-0001). No premature microservices.

## 2. Methodology: SDD cycle

```
DISCOVERY → SPECIFICATION → SPEC REVIEW → ARCHITECTURE → IMPLEMENTATION PLAN
→ TASKS → IMPLEMENTATION → TESTING → VERIFICATION → REVIEW → COMPLETE
```

Rules:

- Failed verification returns to implementation. A design that contradicts a contract returns to design.
- Ambiguous requirements are resolved with the most conservative interpretation compatible with the product; the assumption is recorded.
- Human intervention is requested only for material decisions that cannot be resolved without significant risk.
- No task is "done" without evidence. Documentation is not a substitute for implementation.

## 3. SDD document map

| Doc | Subject | Status |
|---|---|---|
| `00-overview.md` | Vision, methodology, document map | Active |
| `01-product-requirements.md` | FR-001..FR-008, NFR-001..NFR-003 | Active |
| `02-system-architecture.md` | Layering principles, ARCH-001..ARCH-003 | Active |
| `03-scene-engine.md` | Declarative script data model | Active |
| `04-audio-engine.md` | Audio Engine contracts + EdgeTTS adapter plan | Active (2026-12) |
| `05-avatar-engine.md` | Avatar Engine contracts + provider evaluation policy | Active (2026-12) |
| `06-ide-engine.md` | IDE Engine contract + determinism requirements | Active (2026-12) |
| `07-video-engine.md` | Video engine spec | **Stub — pending** |
| `08-ai-providers.md` | AI providers spec | **Stub — pending** |
| `09-compositor.md` | Compositor/Transition/Encoder contracts | Active (2026-12) |
| `10-testing.md` | Testing strategy, seams, baseline | Active (rewritten 2026-12) |
| `11-performance.md` | Performance spec | **Stub — pending** |
| `12-security.md` | Security spec | **Stub — pending** (interim rules live in `IMPLEMENTATION_STATUS.md` until written) |
| `13-roadmap.md` | Phases 0–9 with exit criteria | Active (rewritten 2026-12) |
| `14-technical-inventory.md` | Technical inventory, dependency map, doc-vs-code contradictions | Active (new 2026-12) |
| `15-provider-system.md` | Provider registry/discovery/validation/selection spec | Active (new 2026-12) |
| `adr/` | Architecture Decision Records | Active (new 2026-12) |
| `IMPLEMENTATION_STATUS.md` | Persistent progress tracking, traceability | Active (new 2026-12) |

Stub documents are intentionally left as stubs: empty documentation is forbidden, and each stub becomes a real spec at the start of its phase (SDD cycle: specification before implementation).

## 4. Current implementation reality (2026-12 baseline)

What exists and works on `main`:

- **Legacy SQL-evidence pipeline** (`pipeline/`, `producir.py`, `episodios/`): loads and validates episode YAML, executes SQL in in-memory SQLite, validates assertions, generates the Remotion script JSON, synthesizes per-phrase TTS audio with edge-tts, measures duration with ffprobe, syncs frames, and renders MP4 through Remotion (`CodeStageVertical` composition). Covered by 13 passing tests.
- **Remotion app** (`remotion-app/`): React 19 / Remotion 4.0.507 vertical composition (1080x1920, 30 fps) with Hook, SqlEditor, ResultTable, Outro and ShortSubtitle components. Type-checked in CI (`tsc --noEmit`), no unit tests.

What is documented but **not implemented**:

- The Engine architecture (domain models, orchestrator, provider protocols, artifact cache, render manifest) described in `01`, `02` and `03`. The package `src/codestage/` exists but is **empty**.
- Avatar providers, IDE renderer protocol, compositor protocol, platform backend, AI agents, Studio.

What is legacy residue on `main` (unused): `utils.py`, `utils/`, `logger.py`, `Dockerfile`, `docker-compose.yml`, `.env.example`, and the outdated `pyproject.toml`. See `14-technical-inventory.md`.

The evolution path is defined in `13-roadmap.md` and tracked in `IMPLEMENTATION_STATUS.md`. The legacy pipeline is preserved through adapters (ADR-0002), not rewritten.

## 5. Invariants (explicit)

- INV-1: The domain does not depend on infrastructure (Remotion, FFmpeg, edge-tts, SadTalker, SQLite, web frameworks, provider SDKs).
- INV-2: Providers are invoked exclusively through typed contracts (`typing.Protocol`).
- INV-3: The existing pipeline loses no functionality without a verified migration path.
- INV-4: Artifact identity must be traceable (request, provider, version, inputs, resulting content).
- INV-5: The timeline must be deterministic.
- INV-6: State transitions must be valid (PENDING → … → COMPLETED/FAILED/CANCELLED).
- INV-7: Productions must keep their manifests.
- INV-8: Errors must be explicit.
- INV-9: Tests must not depend unnecessarily on internal details.
- INV-10: No task is finished without evidence.