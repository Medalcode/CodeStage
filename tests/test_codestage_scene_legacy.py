"""Pruebas del Scene Engine para el dialecto legacy de Remotion (Seam L/C).

Gate de compatibilidad (ADR-0002 / INV-3): los payloads generados por el pipeline
legado deben seguir siendo válidos; los inválidos se rechazan explícitamente.
"""

from pathlib import Path

import pytest
import yaml

from codestage.engines.scene import LegacyPayloadError, validate_legacy_payload
from pipeline import cargar_episodio, ejecutar_episodio, generar_guion

EPISODIOS = sorted(Path("episodios").glob("*.yaml"))


@pytest.mark.parametrize("ruta", EPISODIOS, ids=lambda p: p.stem)
def test_payload_legacy_de_todos_los_episodios_es_valido(ruta: Path):
    episodio = cargar_episodio(ruta)
    ejecucion = ejecutar_episodio(episodio)
    payload = generar_guion(episodio, ejecucion)

    validado = validate_legacy_payload(payload)

    assert validado.script.slug == episodio.slug
    assert validado.script.motor == "sqlite"
    assert len(validado.script.scenes) == 7


def test_rechaza_tipo_de_escena_desconocido():
    payload = {
        "script": {
            "slug": "x",
            "title": "X",
            "motor": "sqlite",
            "scenes": [{"type": "holograma", "speechText": "hola"}],
        }
    }

    with pytest.raises(LegacyPayloadError, match="Script inválido"):
        validate_legacy_payload(payload)


def test_rechaza_escena_sin_speech_text():
    payload = {
        "script": {
            "slug": "x",
            "title": "X",
            "motor": "sqlite",
            "scenes": [{"type": "hook", "title": "T", "realLabel": "R", "realValue": "1", "fakeLabel": "F", "fakeValue": "2"}],
        }
    }

    with pytest.raises(LegacyPayloadError, match="Script inválido"):
        validate_legacy_payload(payload)


def test_rechaza_payload_sin_clave_script():
    with pytest.raises(LegacyPayloadError, match="Script inválido"):
        validate_legacy_payload({"escenas": []})


def test_acepta_payload_ya_sincronizado_con_segments_y_duration():
    payload = {
        "script": {
            "slug": "x",
            "title": "X",
            "motor": "sqlite",
            "scenes": [
                {
                    "id": "s1-hook",
                    "type": "hook",
                    "title": "T",
                    "realLabel": "R",
                    "realValue": "$1",
                    "fakeLabel": "F",
                    "fakeValue": "$2",
                    "speechText": "hola",
                    "segments": [
                        {"text": "hola", "audioFile": "seg_abc.mp3", "startFrame": 0, "durationInFrames": 30, "durationSec": 1.0},
                    ],
                    "durationInFrames": 38,
                },
            ],
        }
    }

    validado = validate_legacy_payload(payload)
    assert validado.script.scenes[0].segments[0].audio_file == "seg_abc.mp3"
    assert validado.script.scenes[0].duration_in_frames == 38


def test_rechaza_variant_invalida_en_result_table():
    payload = {
        "script": {
            "slug": "x",
            "title": "X",
            "motor": "sqlite",
            "scenes": [
                {"type": "result_table", "title": "T", "variant": "tal_vez", "headers": ["h"], "rows": [["1"]], "speechText": "s"},
            ],
        }
    }

    with pytest.raises(LegacyPayloadError, match="Script inválido"):
        validate_legacy_payload(payload)