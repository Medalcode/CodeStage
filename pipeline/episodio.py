"""Lector YAML, ejecución SQLite en memoria, validación de aserciones y generación de guion."""

from __future__ import annotations

import operator
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REQUIRED_FIELDS = (
    "titulo",
    "setup_sql",
    "consulta_mala",
    "consulta_buena",
    "aserciones",
    "narracion",
)

REQUIRED_NARRACION_KEYS = (
    "gancho",
    "consulta_mala",
    "resultado_malo",
    "explicacion",
    "consulta_buena",
    "resultado_bueno",
    "cierre",
)

OPERADORES = {
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
}

SUPPORTED_MOTORS = {"sqlite"}


class EpisodioError(Exception):
    """Error explícito en la carga, ejecución o validación de un episodio."""


@dataclass
class QueryResult:
    headers: list[str]
    rows: list[list[Any]]

    def scalar(self) -> Any:
        if not self.rows or not self.rows[0]:
            raise EpisodioError("La consulta no devolvió filas para obtener un valor escalar.")
        return self.rows[0][0]


@dataclass
class Episodio:
    slug: str
    titulo: str
    motor: str
    setup_sql: str
    consulta_mala: str
    consulta_buena: str
    aserciones: list[dict[str, Any]]
    narracion: dict[str, str]
    consulta_real: str | None = None
    consulta_detalle: str | None = None
    archivo_sql: str = "consulta.sql"
    regla_practica: str = ""
    experiencia: str = ""
    formato_moneda: list[str] = field(default_factory=list)


@dataclass
class EjecucionResult:
    mala: QueryResult
    buena: QueryResult
    real: QueryResult | None = None
    detalle: QueryResult | None = None


def formatear_clp(valor: Any) -> str:
    """Formatea un entero/número como peso chileno ($35.000)."""
    if isinstance(valor, bool):
        return str(valor)
    if isinstance(valor, int):
        return f"${valor:,}".replace(",", ".")
    if isinstance(valor, float) and valor.is_integer():
        return f"${int(valor):,}".replace(",", ".")
    return str(valor)


def _formatear_celda(columna: str, valor: Any, formato_moneda: list[str]) -> str:
    if valor is None:
        return "NULL"
    if columna in formato_moneda:
        return formatear_clp(valor)
    return str(valor)


def _formatear_filas(qr: QueryResult, formato_moneda: list[str]) -> list[list[str]]:
    return [
        [_formatear_celda(col, val, formato_moneda) for col, val in zip(qr.headers, row)]
        for row in qr.rows
    ]


def cargar_episodio(path: str | Path) -> Episodio:
    """Carga y valida estrictamente un archivo YAML de episodio."""
    ruta = Path(path)
    if not ruta.exists():
        raise EpisodioError(f"No se encontró el archivo de episodio: {ruta}")

    try:
        raw = yaml.safe_load(ruta.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise EpisodioError(f"YAML inválido en {ruta}: {exc}") from exc

    if not isinstance(raw, dict):
        raise EpisodioError(f"El episodio {ruta} debe ser un objeto YAML en la raíz.")

    faltantes = [campo for campo in REQUIRED_FIELDS if campo not in raw or raw[campo] in (None, "")]
    if faltantes:
        raise EpisodioError(
            f"Faltan campos obligatorios en {ruta}: {', '.join(faltantes)}"
        )

    motor = str(raw.get("motor", "sqlite")).strip().lower()
    if motor not in SUPPORTED_MOTORS:
        raise EpisodioError(
            f"Motor no soportado '{motor}'. Motores soportados: {', '.join(sorted(SUPPORTED_MOTORS))}"
        )

    aserciones = raw["aserciones"]
    if not isinstance(aserciones, list) or len(aserciones) == 0:
        raise EpisodioError("El campo 'aserciones' debe ser una lista no vacía.")

    narracion = raw["narracion"]
    if not isinstance(narracion, dict):
        raise EpisodioError("El campo 'narracion' debe ser un diccionario.")

    faltan_narr = [k for k in REQUIRED_NARRACION_KEYS if not str(narracion.get(k, "")).strip()]
    if faltan_narr:
        raise EpisodioError(
            f"Faltan claves obligatorias en 'narracion': {', '.join(faltan_narr)}"
        )

    return Episodio(
        slug=ruta.stem,
        titulo=str(raw["titulo"]).strip(),
        motor=motor,
        setup_sql=str(raw["setup_sql"]).strip(),
        consulta_mala=str(raw["consulta_mala"]).strip(),
        consulta_buena=str(raw["consulta_buena"]).strip(),
        consulta_real=str(raw["consulta_real"]).strip() if raw.get("consulta_real") else None,
        consulta_detalle=str(raw["consulta_detalle"]).strip() if raw.get("consulta_detalle") else None,
        archivo_sql=str(raw.get("archivo_sql", f"{ruta.stem}.sql")).strip(),
        aserciones=aserciones,
        narracion={k: str(v).strip() for k, v in narracion.items()},
        regla_practica=str(raw.get("regla_practica", "")).strip(),
        experiencia=str(raw.get("experiencia") or "").strip(),
        formato_moneda=list(raw.get("formato_moneda") or []),
    )


def _exec_query(conn: sqlite3.Connection, sql: str, etiqueta: str) -> QueryResult:
    try:
        cur = conn.execute(sql)
        headers = [desc[0] for desc in (cur.description or [])]
        rows = [list(row) for row in cur.fetchall()]
        return QueryResult(headers=headers, rows=rows)
    except sqlite3.Error as exc:
        raise EpisodioError(f"Error SQL en '{etiqueta}': {exc}") from exc


def ejecutar_episodio(episodio: Episodio) -> EjecucionResult:
    """Ejecuta el SQL del episodio en SQLite en memoria y retorna resultados reales."""
    conn = sqlite3.connect(":memory:")
    try:
        try:
            conn.executescript(episodio.setup_sql)
        except sqlite3.Error as exc:
            raise EpisodioError(f"Error SQL en 'setup_sql': {exc}") from exc

        mala = _exec_query(conn, episodio.consulta_mala, "consulta_mala")
        buena = _exec_query(conn, episodio.consulta_buena, "consulta_buena")
        real = _exec_query(conn, episodio.consulta_real, "consulta_real") if episodio.consulta_real else None
        detalle = (
            _exec_query(conn, episodio.consulta_detalle, "consulta_detalle")
            if episodio.consulta_detalle
            else None
        )
        return EjecucionResult(mala=mala, buena=buena, real=real, detalle=detalle)
    finally:
        conn.close()


def _resolver_operando(token: Any, contexto: dict[str, Any]) -> Any:
    if isinstance(token, str) and token in contexto:
        return contexto[token]
    return token


def validar_aserciones(episodio: Episodio, ejecucion: EjecucionResult) -> None:
    """Evalúa todas las aserciones declaradas en el episodio. Falla si cualquiera no se cumple."""
    contexto: dict[str, Any] = {
        "mala": ejecucion.mala.scalar(),
        "buena": ejecucion.buena.scalar(),
    }
    if ejecucion.real is not None:
        contexto["real"] = ejecucion.real.scalar()

    for idx, asercion in enumerate(episodio.aserciones, start=1):
        if not isinstance(asercion, dict):
            raise EpisodioError(f"Aserción #{idx} inválida: debe ser un objeto YAML.")
        op_str = asercion.get("operador")
        if op_str not in OPERADORES:
            raise EpisodioError(
                f"Aserción #{idx} usa un operador no soportado: {op_str!r}"
            )
        if "izquierda" not in asercion or "derecha" not in asercion:
            raise EpisodioError(
                f"Aserción #{idx} debe definir 'izquierda', 'operador' y 'derecha'."
            )

        izq = _resolver_operando(asercion["izquierda"], contexto)
        der = _resolver_operando(asercion["derecha"], contexto)
        desc = asercion.get("descripcion", f"{asercion['izquierda']} {op_str} {asercion['derecha']}")

        if not OPERADORES[op_str](izq, der):
            raise EpisodioError(
                f"Aserción fallida (#{idx} - {desc}): {izq!r} {op_str} {der!r}"
            )


def _render_texto(template: str, vars_fmt: dict[str, Any]) -> str:
    try:
        return template.format(**vars_fmt)
    except KeyError as exc:
        raise EpisodioError(f"Variable desconocida en narración: {exc}") from exc


def generar_guion(episodio: Episodio, ejecucion: EjecucionResult) -> dict[str, Any]:
    """Genera el payload JSON con la forma {'script': {...}} esperado por Remotion."""
    mala_val = ejecucion.mala.scalar()
    buena_val = ejecucion.buena.scalar()
    real_val = ejecucion.real.scalar() if ejecucion.real is not None else buena_val

    vars_fmt = {
        "real": formatear_clp(real_val) if episodio.formato_moneda else str(real_val),
        "mala": formatear_clp(mala_val) if episodio.formato_moneda else str(mala_val),
        "buena": formatear_clp(buena_val) if episodio.formato_moneda else str(buena_val),
        "real_raw": real_val,
        "mala_raw": mala_val,
        "buena_raw": buena_val,
    }

    escenas: list[dict[str, Any]] = [
        {
            "id": "s1-hook",
            "type": "hook",
            "title": episodio.titulo,
            "realLabel": "Real",
            "realValue": vars_fmt["real"],
            "fakeLabel": "Consulta mala",
            "fakeValue": vars_fmt["mala"],
            "speechText": _render_texto(episodio.narracion["gancho"], vars_fmt),
        },
        {
            "id": "s2-consulta-mala",
            "type": "sql_editor",
            "filename": episodio.archivo_sql,
            "variant": "bad",
            "codeLines": episodio.consulta_mala.splitlines(),
            "speechText": _render_texto(episodio.narracion["consulta_mala"], vars_fmt),
        },
        {
            "id": "s3-resultado-malo",
            "type": "result_table",
            "title": "Resultado consulta mala",
            "variant": "bad",
            "headers": ejecucion.mala.headers,
            "rows": _formatear_filas(ejecucion.mala, episodio.formato_moneda),
            "speechText": _render_texto(episodio.narracion["resultado_malo"], vars_fmt),
        },
    ]

    if ejecucion.detalle is not None:
        escenas.append(
            {
                "id": "s4-explicacion",
                "type": "result_table",
                "title": "Por qué pasa (filas del cruce)",
                "variant": "neutral",
                "headers": ejecucion.detalle.headers,
                "rows": _formatear_filas(ejecucion.detalle, episodio.formato_moneda),
                "speechText": _render_texto(episodio.narracion["explicacion"], vars_fmt),
            }
        )
    else:
        escenas.append(
            {
                "id": "s4-explicacion",
                "type": "sql_editor",
                "filename": episodio.archivo_sql,
                "variant": "neutral",
                "codeLines": episodio.consulta_mala.splitlines(),
                "speechText": _render_texto(episodio.narracion["explicacion"], vars_fmt),
            }
        )

    escenas.extend(
        [
            {
                "id": "s5-consulta-buena",
                "type": "sql_editor",
                "filename": episodio.archivo_sql,
                "variant": "good",
                "codeLines": episodio.consulta_buena.splitlines(),
                "speechText": _render_texto(episodio.narracion["consulta_buena"], vars_fmt),
            },
            {
                "id": "s6-resultado-bueno",
                "type": "result_table",
                "title": "Resultado corregido",
                "variant": "good",
                "headers": ejecucion.buena.headers,
                "rows": _formatear_filas(ejecucion.buena, episodio.formato_moneda),
                "speechText": _render_texto(episodio.narracion["resultado_bueno"], vars_fmt),
            },
            {
                "id": "s7-outro",
                "type": "outro",
                "title": episodio.regla_practica or episodio.titulo,
                "experiencia": episodio.experiencia,
                "speechText": _render_texto(episodio.narracion["cierre"], vars_fmt),
            },
        ]
    )

    return {
        "script": {
            "slug": episodio.slug,
            "title": episodio.titulo,
            "motor": episodio.motor,
            "scenes": escenas,
        }
    }
