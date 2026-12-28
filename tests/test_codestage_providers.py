"""Contract tests del Provider Registry (Seam P, 10-testing.md §2).

Dobles controlados; sin red, credenciales ni GPU.
"""

from pathlib import Path

import pytest

from codestage.domain.artifacts import Artifact, ArtifactType
from codestage.domain.errors import CodeStageError
from codestage.providers.registry import (
    ProviderDescriptor,
    ProviderError,
    ProviderRegistry,
)


class ConformantAudioStub:
    def synthesize(self, text: str, voice_id: str, output_dir: Path) -> Artifact:
        return Artifact(
            artifact_id="stub", type=ArtifactType.AUDIO, path=output_dir / "s.mp3", content_hash="h"
        )

    def supported_voices(self) -> list[str]:
        return ["es-CL-CatalinaNeural"]


class NonConformantStub:
    pass


def _descriptor(provider_id: str, kind: str = "audio", capabilities: list[str] | None = None) -> ProviderDescriptor:
    return ProviderDescriptor(
        provider_id=provider_id, version="1.0.0", kind=kind, capabilities=capabilities or ["tts"]
    )


def test_register_conformant_stub_and_get_instance():
    registry = ProviderRegistry()
    stub = ConformantAudioStub()

    registry.register(_descriptor("edge-tts"), stub)

    assert registry.get("edge-tts") is stub
    assert registry.descriptor("edge-tts").version == "1.0.0"
    assert registry.registered_ids() == ["edge-tts"]


def test_rechaza_instancia_no_conforme_al_contrato():
    registry = ProviderRegistry()

    with pytest.raises(ProviderError, match="no cumple el contrato"):
        registry.register(_descriptor("roto"), NonConformantStub())


def test_rechaza_tipo_conocido_desconocido():
    registry = ProviderRegistry()

    with pytest.raises(ProviderError, match="desconocido"):
        registry.register(_descriptor("holograma", kind="holograma"), ConformantAudioStub())


def test_rechaza_id_duplicado():
    registry = ProviderRegistry()
    registry.register(_descriptor("edge-tts"), ConformantAudioStub())

    with pytest.raises(ProviderError, match="ya registrado"):
        registry.register(_descriptor("edge-tts"), ConformantAudioStub())


def test_descubrimiento_por_capacidad():
    registry = ProviderRegistry()
    registry.register(_descriptor("edge-tts", capabilities=["tts", "cache"]), ConformantAudioStub())
    registry.register(_descriptor("otro-tts", capabilities=["tts"]), ConformantAudioStub())

    encontrados = registry.find_by_capability("tts")
    assert {d.provider_id for d in encontrados} == {"edge-tts", "otro-tts"}
    assert registry.find_by_capability("gpu") == []


def test_get_proveedor_no_registrado_es_error_explicito():
    registry = ProviderRegistry()

    with pytest.raises(ProviderError, match="no registrado"):
        registry.get("fantasma")


def test_provider_error_es_error_de_dominio():
    assert issubclass(ProviderError, CodeStageError)