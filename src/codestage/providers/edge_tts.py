"""Adaptador EdgeTTS: cumple AudioProviderProtocol y AudioAnalyzerProtocol.

Especificación: docs/sdd/04-audio-engine.md. La síntesis real usa edge-tts (red);
los tests inyectan dobles controlados. La medición real usa ffprobe; igual aquí.
La identidad del artefacto sigue la convención legacy (digest de voz+texto) y el
content_hash del archivo producido (ADR-0003: identidad de generación vs contenido).
"""

from __future__ import annotations

import asyncio
import hashlib
import subprocess
from pathlib import Path
from typing import Protocol

from codestage.domain.artifacts import Artifact, ArtifactType

DEFAULT_VOICE = "es-CL-CatalinaNeural"


class TTSSynthesizer(Protocol):
    def synthesize(self, text: str, voice_id: str, output_path: Path) -> None: ...


class DurationProbe(Protocol):
    def duration_seconds(self, audio_path: Path) -> float: ...


class EdgeTTSSynthesizer:
    """Síntesis real vía edge-tts (API async de edge_tts.Communicate)."""

    def synthesize(self, text: str, voice_id: str, output_path: Path) -> None:
        import edge_tts

        async def _run() -> None:
            communicate = edge_tts.Communicate(text, voice_id)
            await communicate.save(str(output_path))

        asyncio.run(_run())


class FFProbeDurationProbe:
    """Medición real de duración vía ffprobe."""

    def duration_seconds(self, audio_path: Path) -> float:
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return float(res.stdout.strip())


class EdgeTTSAdapter:
    """Proveedor de audio EdgeTTS con caché por identidad voz+texto."""

    def __init__(
        self,
        voice: str = DEFAULT_VOICE,
        synthesizer: TTSSynthesizer | None = None,
        probe: DurationProbe | None = None,
    ) -> None:
        self.voice = voice
        self._synthesizer = synthesizer or EdgeTTSSynthesizer()
        self._probe = probe or FFProbeDurationProbe()

    def synthesize(self, text: str, voice_id: str, output_dir: Path) -> Artifact:
        output_dir.mkdir(parents=True, exist_ok=True)
        digest = hashlib.sha256(f"{voice_id}|{text}".encode("utf-8")).hexdigest()[:12]
        path = output_dir / f"seg_{digest}.mp3"
        if not path.exists() or path.stat().st_size == 0:
            self._synthesizer.synthesize(text, voice_id, path)
        content_hash = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        return Artifact(
            artifact_id=digest,
            type=ArtifactType.AUDIO,
            path=path,
            content_hash=content_hash,
            metadata={"voice": voice_id, "text": text},
        )

    def supported_voices(self) -> list[str]:
        return [self.voice]

    def measure_duration_seconds(self, artifact: Artifact) -> float:
        return self._probe.duration_seconds(artifact.path)