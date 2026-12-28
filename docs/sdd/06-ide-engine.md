# 06 IDE ENGINE

- **Status**: Active (spec for FASE 1 contracts; renderer implementation in FASE 3)
- **Scope**: Deterministic representation of code editing, terminals and execution states.

## 1. Objective

Render code typing, highlighting, selection, terminal execution and file-change states reproducibly: identical inputs must produce identical representations (FR-006, INV-5).

## 2. Contract (typing.Protocol)

```python
class IDERendererProtocol(Protocol):
    def render(self, element: IDEElement, start_frame: int, duration_frames: int) -> Artifact: ...
```

`IDEElement` carries `file_path`, `code_content`, `action` (e.g., "type", "highlight") and `layout_position`. The renderer maps the element plus fixed temporal bounds into an artifact (video frames or intermediate render data).

## 3. Representation requirements

Supported states: code content, typing progression, selection/highlight, terminal command + output, editor chrome (file tabs/paths). Determinism requires all inputs fixed (content, action, frames, config).

Experimental reference: `feature/vscode-ide-purist-engine` branch (VS Code purist simulator), isolated per ADR-0004. Remotion `SqlEditor` component is the current visual implementation in the legacy path.

## 4. Acceptance criteria

- AC-1: Stub conformance test for `IDERendererProtocol`.
- AC-2: Reproducibility check — same element + frames + config yields identical artifact identity (FASE 4 identity rules).
- AC-3: No external render service needed for contract tests.

## 5. Traceability

FR-006, INV-5, ADR-0004. Tasks: T4 (contracts), FASE 3 renderer adapter.