"""Tokens visuales de la aplicación, plantilla única de Plotly y hoja de estilos."""

from __future__ import annotations

import plotly.graph_objects as go
import plotly.io as pio

COLOR = {
    "primario": "#24588F",
    "marino": "#12304F",
    "texto": "#1B2733",
    "texto_secundario": "#556575",
    "superficie": "#FFFFFF",
    "borde": "#D8DFE6",
    "rejilla": "#E8ECF0",
    "sin_datos": "#D9D9D9",
    "atenuado": "#C3CDD7",
}
NIVEL_COLOR = {"Bajo": "#DADAEB", "Medio": "#9E9AC8", "Alto": "#54278F"}
# Versión para etiquetas y celdas: (fondo, texto)
NIVEL_SUAVE = {"Bajo": ("#F1F3F6", "#556575"), "Medio": ("#EFEDF7", "#5A5296"), "Alto": ("#DDD0EC", "#431C78")}
COMPONENTE_COLOR = {"R": "#24588F", "G": "#B9770E", "F": "#1B9A84"}
COMPONENTE_NOMBRE = {"R": "Nivel estimado", "G": "Gravedad reciente", "F": "Frecuencia reciente"}
OPACIDAD_MICROZONA = 0.6
FUENTE_GRAFICOS = '"Source Sans", "Source Sans Pro", sans-serif'
MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
ESCALA_CALOR = [[0, "#EEF3F8"], [0.5, "#7FA6CC"], [1, "#12304F"]]


def dia_corto(fecha_iso: str) -> str:
    """'2026-06-09' -> '9 jun' (Plotly rotula las fechas en inglés si se le dejan)."""
    _, mes, dia = str(fecha_iso)[:10].split("-")
    return f"{int(dia)} {MESES[int(mes) - 1]}"


def registrar_plantilla() -> None:
    eje = {"gridcolor": COLOR["rejilla"], "zeroline": False, "automargin": True, "linecolor": COLOR["borde"],
           "tickfont": {"color": COLOR["texto_secundario"], "size": 12},
           "title": {"standoff": 10, "font": {"size": 12, "color": COLOR["texto_secundario"]}}}  # fmt: skip
    pio.templates["seguridad"] = go.layout.Template(
        layout=go.Layout(
            font={"family": FUENTE_GRAFICOS, "color": COLOR["texto"], "size": 13},
            colorway=list(COMPONENTE_COLOR.values()),
            paper_bgcolor=COLOR["superficie"],
            plot_bgcolor=COLOR["superficie"],
            separators=", ",
            margin={"l": 8, "r": 16, "t": 8, "b": 40},
            xaxis=eje,
            yaxis=eje,
            bargap=0.35,
            legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "x": 0, "traceorder": "normal"},
            hoverlabel={"bgcolor": COLOR["marino"], "font": {"color": "#FFFFFF", "family": FUENTE_GRAFICOS}},
        )
    )
    pio.templates.default = "seguridad"


CSS = f"""
<style>
[data-testid="stMain"] {{ background: #F3F5F8; }}
[data-testid="stMainBlockContainer"] {{ max-width: 1280px; padding-top: 2.5rem; padding-bottom: 3rem; }}
[data-testid="stHeader"] {{ background: transparent; }}

/* Barra lateral */
[data-testid="stSidebarNav"]::before {{ content: "Priorización preventiva"; display: block; color: #FFFFFF;
    font: 600 1.25rem/1.2 "Source Serif", "Source Serif Pro", Georgia, serif; padding: 0 0.5rem 1.1rem;
    white-space: nowrap; }}
[data-testid="stSidebarNavLink"][aria-current="page"] {{ background: #1C4066; }}
[data-testid="stSidebar"] h3 {{ font-family: "Source Sans", sans-serif; font-size: 1rem; padding-bottom: 0.6rem; }}

/* Encabezado de página */
.encabezado {{ border-bottom: 1px solid {COLOR["borde"]}; padding-bottom: 14px; margin-bottom: 16px;
    display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 8px 24px; }}
.encabezado h1 {{ font-size: 2.1rem; line-height: 1.15; padding: 0; margin: 0; color: {COLOR["marino"]}; }}
.encabezado p {{ margin: 6px 0 0; color: {COLOR["texto_secundario"]}; }}
.encabezado .momento {{ color: {COLOR["marino"]}; font-weight: 600; white-space: nowrap; }}
[data-testid="stMain"] h3 {{ font-size: 1.2rem; color: {COLOR["marino"]}; padding: 0.2rem 0 0.7rem; }}

/* Indicadores y paneles */
[data-testid="stMetric"] {{ background: {COLOR["superficie"]}; border: 1px solid {COLOR["borde"]}; border-radius: 6px;
    padding: 14px 18px; }}
[data-testid="stMetricLabel"] p {{ color: {COLOR["texto_secundario"]}; font-size: 0.9rem; }}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {{ font-size: 1.6rem; line-height: 1.25;
    font-weight: 600; color: {COLOR["marino"]}; white-space: normal; overflow: visible; }}
[class*="st-key-panel_"] {{ background: {COLOR["superficie"]}; border: 1px solid {COLOR["borde"]};
    border-radius: 6px; padding: 16px 20px; }}

.js-plotly-plot .bglayer .bg {{ fill: #FFFFFF !important; }}
.nivel {{ border-radius: 4px; padding: 2px 10px; font-weight: 600; font-size: 0.9rem; display: inline-block; }}
.leyenda {{ padding-bottom: 10px; }}
.leyenda div {{ display: flex; align-items: center; gap: 10px; padding: 3px 0; }}
.leyenda i {{ width: 16px; height: 16px; border-radius: 3px; border: 1px solid #8C8C8C; flex: none; }}
table.lista {{ width: 100%; border-collapse: collapse; margin: 0; }}
table.lista th {{ text-align: left; font-weight: 600; font-size: 0.85rem; color: {COLOR["texto_secundario"]};
    border: 0; border-bottom: 1px solid {COLOR["borde"]}; padding: 6px 8px; }}
table.lista td {{ border: 0; border-bottom: 1px solid {COLOR["rejilla"]}; padding: 9px 8px; white-space: nowrap; }}
table.lista tr:last-child td {{ border-bottom: 0; }}
table.lista .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
</style>
"""
