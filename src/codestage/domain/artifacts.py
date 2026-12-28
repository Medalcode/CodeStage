"""Artefactos de dominio: identidad mínima y tipos de contenido.

El sistema completo de identidad/caché/almacenamiento (IdentityKey, manager,
manifests) se implementa en FASE 4 según ADR-0003.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from codestage.domain.models import NonEmptyStr


class ArtifactType(str, Enum):
    AUDIO = "audio"
    VIDEO = "video"
    IMAGE = "image"
    ANIMATION = "animation"
    DATA = "data"
    INTERMEDIATE = "intermediate"
    FINAL_RENDER = "final_render"


class Artifact(BaseModel):
    model_config = ConfigDict(extra="forbid")

    artifact_id: NonEmptyStr
    type: ArtifactType
    path: Path
    content_hash: NonEmptyStr
    metadata: dict[str, Any] = Field(default_factory=dict)