"""Scene Engine: validación estricta del dialecto legacy de Remotion (schema v1).

Gate de compatibilidad (ADR-0002 / INV-3): el payload {'script': {...}} que consume
la composición CodeStageVertical debe seguir siendo válido; lo inválido se rechaza
de forma explícita. El dialecto canónico (SDD 03) se valida vía load_script.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError

from codestage.domain.errors import CodeStageError

SUPPORTED_SCHEMA_VERSIONS = {"legacy-remotion": 1, "canonical": 1}


class LegacyPayloadError(CodeStageError):
    """Payload inválido en el dialecto legacy de Remotion."""


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LegacySegment(_StrictModel):
    text: str
    audio_file: str = Field(validation_alias=AliasChoices("audioFile"))
    start_frame: int = Field(validation_alias=AliasChoices("startFrame"))
    duration_in_frames: int = Field(validation_alias=AliasChoices("durationInFrames"))
    duration_sec: float = Field(validation_alias=AliasChoices("durationSec"))


class LegacyScene(_StrictModel):
    id: str
    speech_text: str = Field(validation_alias=AliasChoices("speechText"))
    segments: list[LegacySegment] = Field(default_factory=list, validation_alias=AliasChoices("segments"))
    duration_in_frames: int | None = Field(default=None, validation_alias=AliasChoices("durationInFrames"))


class HookScene(LegacyScene):
    type: Literal["hook"]
    title: str
    real_label: str = Field(validation_alias=AliasChoices("realLabel"))
    real_value: str = Field(validation_alias=AliasChoices("realValue"))
    fake_label: str = Field(validation_alias=AliasChoices("fakeLabel"))
    fake_value: str = Field(validation_alias=AliasChoices("fakeValue"))


class SqlEditorScene(LegacyScene):
    type: Literal["sql_editor"]
    filename: str
    variant: Literal["bad", "good", "neutral"]
    code_lines: list[str] = Field(validation_alias=AliasChoices("codeLines"))


class ResultTableScene(LegacyScene):
    type: Literal["result_table"]
    title: str
    variant: Literal["bad", "good", "neutral"]
    headers: list[str]
    rows: list[list[str]]


class OutroScene(LegacyScene):
    type: Literal["outro"]
    title: str
    experiencia: str


LegacySceneElement = Annotated[
    Union[HookScene, SqlEditorScene, ResultTableScene, OutroScene],
    Field(discriminator="type"),
]


class LegacyScript(_StrictModel):
    slug: str
    title: str
    motor: str
    scenes: list[LegacySceneElement]


class LegacyPayload(_StrictModel):
    script: LegacyScript


def validate_legacy_payload(payload: Any) -> LegacyPayload:
    """Valida estrictamente el payload {'script': {...}} consumido por Remotion."""
    try:
        return LegacyPayload.model_validate(payload)
    except ValidationError as exc:
        errores = exc.errors()
        detalles = "; ".join(
            f"{'.'.join(str(p) for p in e['loc']) or 'raíz'}: {e['msg']}" for e in errores
        )
        raise LegacyPayloadError(f"Script inválido en payload legacy: {detalles}") from exc