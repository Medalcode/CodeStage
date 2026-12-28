"""Modelos de dominio declarativos según docs/sdd/03-scene-engine.md.

Dominio puro: sin imports de infraestructura (INV-1, NFR-003).
"""

from __future__ import annotations

from enum import Enum
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


class LayoutPosition(str, Enum):
    LEFT_HALF = "left_half"
    RIGHT_HALF = "right_half"
    FULL_SCREEN = "full_screen"
    PICTURE_IN_PICTURE = "picture_in_picture"


NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NarrationElement(_StrictModel):
    type: Literal["narration"]
    text: NonEmptyStr
    voice_id: str | None = None


class AvatarElement(_StrictModel):
    type: Literal["avatar"]
    pose: NonEmptyStr
    look_target: NonEmptyStr
    layout_position: LayoutPosition
    sync_with_audio: bool = True


class IDEElement(_StrictModel):
    type: Literal["ide"]
    file_path: NonEmptyStr
    code_content: str = ""
    action: NonEmptyStr = "type"
    layout_position: LayoutPosition


class TerminalElement(_StrictModel):
    type: Literal["terminal"]
    command: NonEmptyStr
    output: str = ""
    layout_position: LayoutPosition


VisualElement = Annotated[
    Union[AvatarElement, IDEElement, TerminalElement],
    Field(discriminator="type"),
]


class Scene(_StrictModel):
    id: NonEmptyStr
    audio_track: list[NarrationElement] = Field(default_factory=list)
    visual_layers: list[VisualElement] = Field(default_factory=list)


class Script(_StrictModel):
    title: NonEmptyStr
    scenes: list[Scene] = Field(min_length=1)