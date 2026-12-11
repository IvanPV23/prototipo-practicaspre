"""Avisos, estados y fragmentos de interfaz."""

from __future__ import annotations

import html
import traceback

import pandas as pd
import streamlit as st
from tema import NIVEL_SUAVE

from seguridad_ciudadana.formato import fmt


def sin_base_de_datos(mensaje: str, comando: str) -> None:
    st.warning(f"{mensaje} Ejecute en la carpeta 03_codigo:")
    st.code(comando, language="bash")
    st.caption("Luego recargue esta página.")


def sin_predicciones(fecha: str, turno: str, disponibles: list[str]) -> None:
    st.info(f"No hay estimaciones para {fecha} {turno}. Fechas disponibles: {', '.join(disponibles)}")


def sin_resultados(clave_limpiar: str, al_limpiar) -> None:
    st.info("Ningún resultado con estos filtros.")
    st.button("Limpiar filtros", key=clave_limpiar, on_click=al_limpiar)


def mostrar_error(mensaje: str, error: BaseException) -> None:
    st.error(mensaje)
    with st.expander("Detalle técnico"):
        st.code("".join(traceback.format_exception(type(error), error, error.__traceback__)))


def etiqueta_nivel(nivel: str | None) -> str:
    """Nivel siempre como texto + color (nunca solo color)."""
    fondo, texto = NIVEL_SUAVE.get(nivel or "", ("#D9D9D9", "#1B2733"))
    return f'<span class="nivel" style="background:{fondo};color:{texto}">{nivel or "Sin estimación"}</span>'


def tabla_html(df: pd.DataFrame) -> str:
    """Lista corta de microzonas priorizadas: posición, zona, sector, nivel y prioridad."""
    filas = "".join(
        f'<tr><td class="num">{f.posicion}</td><td><strong>{html.escape(f.microzona_id)}</strong></td>'
        f"<td>{html.escape(f.sector)}</td><td>{etiqueta_nivel(f.nivel)}</td>"
        f'<td class="num">{fmt(f.p, 2)}</td></tr>'
        for f in df.itertuples(index=False)
    )
    return (
        '<table class="lista"><thead><tr><th class="num">#</th><th>Microzona</th><th>Sector</th>'
        f'<th>Nivel</th><th class="num">Prioridad</th></tr></thead><tbody>{filas}</tbody></table>'
    )
