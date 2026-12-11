"""Configuración de página, servicios cacheados y barra lateral global (fecha, turno, pesos)."""

from __future__ import annotations

import html
import traceback
from dataclasses import dataclass

import streamlit as st
from tema import COMPONENTE_NOMBRE, CSS, registrar_plantilla

from componentes.avisos import mostrar_error, sin_base_de_datos
from seguridad_ciudadana.config import Config, cargar_config
from seguridad_ciudadana.dominio import TURNOS
from seguridad_ciudadana.formato import fecha_larga
from seguridad_ciudadana.priorizacion.calculo import normalizar_pesos
from seguridad_ciudadana.servicios.consultas import ServicioConsultas
from seguridad_ciudadana.servicios.priorizacion import ServicioPriorizacion
from seguridad_ciudadana.servicios.recursos import ServicioRecursos

CLAVES_PESO = ("w1", "w2", "w3")
TTL_CACHE_S = 300


@dataclass(frozen=True)
class Seleccion:
    fecha: str
    turno: str
    pesos: dict[str, float]

    @property
    def pesos_tupla(self) -> tuple[float, float, float]:
        return tuple(round(self.pesos[k], 4) for k in CLAVES_PESO)  # type: ignore[return-value]


@st.cache_resource(show_spinner=False)
def config() -> Config:
    return cargar_config()


@st.cache_resource(show_spinner=False)
def servicios() -> tuple[ServicioConsultas, ServicioPriorizacion, ServicioRecursos]:
    cfg = config()
    return ServicioConsultas(cfg), ServicioPriorizacion(cfg), ServicioRecursos(cfg)


def configurar_pagina(titulo: str) -> None:
    st.set_page_config(page_title=f"{titulo} · Priorización preventiva", page_icon=":material/shield:", layout="wide")
    registrar_plantilla()
    st.markdown(CSS, unsafe_allow_html=True)


def encabezado(titulo: str, descripcion: str, sel: Seleccion | None = None) -> None:
    """Título de página con su descripción y, si aplica, la fecha y el turno que se están viendo."""
    momento = "" if sel is None else f'<div class="momento">{fecha_larga(sel.fecha)} · Turno {sel.turno.lower()}</div>'
    st.markdown(
        f'<div class="encabezado"><div><h1>{html.escape(titulo)}</h1><p>{html.escape(descripcion)}</p></div>{momento}</div>',
        unsafe_allow_html=True,
    )


def panel(clave: str):
    """Contenedor blanco con borde (estilo .st-key-panel_* de tema.CSS)."""
    return st.container(key=f"panel_{clave}")


def verificar_estado() -> bool:
    """Si falta la base o el pipeline, muestra el comando exacto y detiene la página."""
    try:
        estado = servicios()[0].estado()
    except Exception as error:  # noqa: BLE001 - se muestra al usuario en lenguaje llano
        mostrar_error("No se pudo abrir la configuración o la base de datos.", error)
        st.stop()
    if not estado.listo:
        sin_base_de_datos(estado.mensaje, estado.comando)
        st.stop()
    return True


@st.cache_data(ttl=TTL_CACHE_S, show_spinner=False)
def fechas_disponibles() -> dict[str, list[str]]:
    return servicios()[1].fechas_disponibles()


def _persistir_widgets() -> None:
    """Streamlit borra el estado de un widget al cambiar de página; reasignarlo lo conserva entre páginas."""
    for clave in ("fecha_sel", "turno_sel", *CLAVES_PESO):
        if clave in st.session_state:
            st.session_state[clave] = st.session_state[clave]


def _restablecer_pesos() -> None:
    for k, v in config().priorizacion["pesos"].items():
        st.session_state[k] = float(v)


def barra_lateral() -> Seleccion:
    """Controles globales: fecha, turno, criterios de prioridad y fecha de corte de los datos."""
    verificar_estado()
    cfg = config()
    consultas = servicios()[0]
    meta = consultas.metadatos()
    fechas = fechas_disponibles()
    _persistir_widgets()
    if st.session_state.get("fecha_sel") not in fechas:
        st.session_state["fecha_sel"] = meta.fecha_operativa if meta.fecha_operativa in fechas else max(fechas)
    if st.session_state.get("turno_sel") not in TURNOS:
        st.session_state["turno_sel"] = TURNOS[0]
    for k, v in cfg.priorizacion["pesos"].items():
        st.session_state.setdefault(k, float(v))

    with st.sidebar:
        st.markdown("### Planificación")

        def rotulo(f: str) -> str:
            return f"{fecha_larga(f)} (próximo día)" if f == meta.fecha_operativa else fecha_larga(f)

        st.selectbox("Fecha", list(fechas), key="fecha_sel", format_func=rotulo)
        st.selectbox("Turno", list(TURNOS), key="turno_sel")
        with st.expander("Criterios de prioridad"):
            for k, comp in zip(CLAVES_PESO, ("R", "G", "F")):
                st.slider(COMPONENTE_NOMBRE[comp], 0.0, 1.0, step=0.05, key=k)
            crudos = {k: float(st.session_state[k]) for k in CLAVES_PESO}
            if sum(crudos.values()) <= 0:
                st.warning("Todos los criterios están en 0; se usan los valores por defecto.")
                pesos = meta.pesos_por_defecto
            else:
                pesos = normalizar_pesos(crudos)
            st.button("Restablecer", on_click=_restablecer_pesos, width="stretch")
        st.caption(f"Datos del CCO hasta el {fecha_larga(meta.fecha_corte_datos)}")
    return Seleccion(st.session_state["fecha_sel"], st.session_state["turno_sel"], pesos)


@st.cache_data(ttl=TTL_CACHE_S, show_spinner="Calculando ranking…")
def ranking_df(fecha: str, turno: str, pesos: tuple[float, float, float]):
    return servicios()[1].ranking_df(fecha, turno, dict(zip(CLAVES_PESO, pesos)))


def detalle_tecnico(error: BaseException) -> str:
    return "".join(traceback.format_exception(type(error), error, error.__traceback__))
