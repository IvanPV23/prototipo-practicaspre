"""Ranking: microzonas ordenadas por prioridad sugerida P para la fecha y turno elegidos (diseño §3.1)."""

import sys
from pathlib import Path

_APP = Path(__file__).resolve().parents[1]
for _ruta in (_APP, _APP.parent / "src"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))

import streamlit as st
from componentes.avisos import mostrar_error, sin_predicciones, sin_resultados
from componentes.contexto import barra_lateral, config, configurar_pagina, encabezado, panel, ranking_df
from componentes.graficos import barra_composicion, grafico
from tema import COMPONENTE_NOMBRE, NIVEL_SUAVE

from seguridad_ciudadana.formato import fmt
from seguridad_ciudadana.servicios.priorizacion import SinPredicciones

configurar_pagina("Ranking")
sel = barra_lateral()
cfg = config()
encabezado("Ranking de prioridad", "Microzonas ordenadas según la prioridad de patrullaje sugerida", sel)

try:
    df = ranking_df(sel.fecha, sel.turno, sel.pesos_tupla)
except SinPredicciones as error:
    sin_predicciones(error.fecha, error.turno, error.disponibles)
    st.stop()
except Exception as error:  # noqa: BLE001
    mostrar_error("No se pudo calcular el ranking.", error)
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("Microzonas evaluadas", fmt(len(df)))
k2.metric("En nivel Alto", fmt(int((df.nivel == "Alto").sum())))
k3.metric("Mayor prioridad sugerida", f"{df.iloc[0].microzona_id} · {df.iloc[0].sector}")
opciones_top = [int(x) for x in cfg.app["opciones_top"]] + [len(df)]
sectores = ["Todos", *sorted(df.sector.unique())]


def _limpiar_filtros() -> None:
    st.session_state["filtro_sector"] = "Todos"


f1, f2, f3 = st.columns(3, vertical_alignment="bottom")
top = f1.selectbox("Mostrar", opciones_top, index=opciones_top.index(int(cfg.app["top_por_defecto"])),
                   format_func=lambda n: "Todas" if n == len(df) else f"Primeras {n}")  # fmt: skip
sector = f2.selectbox("Sector", sectores, key="filtro_sector")
filtrado = df if sector == "Todos" else df[df.sector == sector]
vista = filtrado.head(top)

csv = vista.assign(fecha=sel.fecha, turno=sel.turno)[
    ["posicion", "microzona_id", "sector", "nivel", "p_bajo", "p_medio", "p_alto", "r", "g", "f", "w1", "w2", "w3", "p",
     "fecha", "turno"]
].to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")  # fmt: skip
f3.download_button("Descargar en CSV", csv, file_name=f"ranking_{sel.fecha}_{sel.turno}.csv", mime="text/csv",
                   width="stretch")  # fmt: skip

if vista.empty:
    sin_resultados("limpiar_ranking", _limpiar_filtros)
    st.stop()

tabla = vista.assign(
    **{
        "#": vista.posicion,
        "Microzona": vista.microzona_id,
        "Sector": vista.sector,
        "Nivel estimado": vista.nivel,
        "Prioridad": [fmt(v, 2) for v in vista.p],
        COMPONENTE_NOMBRE["G"]: [fmt(v, 2) for v in vista.g],
        COMPONENTE_NOMBRE["F"]: [fmt(v, 2) for v in vista.f],
    }
)[["#", "Microzona", "Sector", "Nivel estimado", "Prioridad", COMPONENTE_NOMBRE["G"], COMPONENTE_NOMBRE["F"]]]


def _estilo_nivel(nivel: str) -> str:
    fondo, texto = NIVEL_SUAVE.get(nivel, ("#D9D9D9", "#1B2733"))
    return f"background-color: {fondo}; color: {texto}"


estilo = tabla.style.map(_estilo_nivel, subset=["Nivel estimado"])
with panel("ranking_tabla"):
    evento = st.dataframe(estilo, hide_index=True, on_select="rerun", selection_mode="single-row", key="tabla_ranking",
                          column_config={"#": st.column_config.NumberColumn(width="small")})  # fmt: skip
    filas = evento.selection.rows if evento and hasattr(evento, "selection") else []
    if filas and filas[0] < len(vista):
        elegido = vista.iloc[filas[0]].microzona_id
        st.session_state["microzona_sel"] = elegido
        if st.button(f"Ver detalle de {elegido}", type="primary"):
            st.switch_page("pages/3_Detalle_de_microzona.py")
    else:
        st.caption("Seleccione una fila para abrir el detalle de la microzona.")

with panel("ranking_composicion"):
    st.markdown("### Qué explica la prioridad de cada microzona")
    grafico(barra_composicion(vista), key="comp")
