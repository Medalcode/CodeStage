"""Pruebas del núcleo CodeStage en el seam agreed `load_script` (Seam C, 10-testing.md §2).

Verifican comportamiento público (ingesta + validación estricta, FR-001), no internals.
"""

import json
from pathlib import Path

import pytest
import yaml

from codestage.application.scripts import load_script
from codestage.domain.errors import ScriptValidationError

SCRIPT_VALIDO = {
    "title": "Docker Tutorial",
    "scenes": [
        {
            "id": "scene-1",
            "audio_track": [
                {"type": "narration", "text": "Vamos a crear nuestro Dockerfile."},
            ],
            "visual_layers": [
                {
                    "type": "avatar",
                    "pose": "explaining",
                    "look_target": "camera",
                    "layout_position": "right_half",
                    "sync_with_audio": True,
                },
                {
                    "type": "ide",
                    "file_path": "Dockerfile",
                    "code_content": "FROM ubuntu:latest",
                    "action": "type",
                    "layout_position": "left_half",
                },
            ],
        },
        {
            "id": "scene-2",
            "audio_track": [
                {
                    "type": "narration",
                    "text": "Y ahora lo construimos.",
                    "voice_id": "es-CL-CatalinaNeural",
                },
            ],
            "visual_layers": [
                {
                    "type": "terminal",
                    "command": "docker build -t app .",
                    "output": "Successfully built",
                    "layout_position": "full_screen",
                },
            ],
        },
    ],
}


def _write_yaml(tmp_path: Path, data, name: str = "script.yaml") -> Path:
    ruta = tmp_path / name
    ruta.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return ruta


def test_load_script_yaml_valido(tmp_path: Path):
    script = load_script(_write_yaml(tmp_path, SCRIPT_VALIDO))

    assert script.title == "Docker Tutorial"
    assert len(script.scenes) == 2

    scene = script.scenes[0]
    assert scene.id == "scene-1"
    assert scene.audio_track[0].text == "Vamos a crear nuestro Dockerfile."

    avatar = scene.visual_layers[0]
    assert avatar.type == "avatar"
    assert avatar.pose == "explaining"
    assert avatar.layout_position == "right_half"
    assert avatar.sync_with_audio is True

    ide = scene.visual_layers[1]
    assert ide.type == "ide"
    assert ide.action == "type"
    assert ide.layout_position == "left_half"

    terminal = script.scenes[1].visual_layers[0]
    assert terminal.type == "terminal"
    assert terminal.command == "docker build -t app ."


def test_load_script_json_valido(tmp_path: Path):
    ruta = tmp_path / "script.json"
    ruta.write_text(json.dumps(SCRIPT_VALIDO), encoding="utf-8")

    script = load_script(ruta)
    assert script.title == "Docker Tutorial"
    assert len(script.scenes) == 2


def test_rechaza_archivo_inexistente(tmp_path: Path):
    with pytest.raises(ScriptValidationError, match="encontró"):
        load_script(tmp_path / "fantasma.yaml")


def test_rechaza_extension_no_soportada(tmp_path: Path):
    ruta = tmp_path / "script.txt"
    ruta.write_text("title: x", encoding="utf-8")

    with pytest.raises(ScriptValidationError, match="no soportado"):
        load_script(ruta)


def test_rechaza_yaml_roto(tmp_path: Path):
    ruta = tmp_path / "roto.yaml"
    ruta.write_text("title: [sin cerrar", encoding="utf-8")

    with pytest.raises(ScriptValidationError, match="YAML inválido"):
        load_script(ruta)


def test_rechaza_json_roto(tmp_path: Path):
    ruta = tmp_path / "roto.json"
    ruta.write_text("{sin cerrar", encoding="utf-8")

    with pytest.raises(ScriptValidationError, match="JSON inválido"):
        load_script(ruta)


def test_rechaza_script_sin_escenas(tmp_path: Path):
    data = {"title": "Sin escenas", "scenes": []}

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_title_vacio_o_solo_whitespace(tmp_path: Path):
    data = {"title": "   ", "scenes": [{"id": "s1"}]}

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_scene_sin_id(tmp_path: Path):
    data = {"title": "X", "scenes": [{"audio_track": []}]}

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_tipo_de_elemento_desconocido(tmp_path: Path):
    data = {
        "title": "X",
        "scenes": [
            {
                "id": "s1",
                "visual_layers": [
                    {"type": "holograma", "layout_position": "full_screen"},
                ],
            },
        ],
    }

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_layout_position_desconocido(tmp_path: Path):
    data = {
        "title": "X",
        "scenes": [
            {
                "id": "s1",
                "visual_layers": [
                    {
                        "type": "avatar",
                        "pose": "explaining",
                        "look_target": "camera",
                        "layout_position": "arriba",
                    },
                ],
            },
        ],
    }

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_campo_extra(tmp_path: Path):
    data = dict(SCRIPT_VALIDO)
    data["autor"] = "alguien"

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_narracion_con_texto_vacio(tmp_path: Path):
    data = {
        "title": "X",
        "scenes": [
            {"id": "s1", "audio_track": [{"type": "narration", "text": "  "}]},
        ],
    }

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))


def test_rechaza_visual_sin_layout_position(tmp_path: Path):
    data = {
        "title": "X",
        "scenes": [
            {
                "id": "s1",
                "visual_layers": [
                    {"type": "avatar", "pose": "explaining", "look_target": "camera"},
                ],
            },
        ],
    }

    with pytest.raises(ScriptValidationError, match="Script inválido"):
        load_script(_write_yaml(tmp_path, data))