# ADR-0005: Domain models with Pydantic 2; src-layout packaging

- **Status**: Accepted (2026-12-28)
- **Scope**: `src/codestage/`, dependency declarations, test configuration.

## Context

SDD `02-system-architecture.md` specifies "Pure Pydantic schemas" for domain models, and FR-001 requires strict schema validation rejecting invalid scripts. The legacy pipeline uses dataclasses + manual validation; the target architecture needs a real validation boundary. `pyproject.toml` was outdated (name `canal-tutorial-automation`, deps moviepy/Pillow/numpy unused on main).

## Decision

- New core lives in **src-layout package** `src/codestage/` (directory already exists, empty).
- Domain models use **Pydantic 2** (installed: 2.13.4; declared `pydantic>=2.0`). Strict validation at the ingestion boundary satisfies FR-001 acceptance criteria.
- Domain stays pure: models import nothing from infrastructure (INV-1, NFR-003).
- Provider contracts use `typing.Protocol` (ARCH-001, structural subtyping, no ABC inheritance).
- `requirements.txt` and `pyproject.toml` aligned with actual dependencies (PyYAML, edge-tts, pydantic); moviepy/Pillow/numpy removed as unused.
- Tests import the package via pytest `pythonpath = ["src", "."]` (pytest ≥ 8); CI installs latest pytest, compatible.
- All new code Python 3.10-compatible (CI matrix 3.10/3.11; local runs 3.14).

## Consequences

- Adding pydantic is a justified new dependency (documented in SDD, enables strict validation).
- Two import paths coexist during migration: legacy root modules (`pipeline`, `producir`) and `codestage` package; pythonpath covers both.
- Pydantic models give declarative errors; domain error types wrap them explicitly (INV-8).