"""Detalle de microzona: ficha explicable de la prioridad sugerida (diseño §3.3)."""

import sys
from pathlib import Path

_APP = Path(__file__).resolve().parents[1]
for _ruta in (_APP, _APP.parent / "src"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))

import plotly.graph_objects as go
import streamlit as st
from componentes.avisos import mostrar_error, sin_predicciones
from componentes.contexto import barra_lateral, configurar_pagina, encabezado, panel, ranking_df, servicios
from componentes.graficos import barras_h, barras_probabilidad, grafico
from tema import COLOR, COMPONENTE_COLOR, COMPONENTE_NOMBRE, dia_corto

from seguridad_ciudadana.formato import fmt
from seguridad_ciudadana.servicios.priorizacion import SinPredicciones

configurar_pagina("Detalle de microzona")
sel = barra_lateral()
consultas = servicios()[0]
encabezado("Detalle de microzona", "Por qué tiene esa prioridad y qué se registró en la zona", sel)

try:
    ranking = ranking_df(sel.fecha, sel.turno, sel.pesos_tupla)
except SinPredicciones as error:
    sin_predicciones(error.fecha, error.turno, error.disponibles)
    st.stop()

opciones = ranking.microzona_id.tolist()  # en orden de prioridad
if st.session_state.get("microzona_sel") not in opciones:
    st.session_state["microzona_sel"] = opciones[0]
st.session_state["microzona_sel"] = st.session_state["microzona_sel"]
etiquetas = {m: f"{p}. {m} · {s}" for m, p, s in zip(ranking.microzona_id, ranking.posicion, ranking.sector)}
microzona = st.selectbox("Microzona", opciones, key="microzona_sel",
                         format_func=lambda m: etiquetas[m])  # fmt: skip

try:
    with st.spinner("Cargando ficha…"):
        det = consultas.detalle(microzona, sel.fecha, sel.turno, sel.pesos)
except Exception as error:  # noqa: BLE001
    mostrar_error("No se pudo cargar la ficha de la microzona.", error)
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Nivel estimado", det.nivel)
k2.metric("Prioridad", fmt(det.p, 2))
k3.metric("Posición", f"{det.posicion} de {det.total}")
k4.metric("Sector", det.sector)

c1, c2 = st.columns(2)
with c1, panel("det_componentes"):
    st.markdown("### Qué explica su prioridad")
    grafico(
        barras_h(
            [COMPONENTE_NOMBRE[c["componente"]] for c in det.componentes],
            [c["aporte"] for c in det.componentes],
            decimales=2,
            colores=[COMPONENTE_COLOR[c["componente"]] for c in det.componentes],
            alto=210,
        ),
        key="det_comp",
    )
with c2, panel("det_prob"):
    st.markdown("### Probabilidad de cada nivel")
    grafico(barras_probabilidad(det.probabilidades), key="det_prob")
if det.nivel_observado is not None:
    st.caption(
        f"En esta fecha y turno el CCO registró {det.conteo_observado} incidencia(s) en la zona "
        f"(nivel {det.nivel_observado.lower()})."
    )

with panel("det_serie"):
    serie = det.serie_diaria
    st.markdown(f"### Incidencias por día, últimos {len(serie)} días")
    fig = go.Figure(
        go.Scatter(x=[dia_corto(f) for f in serie.fecha], y=serie.incidencias, mode="lines+markers",
                   line={"color": COLOR["primario"], "width": 2}, marker={"size": 8}, cliponaxis=False,
                   hovertemplate="%{x}: %{y} incidencias<extra></extra>")
    )  # fmt: skip
    fig.update_layout(height=270, yaxis={"rangemode": "tozero"}, xaxis={"showgrid": False, "nticks": 11})
    grafico(fig, key="det_serie")

b1, b2 = st.columns(2)
with b1, panel("det_turno"):
    st.markdown("### Por turno")
    grafico(barras_h(det.por_turno.turno, det.por_turno.incidencias, alto=260), key="det_turno")
with b2, panel("det_tipo"):
    st.markdown("### Por tipo de incidencia")
    grafico(barras_h(det.por_tipo.tipo, det.por_tipo.incidencias, alto=260), key="det_tipo")

with panel("det_ultimas"):
    st.markdown("### Últimas incidencias registradas")
    if det.ultimas.empty:
        st.info("La microzona no tiene incidencias registradas antes de esta fecha.")
    else:
        ultimas = det.ultimas.assign(
            fecha=[dia_corto(f) for f in det.ultimas.fecha],
            hora=[str(h)[:5] for h in det.ultimas.hora],
            subtipo=[str(t).capitalize() for t in det.ultimas.subtipo],
        )
        st.dataframe(ultimas.rename(columns={"fecha": "Fecha", "hora": "Hora", "turno": "Turno", "tipo": "Tipo",
                                             "subtipo": "Detalle", "calle": "Calle"}), hide_index=True)  # fmt: skip
