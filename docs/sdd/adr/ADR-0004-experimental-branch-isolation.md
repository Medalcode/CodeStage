# ADR-0004: Isolation of experimental engine branches

- **Status**: Accepted (2026-12-28)
- **Scope**: `feature/ltx-ai-avatar-engine`, `feature/manim-vector-engine`, `feature/python-sprite-compositor`, `feature/vscode-ide-purist-engine`.

## Context

Four remote branches carry engine experiments (LTX avatar diffusion, Manim vector graphics, MoviePy sprite compositor, VS Code purist IDE) built on the **old app generation** (FastAPI server + studio-gui + services/renderer.py + Rhubarb), already replaced on main. Their test suites are coupled to old internals.

## Decision

- Do not merge automatically; do not overwrite experimental work.
- Catalog capabilities in `14-technical-inventory.md` §2.
- Incorporate a branch capability only when: (a) its engine contract exists in the new architecture, and (b) a verifiable use case demonstrates the capability through that contract with tests.
- Legacy test suites are treated as reference, not portable assets.
- Lessons already extracted into main decisions: Windows file-lock resilience patterns (unique temp audio files) noted for renderer adapters.

## Consequences

- Branches may drift further from main; re-evaluation cost accepted.
- Engine phases (FASE 3–6) consult the inventory before choosing providers.
- No provider selected by popularity; selection compares capabilities, availability, quality, cost, hardware requirements and usage terms (master prompt §6.4).