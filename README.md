# CodeStage

**Automated Technical Video Production Engine**

CodeStage is a programmatic video rendering engine designed to turn structured scripts (YAML/JSON) into high-quality technical tutorial videos. It composes AI-generated avatars, text-to-speech, and a deterministic virtual IDE to create engaging programming content.

## Architecture (target)

CodeStage evolves toward a modular monolith platform that abstracts video production into discrete, interchangeable engines and providers:

- **Scene Engine**: Parses structured JSON/YAML scripts into a timeline.
- **Timeline Engine**: Computes deterministic frame-accurate schedules.
- **Audio Engine**: Synthesizes speech using providers like EdgeTTS.
- **Avatar Engine**: Renders a speaking avatar via providers.
- **IDE Engine**: Deterministically renders code typing and terminal execution.
- **Compositor**: Stitches the layers together frame by frame.
- **Artifact System**: Content-hashed, cacheable, provenance-tracked media artifacts.

## Documentation

The full Software Design Document (SDD) can be found in `docs/sdd/`:
- [Product Requirements](docs/sdd/01-product-requirements.md)
- [System Architecture](docs/sdd/02-system-architecture.md)
- [Scene Engine](docs/sdd/03-scene-engine.md)
- [Roadmap](docs/sdd/13-roadmap.md)
- [Technical Inventory](docs/sdd/14-technical-inventory.md)
- [ADRs](docs/sdd/adr/)

## Current Status

CodeStage is undergoing a phased, SDD-driven evolution into a declarative audiovisual production platform.

- **Active today**: the SQL-evidence pipeline (`pipeline/`, `producir.py`, `episodios/`) renders vertical tutorial videos through Remotion (`remotion-app/`), covered by 13 passing tests.
- **In progress**: the Engine core (`src/codestage/`) — domain models, provider contracts, scene/timeline engines, artifact system and production orchestrator (FASE 1+ per the roadmap).
- Progress tracking: [docs/sdd/IMPLEMENTATION_STATUS.md](docs/sdd/IMPLEMENTATION_STATUS.md)
