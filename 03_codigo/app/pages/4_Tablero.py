"""Tablero: panorama de las incidencias registradas por el CCO."""

import sys
from pathlib import Path

_APP = Path(__file__).resolve().parents[1]
for _ruta in (_APP, _APP.parent / "src"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))

import plotly.graph_objects as go
import streamlit as st
from componentes.avisos import mostrar_error
from componentes.contexto import TTL_CACHE_S, barra_lateral, config, configurar_pagina, encabezado, panel, servicios
from componentes.graficos import barras_h, grafico
from tema import COLOR, ESCALA_CALOR, dia_corto

from seguridad_ciudadana.formato import fmt

configurar_pagina("Tablero")
barra_lateral()
cfg = config()
encabezado("Tablero de incidencias", f"Incidencias registradas por el CCO en {cfg.proyecto['distrito']}")


@st.cache_data(ttl=TTL_CACHE_S, show_spinner="Calculando indicadores…")
def datos() -> dict:
    return servicios()[0].tablero()


try:
    t = datos()
except Exception as error:  # noqa: BLE001
    mostrar_error("No se pudo calcular el tablero.", error)
    st.stop()

k, serie, tipos = t["kpis"], t["serie"], t["por_tipo"].sort_values("incidencias", ascending=False)
c1, c2, c3 = st.columns(3)
c1.metric("Incidencias registradas", fmt(k["total"]))
c2.metric("Promedio diario", fmt(k["promedio_diario"], 1))
c3.metric("Periodo", f"{dia_corto(serie.fecha.min())} al {dia_corto(serie.fecha.max())}")

with panel("tab_serie"):
    st.markdown("### Incidencias por día")
    incompletos = set(cfg.datos["fechas_censuradas"])
    colores = [COLOR["atenuado"] if f in incompletos else COLOR["primario"] for f in serie.fecha]
    fig = go.Figure(go.Bar(x=[dia_corto(f) for f in serie.fecha], y=serie.incidencias, marker_color=colores,
                           hovertemplate="%{x}: %{y} incidencias<extra></extra>"))  # fmt: skip
    fig.update_layout(height=300, xaxis={"showgrid": False, "nticks": 13})
    grafico(fig, key="tab_serie")
    st.caption("En gris, los días con registro incompleto.")

a, b = st.columns(2)
with a, panel("tab_calor"):
    st.markdown("### Promedio de incidencias por día y turno")
    calor = t["calor"]
    fh = go.Figure(go.Heatmap(z=calor.values, x=list(calor.columns), y=list(calor.index), colorscale=ESCALA_CALOR,
                              xgap=2, ygap=2, showscale=False, texttemplate="%{z:.0f}",
                              hovertemplate="%{y}, %{x}: %{z:.1f}<extra></extra>"))  # fmt: skip
    fh.update_layout(height=340, xaxis={"side": "top", "showgrid": False},
                     yaxis={"autorange": "reversed", "showgrid": False}, margin={"t": 32, "b": 8})  # fmt: skip
    grafico(fh, key="tab_calor")
with b, panel("tab_tipos"):
    st.markdown("### Incidencias por tipo")
    grafico(barras_h(tipos.tipo_corto, tipos.incidencias, alto=340), key="tab_tipos")
