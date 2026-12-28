"""Contract tests del núcleo CodeStage (Seam C, categoría Contract en 10-testing.md).

Verifican conformidad estructural de dobles con los protocolos de motores
(typing.Protocol). Sin internet, credenciales ni servicios de pago.
"""

from pathlib import Path

from codestage.domain.artifacts import Artifact, ArtifactType
from codestage.domain.contracts import (
    AudioAnalyzerProtocol,
    AudioProcessorProtocol,
    AudioProviderProtocol,
    AvatarAnimationProtocol,
    AvatarProviderProtocol,
    CompositorProtocol,
    IDERendererProtocol,
    LipSyncProviderProtocol,
    OutputEncoderProtocol,
    TransitionProtocol,
)
from codestage.domain.models import AvatarElement, IDEElement, Script


class StubAudioProvider:
    def synthesize(self, text: str, voice_id: str, output_dir: Path) -> Artifact:
        return Artifact(
            artifact_id="stub-audio",
            type=ArtifactType.AUDIO,
            path=output_dir / "stub.mp3",
            content_hash="stub-hash",
            metadata={"voice": voice_id, "text": text},
        )

    def supported_voices(self) -> list[str]:
        return ["es-CL-CatalinaNeural"]


class StubAudioAnalyzer:
    def measure_duration_seconds(self, artifact: Artifact) -> float:
        return 2.5


class StubAudioProcessor:
    def split_into_phrases(self, text: str, max_chars: int) -> list[str]:
        return [text]


class StubAvatarProvider:
    def generate_avatar(self, element: AvatarElement, audio_artifact: Artifact) -> Artifact:
        return Artifact(
            artifact_id="stub-avatar",
            type=ArtifactType.VIDEO,
            path=Path("stub.mp4"),
            content_hash="stub-avatar-hash",
            metadata={"audio_hash": audio_artifact.content_hash},
        )


class StubLipSync:
    def sync(self, video_artifact: Artifact, audio_artifact: Artifact) -> Artifact:
        return Artifact(
            artifact_id="stub-lipsync",
            type=ArtifactType.VIDEO,
            path=Path("stub-sync.mp4"),
            content_hash="stub-sync-hash",
            metadata={"video": video_artifact.artifact_id, "audio": audio_artifact.artifact_id},
        )


class StubAvatarAnimation:
    def animate(self, element: AvatarElement) -> Artifact:
        return Artifact(
            artifact_id="stub-animation",
            type=ArtifactType.ANIMATION,
            path=Path("stub-animation.json"),
            content_hash="stub-animation-hash",
        )


class StubIDERenderer:
    def render(self, element: IDEElement, start_frame: int, duration_frames: int) -> Artifact:
        return Artifact(
            artifact_id="stub-ide",
            type=ArtifactType.INTERMEDIATE,
            path=Path("stub-ide.bin"),
            content_hash="stub-ide-hash",
            metadata={"start_frame": start_frame, "duration_frames": duration_frames},
        )


class StubCompositor:
    def compose(self, script: Script) -> Artifact:
        return Artifact(
            artifact_id="stub-composed",
            type=ArtifactType.FINAL_RENDER,
            path=Path("stub-final.mp4"),
            content_hash="stub-final-hash",
            metadata={"scenes": len(script.scenes)},
        )


class StubTransition:
    def duration_frames(self, kind: str) -> int:
        return 12


class StubEncoder:
    def encode(self, artifact: Artifact, output_path: Path, format: str = "mp4") -> Artifact:
        return Artifact(
            artifact_id=artifact.artifact_id,
            type=ArtifactType.FINAL_RENDER,
            path=output_path,
            content_hash=artifact.content_hash,
            metadata={"format": format},
        )


def test_audio_provider_stub_conformance(tmp_path: Path):
    provider: AudioProviderProtocol = StubAudioProvider()

    assert isinstance(provider, AudioProviderProtocol)
    artifact = provider.synthesize("Hola mundo", "es-CL-CatalinaNeural", tmp_path)
    assert artifact.type == ArtifactType.AUDIO
    assert artifact.metadata["voice"] == "es-CL-CatalinaNeural"
    assert provider.supported_voices() == ["es-CL-CatalinaNeural"]


def test_audio_analyzer_and_processor_stub_conformance():
    analyzer: AudioAnalyzerProtocol = StubAudioAnalyzer()
    processor: AudioProcessorProtocol = StubAudioProcessor()
    artifact = StubAudioProvider().synthesize("x", "v", Path("."))

    assert isinstance(analyzer, AudioAnalyzerProtocol)
    assert isinstance(processor, AudioProcessorProtocol)
    assert analyzer.measure_duration_seconds(artifact) == 2.5
    assert processor.split_into_phrases("Hola mundo", 56) == ["Hola mundo"]


def test_avatar_contracts_stub_conformance():
    provider: AvatarProviderProtocol = StubAvatarProvider()
    lipsync: LipSyncProviderProtocol = StubLipSync()
    animation: AvatarAnimationProtocol = StubAvatarAnimation()

    assert isinstance(provider, AvatarProviderProtocol)
    assert isinstance(lipsync, LipSyncProviderProtocol)
    assert isinstance(animation, AvatarAnimationProtocol)

    audio = StubAudioProvider().synthesize("Hola", "v", Path("."))
    element = AvatarElement(
        type="avatar", pose="explaining", look_target="camera", layout_position="right_half"
    )
    avatar = provider.generate_avatar(element, audio)
    assert avatar.metadata["audio_hash"] == audio.content_hash

    synced = lipsync.sync(avatar, audio)
    assert synced.type == ArtifactType.VIDEO

    animated = animation.animate(element)
    assert animated.type == ArtifactType.ANIMATION


def test_ide_renderer_stub_conformance():
    renderer: IDERendererProtocol = StubIDERenderer()
    assert isinstance(renderer, IDERendererProtocol)

    element = IDEElement(
        type="ide", file_path="consulta.sql", code_content="SELECT 1;", layout_position="left_half"
    )
    artifact = renderer.render(element, start_frame=0, duration_frames=90)
    assert artifact.metadata == {"start_frame": 0, "duration_frames": 90}


def test_compositor_contracts_stub_conformance():
    compositor: CompositorProtocol = StubCompositor()
    transition: TransitionProtocol = StubTransition()
    encoder: OutputEncoderProtocol = StubEncoder()

    assert isinstance(compositor, CompositorProtocol)
    assert isinstance(transition, TransitionProtocol)
    assert isinstance(encoder, OutputEncoderProtocol)

    script = Script.model_validate(
        {
            "title": "T",
            "scenes": [{"id": "s1", "audio_track": [{"type": "narration", "text": "x"}]},],
        }
    )
    final = compositor.compose(script)
    assert final.type == ArtifactType.FINAL_RENDER
    assert final.metadata["scenes"] == 1
    assert transition.duration_frames("crossfade") == 12

    encoded = encoder.encode(final, Path("out.mp4"))
    assert encoded.metadata["format"] == "mp4"