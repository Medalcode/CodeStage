"""Caso de uso de ingestión de scripts declarativos (FR-001)."""

from __future__ import annotations

import json
from pathlib import Path

import yaml
from pydantic import ValidationError

from codestage.domain.errors import ScriptValidationError
from codestage.domain.models import Script

SUPPORTED_SUFFIXES = (".yaml", ".yml", ".json")


def load_script(path: str | Path) -> Script:
    """Carga y valida estrictamente un script declarativo en YAML o JSON."""
    ruta = Path(path)
    if not ruta.exists():
        raise ScriptValidationError(f"No se encontró el script: {ruta}")

    suffix = ruta.suffix.lower()
    if suffix not in SUPPORTED_SUFFIXES:
        raise ScriptValidationError(
            f"Formato no soportado '{suffix}'. Formatos soportados: {', '.join(SUPPORTED_SUFFIXES)}"
        )

    try:
        if suffix == ".json":
            raw = json.loads(ruta.read_text(encoding="utf-8"))
        else:
            raw = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ScriptValidationError(f"YAML inválido en {ruta}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ScriptValidationError(f"JSON inválido en {ruta}: {exc}") from exc

    try:
        return Script.model_validate(raw)
    except ValidationError as exc:
        errores = exc.errors()
        detalles = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'raíz'}: {e['msg']}" for e in errores
        )
        raise ScriptValidationError(f"Script inválido en {ruta}: {detalles}") from exc