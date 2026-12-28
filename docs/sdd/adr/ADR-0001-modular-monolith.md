# ADR-0001: Modular monolith with Control Plane / Execution Plane

- **Status**: Accepted (2026-12-28)
- **Scope**: Whole platform architecture.

## Context

CodeStage must evolve from a personal pipeline into a multi-user platform (Studio, API, Engine) without premature distributed complexity. The existing code is a single Python codebase plus a Remotion app.

## Decision

Evolve as a **modular monolith** with explicit layers and hexagonal principles:

- Presentation: CLI, API, Studio.
- Control Plane: users, organizations, workspaces, projects, scripts, configurations, enabled providers, productions, history.
- Application: use cases, application services, orchestration, planning, job management.
- Domain: models, business rules, contracts, entities, value objects (pure Python, no infrastructure imports).
- Engines: Scene, Timeline, Audio, Avatar, IDE, Compositor.
- Providers: registry, discovery, validation, selection, adapters, configuration, versioning.
- Artifact system: identity, hash, cache, storage, dependencies, manifests, provenance.
- Execution: jobs, workers, queues, retries, cancellations, execution plans.
- Infrastructure: persistence, storage, external services, logging, metrics, traces.

Dependency inversion: domain defines contracts; infrastructure implements adapters. No microservices until concrete requirements justify them (FASE 6).

## Consequences

- Single deployable codebase; simpler operation and testing.
- Layer boundaries enforced by import rules (domain imports nothing external).
- Future extraction to services stays possible because contracts are explicit.
- Cost: discipline required to keep layer imports clean; enforced by inventory rules and tests.