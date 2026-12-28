"""Pruebas del adaptador EdgeTTS (Seam A, 10-testing.md §2).

Dobles controlados para síntesis y medición; sin red, credenciales ni ffprobe real.
Hashes esperados: literales precomputados de forma independiente (no tautológicos).
"""

from pathlib import Path

from codestage.domain.artifacts import ArtifactType
from codestage.domain.contracts import AudioAnalyzerProtocol, AudioProviderProtocol
from codestage.providers.edge_tts import EdgeTTSAdapter
from codestage.providers.registry import ProviderDescriptor, ProviderRegistry


class FakeSynthesizer:
    def __init__(self) -> None:
        self.calls = 0

    def synthesize(self, text: str, voice_id: str, output_path: Path) -> None:
        self.calls += 1
        output_path.write_bytes(b"fake-mp3-bytes")


class FakeProbe:
    def __init__(self, seconds: float) -> None:
        self.seconds = seconds

    def duration_seconds(self, audio_path: Path) -> float:
        return self.seconds


def test_synthesize_produce_audio_artifact_con_hash_conocido(tmp_path: Path):
    synth = FakeSynthesizer()
    adapter = EdgeTTSAdapter(voice="es-CL-CatalinaNeural", synthesizer=synth)

    artifact = adapter.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)

    assert artifact.type == ArtifactType.AUDIO
    assert artifact.path.exists()
    assert artifact.content_hash == "601694c0ae22f6da"
    assert artifact.metadata["voice"] == "es-CL-CatalinaNeural"
    assert synth.calls == 1


def test_synthesize_reutiliza_cache_por_identidad_voz_texto(tmp_path: Path):
    synth = FakeSynthesizer()
    adapter = EdgeTTSAdapter(voice="es-CL-CatalinaNeural", synthesizer=synth)

    first = adapter.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)
    second = adapter.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)

    assert synth.calls == 1
    assert first.artifact_id == second.artifact_id == "b78969eac962"


def test_la_identidad_cambia_con_la_voz(tmp_path: Path):
    synth = FakeSynthesizer()
    adapter = EdgeTTSAdapter(synthesizer=synth)

    a = adapter.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)
    b = adapter.synthesize("Hola mundo", "es-MX-DaliaNeural", tmp_path)

    assert a.artifact_id != b.artifact_id


def test_supported_voices_declara_la_voz_configurada():
    adapter = EdgeTTSAdapter(voice="es-CL-CatalinaNeural", synthesizer=FakeSynthesizer())

    assert adapter.supported_voices() == ["es-CL-CatalinaNeural"]


def test_measure_duration_usa_probe_inyectado(tmp_path: Path):
    adapter = EdgeTTSAdapter(probe=FakeProbe(2.5), synthesizer=FakeSynthesizer())
    artifact = adapter.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)

    assert adapter.measure_duration_seconds(artifact) == 2.5


def test_adapter_cumple_los_contratos_de_audio(tmp_path: Path):
    adapter = EdgeTTSAdapter(synthesizer=FakeSynthesizer(), probe=FakeProbe(1.0))

    assert isinstance(adapter, AudioProviderProtocol)
    assert isinstance(adapter, AudioAnalyzerProtocol)


def test_adapter_se_registra_en_el_provider_registry(tmp_path: Path):
    registry = ProviderRegistry()
    adapter = EdgeTTSAdapter(synthesizer=FakeSynthesizer(), probe=FakeProbe(1.0))

    registry.register(
        ProviderDescriptor(
            provider_id="edge-tts", version="7.4.3", kind="audio", capabilities=["tts"]
        ),
        adapter,
    )

    assert registry.get("edge-tts") is adapter
    assert registry.find_by_capability("tts")[0].provider_id == "edge-tts"