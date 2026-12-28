"""Errores explícitos del núcleo CodeStage (INV-8)."""

from __future__ import annotations


class CodeStageError(Exception):
    """Error base del núcleo CodeStage."""


class ScriptValidationError(CodeStageError):
    """Validación fallida de un script declarativo (YAML/JSON)."""