import json
from pathlib import Path

import pytest
import yaml

from pipeline import (
    EpisodioError,
    cargar_episodio,
    ejecutar_episodio,
    generar_guion,
    validar_aserciones,
)
from pipeline.audio import dividir_en_frases
from producir import main as producir_main

EPISODIO_1 = Path("episodios/join-infla-ingresos.yaml")


def test_episodio_1_ejecucion_y_valores_reales():
    episodio = cargar_episodio(EPISODIO_1)
    ejecucion = ejecutar_episodio(episodio)
    validar_aserciones(episodio, ejecucion)

    assert ejecucion.real is not None
    assert ejecucion.real.scalar() == 35000
    assert ejecucion.mala.scalar() == 75000
    assert ejecucion.buena.scalar() == 35000
    assert ejecucion.detalle is not None
    assert len(ejecucion.detalle.rows) == 4


def test_guion_tiene_clave_raiz_script_y_cifras_reales():
    episodio = cargar_episodio(EPISODIO_1)
    ejecucion = ejecutar_episodio(episodio)
    validar_aserciones(episodio, ejecucion)
    payload = generar_guion(episodio, ejecucion)

    assert "script" in payload
    script = payload["script"]
    assert script["motor"] == "sqlite"
    assert len(script["scenes"]) == 7

    hook = script["scenes"][0]
    assert hook["type"] == "hook"
    assert hook["realValue"] == "$35.000"
    assert hook["fakeValue"] == "$75.000"
    assert "$35.000" in hook["speechText"]
    assert "$75.000" in hook["speechText"]

    res_malo = script["scenes"][2]
    assert res_malo["type"] == "result_table"
    assert res_malo["headers"] == ["ingresos"]
    assert res_malo["rows"] == [["$75.000"]]

    res_bueno = script["scenes"][5]
    assert res_bueno["type"] == "result_table"
    assert res_bueno["rows"] == [["$35.000"]]

    outro = script["scenes"][6]
    assert outro["type"] == "outro"
    assert outro["experiencia"] == ""


def test_falla_si_consulta_mala_da_el_resultado_correcto(tmp_path: Path):
    data = yaml.safe_load(EPISODIO_1.read_text(encoding="utf-8"))
    data["consulta_mala"] = data["consulta_buena"]
    ruta = tmp_path / "alterado.yaml"
    ruta.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    salida = tmp_path / "guion.json"
    exit_code = producir_main([str(ruta), "--solo-guion", "--salida", str(salida)])

    assert exit_code != 0
    assert not salida.exists()


def test_falla_si_falta_campo_obligatorio(tmp_path: Path):
    data = yaml.safe_load(EPISODIO_1.read_text(encoding="utf-8"))
    del data["aserciones"]
    ruta = tmp_path / "incompleto.yaml"
    ruta.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    with pytest.raises(EpisodioError, match="aserciones"):
        cargar_episodio(ruta)


def test_falla_si_sql_tiene_error_de_sintaxis(tmp_path: Path):
    data = yaml.safe_load(EPISODIO_1.read_text(encoding="utf-8"))
    data["consulta_mala"] = "SELEC * FROM no_existe"
    ruta = tmp_path / "sql_roto.yaml"
    ruta.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")

    episodio = cargar_episodio(ruta)
    with pytest.raises(EpisodioError, match="consulta_mala"):
        ejecutar_episodio(episodio)


def test_cli_genera_archivo_json_valido(tmp_path: Path):
    salida = tmp_path / "join_guion.json"
    exit_code = producir_main([str(EPISODIO_1), "--solo-guion", "--salida", str(salida)])

    assert exit_code == 0
    assert salida.exists()
    data = json.loads(salida.read_text(encoding="utf-8"))
    assert "script" in data
    assert data["script"]["title"] == "El JOIN que infla tus ingresos"


def test_dividir_en_frases_mantiene_frases_cortas():
    texto = (
        "El problema está en las filas del cruce. "
        "Ana tiene tres líneas, así que su factura de veinte mil aparece tres veces. "
        "Beto tiene una línea y aparece una vez."
    )
    frases = dividir_en_frases(texto, max_chars=56)
    assert len(frases) >= 3
    assert all(0 < len(f) <= 56 for f in frases)


@pytest.mark.parametrize(
    "ruta",
    sorted(Path("episodios").glob("*.yaml")),
    ids=lambda p: p.stem,
)
def test_todos_los_episodios_pasan_sql_y_aserciones(ruta: Path):
    episodio = cargar_episodio(ruta)
    ejecucion = ejecutar_episodio(episodio)
    validar_aserciones(episodio, ejecucion)
    payload = generar_guion(episodio, ejecucion)
    assert "script" in payload
    assert len(payload["script"]["scenes"]) == 7
