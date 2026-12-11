"""Mapa: microzonas coloreadas por nivel estimado sobre OpenStreetMap (diseño §3.2)."""

import sys
from pathlib import Path

_APP = Path(__file__).resolve().parents[1]
for _ruta in (_APP, _APP.parent / "src"):
    if str(_ruta) not in sys.path:
        sys.path.insert(0, str(_ruta))

import folium
import streamlit as st
from componentes.avisos import etiqueta_nivel, mostrar_error, sin_predicciones, tabla_html
from componentes.contexto import (
    TTL_CACHE_S,
    barra_lateral,
    config,
    configurar_pagina,
    encabezado,
    panel,
    ranking_df,
    servicios,
)
from streamlit_folium import st_folium
from tema import COLOR, NIVEL_COLOR, OPACIDAD_MICROZONA

from seguridad_ciudadana.servicios.priorizacion import SinPredicciones

TOP_ETIQUETAS = 10
ATRIBUCION_OSM = '© <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>'
ALTO_MAPA_PX = 620
ZOOM_INICIAL = 13
OPACIDAD_SIN_DATOS = 0.2

configurar_pagina("Mapa")
sel = barra_lateral()
cfg = config()
encabezado("Mapa de microzonas", "Nivel de incidencias estimado para cada zona del distrito", sel)


@st.cache_data(ttl=TTL_CACHE_S, show_spinner="Preparando el mapa…")
def datos_mapa(fecha: str, turno: str, pesos: tuple[float, float, float]) -> dict:
    return servicios()[0].mapa(fecha, turno, dict(zip(("w1", "w2", "w3"), pesos)))


@st.cache_data(ttl=TTL_CACHE_S, show_spinner=False)
def limite() -> dict:
    return servicios()[0].limite_geojson()


try:
    capa = datos_mapa(sel.fecha, sel.turno, sel.pesos_tupla)
except SinPredicciones as error:
    sin_predicciones(error.fecha, error.turno, error.disponibles)
    st.stop()
except Exception as error:  # noqa: BLE001
    mostrar_error("No se pudo preparar el mapa.", error)
    st.stop()

mostrar_puntos = st.toggle("Mostrar incidencias recientes", value=False,
                           help=f"Incidencias registradas en los {cfg.app['dias_puntos_mapa']} días anteriores a la fecha.")  # fmt: skip


def estilo(feature: dict) -> dict:
    nivel = feature["properties"]["nivel"]
    if nivel not in NIVEL_COLOR:  # celda sin registros: gris claro con borde punteado para no confundirla con Bajo
        return {"fillColor": COLOR["sin_datos"], "color": "#8C8C8C", "weight": 0.5, "dashArray": "3",
                "fillOpacity": OPACIDAD_SIN_DATOS}  # fmt: skip
    return {"fillColor": NIVEL_COLOR[nivel], "color": "#5A5A5A", "weight": 0.6, "fillOpacity": OPACIDAD_MICROZONA}


centro = [sum(f["centro"][0] for f in capa["features"]) / len(capa["features"]),
          sum(f["centro"][1] for f in capa["features"]) / len(capa["features"])]  # fmt: skip
mapa = folium.Map(location=centro, zoom_start=13, tiles=None, control_scale=True)
lats = [f["centro"][0] for f in capa["features"]]
lons = [f["centro"][1] for f in capa["features"]]
mapa.fit_bounds([[min(lats), min(lons)], [max(lats), max(lons)]])  # encuadre al distrito
folium.TileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", attr=ATRIBUCION_OSM, name="Mapa base",
                 max_zoom=19).add_to(mapa)  # fmt: skip
folium.GeoJson(limite(), name="Límite distrital", style_function=lambda _: {"color": COLOR["primario"], "weight": 2.5,
               "fillOpacity": 0}).add_to(mapa)  # fmt: skip
geo = {"type": "FeatureCollection",
       "features": [{k: v for k, v in f.items() if k != "centro"} for f in capa["features"]]}  # fmt: skip
folium.GeoJson(
    geo, name="Microzonas", style_function=estilo,
    highlight_function=lambda _: {"weight": 2.5, "color": COLOR["primario"]},
    tooltip=folium.GeoJsonTooltip(fields=["id", "nivel", "p_texto", "sector"],
                                  aliases=["Microzona", "Nivel estimado", "Prioridad", "Sector"]),
).add_to(mapa)  # fmt: skip
for f in capa["features"]:
    pos = f["properties"].get("posicion")
    if pos is not None and pos <= TOP_ETIQUETAS:
        folium.Marker(
            f["centro"],
            icon=folium.DivIcon(html=f'<div style="background:{COLOR["primario"]};color:#fff;border-radius:10px;'
                                     f'width:22px;height:22px;text-align:center;font:600 12px sans-serif;'
                                     f'line-height:22px;border:1px solid #fff">{pos}</div>',
                                icon_size=(22, 22), icon_anchor=(11, 11)),
            tooltip=f"#{pos} {f['properties']['id']}",
        ).add_to(mapa)  # fmt: skip
if mostrar_puntos:
    puntos = servicios()[0].puntos_recientes(sel.fecha)
    grupo = folium.FeatureGroup(name="Incidencias históricas")
    for p in puntos.itertuples(index=False):
        folium.CircleMarker([p.lat, p.lon], radius=2.5, color="#3F3F3F", weight=0.5, fill=True, fill_opacity=0.7,
                            tooltip=f"{p.fecha} · {p.turno} · {p.tipo_corto}").add_to(grupo)  # fmt: skip
    grupo.add_to(mapa)

col_mapa, col_panel = st.columns([5, 3])
with col_mapa:
    salida = st_folium(
        mapa, height=ALTO_MAPA_PX, use_container_width=True, returned_objects=["last_active_drawing"],
        center=centro, zoom=ZOOM_INICIAL, key="mapa_microzonas",
    )  # fmt: skip

with col_panel:
    with panel("mapa_leyenda"):
        st.markdown("### Nivel estimado")
        cajas = [(NIVEL_COLOR["Alto"], "Alto: 2 o más incidencias"), (NIVEL_COLOR["Medio"], "Medio: 1 incidencia"),
                 (NIVEL_COLOR["Bajo"], "Bajo: ninguna incidencia"), (COLOR["sin_datos"], "Sin registros")]  # fmt: skip
        filas = "".join(f'<div><i style="background:{c}"></i>{t}</div>' for c, t in cajas)
        st.markdown(f'<div class="leyenda">{filas}</div>', unsafe_allow_html=True)

    elegida = (salida or {}).get("last_active_drawing") or {}
    props = elegida.get("properties") or {}
    with panel("mapa_seleccion"):
        if props.get("id", "").startswith(cfg.microzona["prefijo_activa"]):
            st.session_state["microzona_sel"] = props["id"]
            st.markdown(f"### {props['id']}")
            st.markdown(
                f"{props.get('sector')} · {etiqueta_nivel(props.get('nivel'))} · Prioridad {props.get('p_texto')}",
                unsafe_allow_html=True,
            )
            if st.button("Ver detalle", type="primary"):
                st.switch_page("pages/3_Detalle_de_microzona.py")
        elif props:
            st.caption("Esa celda no tiene registros suficientes para una estimación.")
        else:
            st.markdown("### Zonas prioritarias")
            principales = ranking_df(sel.fecha, sel.turno, sel.pesos_tupla).head(5)
            st.markdown(tabla_html(principales), unsafe_allow_html=True)
            st.caption("Haga clic en una microzona del mapa para ver sus datos.")
