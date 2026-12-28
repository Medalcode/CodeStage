"""Contratos de motores (ARCH-001): protocolos tipados que los proveedores deben cumplir.

El dominio define los contratos; la infraestructura los implementa como adaptadores
(INV-1, INV-2). Especificaciones: docs/sdd/04, 05, 06, 09.
"""

from __future__ import annotations

from pathlib import Path
from typing import Protocol, runtime_checkable

from codestage.domain.artifacts import Artifact
from codestage.domain.models import AvatarElement, IDEElement, Script


@runtime_checkable
class AudioProviderProtocol(Protocol):
    def synthesize(self, text: str, voice_id: str, output_dir: Path) -> Artifact: ...

    def supported_voices(self) -> list[str]: ...


@runtime_checkable
class AudioAnalyzerProtocol(Protocol):
    def measure_duration_seconds(self, artifact: Artifact) -> float: ...


@runtime_checkable
class AudioProcessorProtocol(Protocol):
    def split_into_phrases(self, text: str, max_chars: int) -> list[str]: ...


@runtime_checkable
class AvatarProviderProtocol(Protocol):
    def generate_avatar(self, element: AvatarElement, audio_artifact: Artifact) -> Artifact: ...


@runtime_checkable
class LipSyncProviderProtocol(Protocol):
    def sync(self, video_artifact: Artifact, audio_artifact: Artifact) -> Artifact: ...


@runtime_checkable
class AvatarAnimationProtocol(Protocol):
    def animate(self, element: AvatarElement) -> Artifact: ...


@runtime_checkable
class IDERendererProtocol(Protocol):
    def render(self, element: IDEElement, start_frame: int, duration_frames: int) -> Artifact: ...


@runtime_checkable
class CompositorProtocol(Protocol):
    def compose(self, script: Script) -> Artifact: ...


@runtime_checkable
class TransitionProtocol(Protocol):
    def duration_frames(self, kind: str) -> int: ...


@runtime_checkable
class OutputEncoderProtocol(Protocol):
    def encode(self, artifact: Artifact, output_path: Path, format: str = "mp4") -> Artifact: ...