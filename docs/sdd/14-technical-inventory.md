# 14 TECHNICAL INVENTORY (Phase 0 audit, 2026-12-28)

Audit basis: repository inspection of `main` @ `5e44c27`, branch `feat/platform-evolution`, remote experimental branches, SDD docs, CI config. Test baseline: 13 passed (`10-testing.md` §4).

## 1. Module inventory

Status legend: **T** = implemented and tested · **U** = implemented without sufficient tests · **P** = partially implemented · **D** = documented but not implemented · **X** = legacy residue unused on main · **N** = not contemplated.

### Active code (main)

| Module | Responsibility | Public interface | Status | Notes |
|---|---|---|---|---|
| `pipeline/episodio.py` | YAML episode load+validation, in-memory SQLite execution, assertion validation, script payload generation | `cargar_episodio`, `ejecutar_episodio`, `validar_aserciones`, `generar_guion`, `Episodio`, `EjecucionResult`, `QueryResult`, `EpisodioError`, `formatear_clp` | **T** | 7 unit + 6 parametrized regression tests. Implicit contract: payload `{"script": {...}}` for Remotion. |
| `pipeline/audio.py` | Phrase splitting, edge-tts synthesis with SHA-256 filename cache, ffprobe duration, frame sync | `dividir_en_frases`, `sintetizar_frase`, `medir_duracion_segundos`, `sincronizar_audio_guion`, `DEFAULT_VOICE` | **P** | Only `dividir_en_frases` tested; synthesis/measurement/sync need network+ffprobe (untested). |
| `producir.py` | CLI: episode → script JSON → optional audio sync → Remotion MP4 render | `main(argv)`, `parse_args(argv)` | **P** | CLI tested with `--solo-guion`; render subprocess untested. Flags: `--salida`, `--solo-guion`, `--sin-audio`, `--voz`. |
| `tests/test_episodio_pipeline.py` | Legacy suite | — | **T** | 13 tests, all green. |
| `episodios/*.yaml` | 6 SQL-evidence episodes + `BACKLOG_IDEAS.md` (4 pending ideas) | Episode YAML schema (REQUIRED_FIELDS, REQUIRED_NARRACION_KEYS) | **T** | All pass SQL+assertions via regression test. |
| `remotion-app/` | React 19 / Remotion 4.0.507 vertical composition `CodeStageVertical` (1080x1920, 30 fps); components Hook, SqlEditor, ResultTable, Outro, ShortSubtitle, CodeStageVerticalVideo | props `{script: VerticalScript}`; `calculateMetadata` sums `durationInFrames` | **U** | `tsc --noEmit` in CI; no unit tests. Render verified manually only. |
| `output/` | Generated script JSONs | — | — | Untracked, **not gitignored** (debt). |

### Legacy residue on main (unused — X)

| Item | What it is | Problem |
|---|---|---|
| `utils.py`, `utils/audio.py`, `utils/filesystem.py` | Old TTS/cache helpers (edge-tts CLI subprocess, `cache/audio`, duration fallback estimation) | Duplicates `pipeline/audio.py` responsibilities; `DEFAULT_VOICE` mismatch (`es-MX-DaliaNeural` vs active `es-CL-CatalinaNeural`). No importer on main. |
| `logger.py` | JSON structured logger | Unused on main. Candidate for future observability layer. |
| `Dockerfile` | pytorch/SadTalker image cloning SadTalker + model download | References infrastructure absent from main (`server.py`, SadTalker). Misleading. |
| `docker-compose.yml` | `studio-app` service, port 5000, `GEMINI_API_KEY`, `python server.py` | `server.py` does not exist on main. Broken config. |
| `.env.example` | `VOICE`, `FPS`, `GUION_FILE`, `OUTPUT_DIR`, `FINAL_VIDEO` | Variables read by no current code. Left untouched (inventing config would be worse); documented as debt. |
| `pyproject.toml` | name `canal-tutorial-automation` v1.0.0; deps moviepy/Pillow/numpy/edge-tts | Outdated vs reality (`requirements.txt`: edge-tts, PyYAML). moviepy unused on main. **Fixed in Phase 0 config alignment commit.** |

### Documented but not implemented (D)

- `src/codestage/` — **empty directory**; target package for the new architecture.
- Orchestrator, domain models, provider protocols (ARCH-001), artifact cache with `IdentityKey` (ARCH-002), render manifest (ARCH-003) — `01`/`02`/`03`.
- FR-001..FR-008, NFR-001..NFR-003 — specified, unimplemented.
- Avatar providers (H3Max, SadTalker), `IDERendererProtocol`, `CompositorProtocol` — specified in README/SDD, unimplemented.
- SDD stubs `04`–`09`, `11`, `12` — pending specs (deliberate stubs, see `00-overview.md` §3).

### Not contemplated (N)

Platform backend (FastAPI/PostgreSQL/workers), AI agents, Studio, provider registry/discovery, multi-tenancy, external plugin system, remote artifact storage, observability/metrics/tracing. All scheduled in `13-roadmap.md` (FASE 6–9).

## 2. Experimental branch inventory (ADR-0004 — cataloged, NOT merged)

All four remote branches descend from the **old app generation** (FastAPI `server.py` + `studio-gui/` + `services/renderer.py` + MoviePy + Rhubarb visemes), an architecture already replaced on main. Each carries 12 legacy test files coupled to that old structure (`test_renderer_service.py`, `test_compositor.py`, `test_server_endpoints.py`, …).

| Branch | Capability (per CHANGELOG v2.1.0 + diff inspection) | Reusable value |
|---|---|---|
| `origin/feature/ltx-ai-avatar-engine` | LTX diffusion avatar + Rhubarb lip-sync; renderer hardening (unique temp_audiofile, MoviePy file-lock resilience); port 5004 | Avatar Engine candidate capabilities; Windows file-lock lessons |
| `origin/feature/manim-vector-engine` | Manim vector graphics engine; port 5002 | Vector animation capability for Compositor/IDE engines |
| `origin/feature/python-sprite-compositor` | Python sprite compositor (MoviePy 40/60); port 5001 | Frame-level composition alternative to Remotion |
| `origin/feature/vscode-ide-purist-engine` | VS Code purist IDE simulator; port 5003 | IDE Engine representation reference |
| `feat/sql-evidence-pipeline` (local) | Already merged into main (`5e44c27`) | Nothing pending |

Decision: no automatic merges. Each capability is evaluated when its engine contract exists (FASE 3–6) with a verifiable use case; legacy test suites are not portable as-is (coupled to old internals).

## 3. Dependency map (active code)

```
producir.py ──> pipeline (episodio, audio)
                  ├── PyYAML            (requirements.txt)
                  ├── sqlite3 (stdlib)  (in-memory)
                  ├── edge-tts          (requirements.txt, network)
                  └── ffprobe           (external binary, unversioned)
producir.py ──> subprocess ──> npx remotion render ──> remotion-app/
                                                  ├── react 19.2.3, remotion 4.0.507, zod 4.4.3, tailwind 4.0.0
tests/ ──> pipeline, producir, pytest, PyYAML
CI ──> py_compile + pytest (py3.10/3.11) + tsc --noEmit + npm ci
```

External runtime dependencies not declared in requirements.txt: `ffprobe`/`ffmpeg` (system), Node.js 20 + `npx` (CI and render path).

## 4. Documentation-vs-implementation contradictions

1. README §Architecture describes interchangeable engines (Scene/Audio/Avatar/IDE/Compositor) — aspirational; actual code is the monolithic SQL-evidence pipeline + Remotion. README "Current Status" updated in Phase 0 to state reality.
2. SDD `01`/`02`/`03` specify orchestrator/protocols/artifact cache — `src/codestage/` is empty. Treated as D (roadmap FASE 1–5), not as existing functionality.
3. `pyproject.toml` vs `requirements.txt` vs actual imports — three different dependency truths. Fixed by aligning pyproject (Phase 0).
4. `.env.example` vs code — variables consumed by nothing.
5. `Dockerfile`/`docker-compose.yml` vs main — reference non-existent `server.py`/SadTalker infra.
6. `utils/audio.py` `DEFAULT_VOICE` vs `pipeline/audio.py` `DEFAULT_VOICE` — conflicting voices in two parallel implementations.
7. CHANGELOG describes v2.1.0 multi-branch studio app — matches experimental branches, not current main reality.

## 5. Technical debt and risks

| Debt/Risk | Severity | Disposition |
|---|---|---|
| SQL from YAML executed with process privileges | Medium (low today: trusted local episodes; high if scripts come from external users) | Security spec `12-security.md` mandatory before FASE 6; interim rules in status file |
| `output/` not gitignored | Low | Fixed in Phase 0 config commit |
| Untested audio/render paths (network, ffprobe, Remotion) | Medium | Adapter seams + doubles (FASE 3); E2E manual/CI only |
| Legacy dead code (`utils/`, `logger.py`, Docker files, `.env.example`) | Low | Kept for now (asset preservation); removal only after migration proof (ADR-0002 spirit) |
| No Python linter/formatter; CI only syntax-checks | Low | Add ruff when code is touched |
| Python 3.14 local vs 3.10/3.11 CI | Medium | All new code 3.10-compatible |
| ffprobe/ffmpeg/Node undeclared in deps | Low | Documented in dependency map; declare when hardening (FASE 9) |
| Experimental branches drift far from main | Medium | ADR-0004 isolation; evaluate per contract |

## 6. Backlog decomposition (executable tasks)

Recorded with status and traceability in `IMPLEMENTATION_STATUS.md`. Immediate executable sequence: FASE 1 tasks T1–T5 (domain models, contracts, ingestion, validation, tests), then FASE 2 adapter tasks.