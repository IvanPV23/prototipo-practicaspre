"""Gráficos Plotly reutilizables con los colores de los tokens."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
from tema import COLOR, COMPONENTE_COLOR, COMPONENTE_NOMBRE, NIVEL_COLOR

from seguridad_ciudadana.formato import fmt

ALTO_FILA_PX = 30
BORDE_BLANCO = {"color": "#FFFFFF", "width": 2}


def barra_composicion(df: pd.DataFrame) -> go.Figure:
    """Barra apilada horizontal con el aporte de cada componente a la prioridad de la microzona."""
    etiquetas = [f"{p}. {m}" for p, m in zip(df.posicion, df.microzona_id)]
    fig = go.Figure()
    for comp, col in (("R", "aporte_r"), ("G", "aporte_g"), ("F", "aporte_f")):
        fig.add_bar(
            y=etiquetas, x=df[col], orientation="h", name=COMPONENTE_NOMBRE[comp],
            marker={"color": COMPONENTE_COLOR[comp], "line": BORDE_BLANCO},
            hovertemplate="%{y}<br>" + COMPONENTE_NOMBRE[comp] + ": %{x:.2f}<extra></extra>",
        )  # fmt: skip
    fig.add_scatter(
        y=etiquetas, x=df.p, mode="text", text=[f" {fmt(v, 2)}" for v in df.p], textposition="middle right",
        showlegend=False, hoverinfo="skip",
    )  # fmt: skip
    fig.update_layout(barmode="stack", height=ALTO_FILA_PX * len(df) + 110, xaxis_title="Prioridad (0 a 1)",
                      xaxis_range=[0, min(1.1, float(df.p.max()) + 0.12)], yaxis_autorange="reversed",
                      yaxis_showgrid=False, margin={"t": 40})  # fmt: skip
    return fig


def barras_h(etiquetas, valores, decimales: int = 0, colores=None, alto: int = 300, maximo: float | None = None):
    """Barras horizontales rotuladas, sin eje de valores (el número va junto a la barra)."""
    valores = list(valores)
    tope = (maximo or max(valores, default=1) or 1) * 1.15
    fig = go.Figure(
        go.Bar(
            y=list(etiquetas), x=valores, orientation="h", marker_color=colores or COLOR["primario"],
            text=[fmt(v, decimales) for v in valores], textposition="outside", cliponaxis=False,
            hovertemplate="%{y}: %{text}<extra></extra>",
        )
    )  # fmt: skip
    fig.update_layout(height=alto, xaxis={"visible": False, "range": [0, tope]},
                      yaxis={"autorange": "reversed", "showgrid": False, "ticklabelstandoff": 8},
                      margin={"b": 8})  # fmt: skip
    return fig


def barras_niveles(niveles: pd.Series) -> go.Figure:
    orden = ["Alto", "Medio", "Bajo"]
    conteo = niveles.value_counts().reindex(orden, fill_value=0)
    return barras_h(orden, conteo, colores=[NIVEL_COLOR[n] for n in orden], alto=280)


def barras_probabilidad(probabilidades: dict[str, float]) -> go.Figure:
    orden = ["Alto", "Medio", "Bajo"]
    valores = [100 * probabilidades[n] for n in orden]
    fig = barras_h(orden, valores, colores=[NIVEL_COLOR[n] for n in orden], alto=210, maximo=100)
    fig.update_traces(text=[f"{fmt(v)} %" for v in valores])
    return fig


def grafico(fig: go.Figure, key: str) -> None:
    """Muestra la figura con la plantilla de la app (explícita: Streamlit no respeta el default de Plotly)."""
    fig.update_layout(template=pio.templates["seguridad"], plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
    st.plotly_chart(fig, theme=None, key=key, config={"displayModeBar": False})
