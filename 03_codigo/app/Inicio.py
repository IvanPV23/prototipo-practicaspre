"""Inicio: resumen del turno seleccionado y accesos al ranking y al mapa."""

import sys
from pathlib import Path

_APP = Path(__file__).resolve().parent
for _ruta in (_APP, _APP.parent / "src"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))

import streamlit as st
from componentes.avisos import mostrar_error, sin_predicciones, tabla_html
from componentes.contexto import barra_lateral, config, configurar_pagina, encabezado, panel, ranking_df
from componentes.graficos import barras_niveles, grafico

from seguridad_ciudadana.formato import fmt
from seguridad_ciudadana.servicios.priorizacion import SinPredicciones

N_PRINCIPALES = 5

configurar_pagina("Inicio")
sel = barra_lateral()
encabezado("Resumen del turno", f"Zonas de patrullaje preventivo en {config().proyecto['distrito']}", sel)

try:
    df = ranking_df(sel.fecha, sel.turno, sel.pesos_tupla)
except SinPredicciones as error:
    sin_predicciones(error.fecha, error.turno, error.disponibles)
    st.stop()
except Exception as error:  # noqa: BLE001
    mostrar_error("No se pudo calcular el resumen.", error)
    st.stop()

lider = df.iloc[0]
k1, k2, k3 = st.columns(3)
k1.metric("Mayor prioridad sugerida", f"{lider.microzona_id} · {lider.sector}")
k2.metric("Microzonas en nivel Alto", fmt(int((df.nivel == "Alto").sum())))
k3.metric("Microzonas evaluadas", fmt(len(df)))

izq, der = st.columns([3, 2])
with izq, panel("inicio_top"):
    st.markdown("### Zonas prioritarias")
    st.markdown(tabla_html(df.head(N_PRINCIPALES)), unsafe_allow_html=True)
    e1, e2 = st.columns(2)
    e1.page_link("pages/1_Ranking.py", label="Ver ranking completo", icon=":material/format_list_numbered:")
    e2.page_link("pages/2_Mapa.py", label="Ver en el mapa", icon=":material/map:")
with der, panel("inicio_niveles"):
    st.markdown("### Microzonas por nivel estimado")
    grafico(barras_niveles(df.nivel), key="ini_niveles")
