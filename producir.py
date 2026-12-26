"""CLI unificado de CodeStage para producir videos con evidencia SQL real.

Uso en Fase 1:
    python producir.py episodios/join-infla-ingresos.yaml --solo-guion
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from pipeline import (
    EpisodioError,
    cargar_episodio,
    ejecutar_episodio,
    generar_guion,
    validar_aserciones,
)
from pipeline.audio import DEFAULT_VOICE, sincronizar_audio_guion


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Produce un episodio de CodeStage a partir de su archivo YAML."
    )
    parser.add_argument(
        "episodio",
        type=Path,
        help="Ruta al archivo YAML del episodio (ej. episodios/join-infla-ingresos.yaml).",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=None,
        help="Ruta de salida para el guion JSON (por defecto: output/<slug>_guion.json).",
    )
    parser.add_argument(
        "--solo-guion",
        action="store_true",
        help="Ejecuta SQL, valida aserciones y genera el guion JSON sin renderizar video.",
    )
    parser.add_argument(
        "--sin-audio",
        action="store_true",
        help="Renderiza el video sin sintetizar audio TTS.",
    )
    parser.add_argument(
        "--voz",
        default=DEFAULT_VOICE,
        help=f"Voz de edge-tts a usar (por defecto: {DEFAULT_VOICE}).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    try:
        episodio = cargar_episodio(args.episodio)
        ejecucion = ejecutar_episodio(episodio)
        validar_aserciones(episodio, ejecucion)
        payload = generar_guion(episodio, ejecucion)

        if not args.solo_guion and not args.sin_audio:
            audio_dir = Path("remotion-app") / "public" / "audio"
            payload = sincronizar_audio_guion(payload, audio_dir=audio_dir, voice=args.voz)
    except Exception as exc:
        if isinstance(exc, EpisodioError):
            print(f"ERROR: {exc}", file=sys.stderr)
        else:
            print(f"ERROR en audio/pipeline: {exc}", file=sys.stderr)
        return 1

    salida = args.salida or (Path("output") / f"{episodio.slug}_guion.json")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    real_val = ejecucion.real.scalar() if ejecucion.real is not None else ejecucion.buena.scalar()
    print(
        f"OK | {episodio.slug} | real={real_val} | mala={ejecucion.mala.scalar()} "
        f"| buena={ejecucion.buena.scalar()} -> {salida}"
    )

    if not args.solo_guion:
        remotion_dir = Path("remotion-app").resolve()
        mp4_path = Path("output") / f"{episodio.slug}.mp4"
        npx_cmd = ["cmd.exe", "/c", "npx"] if sys.platform.startswith("win") else ["npx"]
        cmd = [
            *npx_cmd,
            "remotion",
            "render",
            "CodeStageVertical",
            str(mp4_path.resolve()),
            f"--props={str(salida.resolve())}",
        ]
        result = subprocess.run(cmd, cwd=str(remotion_dir))
        if result.returncode != 0:
            print(f"ERROR: Falló el renderizado de Remotion (código {result.returncode}).", file=sys.stderr)
            return result.returncode
        print(f"OK | MP4 generado -> {mp4_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
