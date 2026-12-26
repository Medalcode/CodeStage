"""Síntesis de audio por frase con edge-tts y sincronización exacta por duración medida."""

from __future__ import annotations

import asyncio
import hashlib
import math
import re
import subprocess
from pathlib import Path
from typing import Any

DEFAULT_VOICE = "es-CL-CatalinaNeural"
DEFAULT_FPS = 30
SCENE_PADDING_FRAMES = 8
OUTRO_PADDING_FRAMES = 18


def dividir_en_frases(texto: str, max_chars: int = 56) -> list[str]:
    """Divide un párrafo en frases cortas (<= 2 líneas en vertical) respetando puntuación."""
    texto = texto.strip()
    if not texto:
        return []

    partes = re.split(r"(?<=[.!?;:])\s+", texto)
    frases: list[str] = []

    for parte in partes:
        parte = parte.strip()
        if not parte:
            continue
        if len(parte) <= max_chars:
            frases.append(parte)
            continue

        # Si una oración es muy larga, partir por comas o palabras
        subpartes = re.split(r"(?<=,)\s+", parte)
        buffer = ""
        for sub in subpartes:
            sub = sub.strip()
            if not buffer:
                buffer = sub
            elif len(buffer) + 1 + len(sub) <= max_chars:
                buffer = f"{buffer} {sub}"
            else:
                frases.append(buffer)
                buffer = sub
        if buffer:
            if len(buffer) <= max_chars:
                frases.append(buffer)
            else:
                palabras = buffer.split()
                chunk = ""
                for p in palabras:
                    if not chunk:
                        chunk = p
                    elif len(chunk) + 1 + len(p) <= max_chars:
                        chunk = f"{chunk} {p}"
                    else:
                        frases.append(chunk)
                        chunk = p
                if chunk:
                    frases.append(chunk)

    return frases


def medir_duracion_segundos(audio_path: Path) -> float:
    """Mide la duración real de un archivo de audio usando ffprobe."""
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


async def _generar_mp3_async(texto: str, output_path: Path, voice: str) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(texto, voice)
    await communicate.save(str(output_path))


def sintetizar_frase(
    texto: str,
    audio_dir: Path,
    voice: str = DEFAULT_VOICE,
) -> tuple[str, float]:
    """Sintetiza (o reutiliza desde caché) una frase en MP3 y devuelve (filename, duracion_seg)."""
    audio_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{voice}|{texto}".encode("utf-8")).hexdigest()[:12]
    filename = f"seg_{digest}.mp3"
    output_path = audio_dir / filename

    if not output_path.exists() or output_path.stat().st_size == 0:
        asyncio.run(_generar_mp3_async(texto, output_path, voice))

    duracion = medir_duracion_segundos(output_path)
    return filename, duracion


def sincronizar_audio_guion(
    payload: dict[str, Any],
    audio_dir: Path,
    fps: int = DEFAULT_FPS,
    voice: str = DEFAULT_VOICE,
) -> dict[str, Any]:
    """Sintetiza cada frase de cada escena y calcula startFrame/durationInFrames exactos."""
    script = payload["script"]
    scenes = script.get("scenes", [])

    for idx, scene in enumerate(scenes):
        speech = (scene.get("speechText") or "").strip()
        if not speech:
            scene["segments"] = []
            scene["durationInFrames"] = scene.get("durationInFrames", 90)
            continue

        frases = dividir_en_frases(speech)
        segments: list[dict[str, Any]] = []
        cursor_frame = 0

        for frase in frases:
            filename, dur_sec = sintetizar_frase(frase, audio_dir=audio_dir, voice=voice)
            dur_frames = max(15, math.ceil(dur_sec * fps))
            segments.append(
                {
                    "text": frase,
                    "audioFile": filename,
                    "startFrame": cursor_frame,
                    "durationInFrames": dur_frames,
                    "durationSec": round(dur_sec, 3),
                }
            )
            cursor_frame += dur_frames

        is_last = idx == len(scenes) - 1
        padding = OUTRO_PADDING_FRAMES if is_last else SCENE_PADDING_FRAMES
        scene["segments"] = segments
        scene["durationInFrames"] = cursor_frame + padding

    return payload
