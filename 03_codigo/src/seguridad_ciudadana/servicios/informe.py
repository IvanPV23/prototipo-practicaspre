"""Genera `reportes/resultados_finales.md`: los resultados del proyecto listos para el informe final.

Todo sale de los reportes del pipeline (métricas, importancia, verificación, resultado de la Fase 3), del
handoff de la Fase 2 (HE2) y de la base de datos (ranking de la fecha operativa). No hay cifras escritas a mano:
si cambian los datos o la configuración, `python -m seguridad_ciudadana todo` regenera el documento.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..config import Config
from ..dominio import MODELOS, NIVELES, NOMBRE_LEGIBLE_MODELO, TURNOS
from ..formato import fecha_larga, fmt, pct

ARCHIVO_INFORME = "resultados_finales.md"
ETIQUETA_RESULTADO = {
    "se_sostiene": "Se sostiene",
    "no_se_sostiene": "No se sostiene",
    "no_concluyente": "No concluyente",
}
GRUPOS = ("historial", "espacial", "calendario", "contexto")


def _json(ruta: Path) -> Any:
    return json.loads(ruta.read_text(encoding="utf-8"))


def _f3(valor: float) -> str:
    return fmt(valor, 3)


def _tabla(encabezado: list[str], filas: list[list[str]]) -> list[str]:
    lineas = ["| " + " | ".join(encabezado) + " |", "|" + "|".join("---" for _ in encabezado) + "|"]
    lineas += ["| " + " | ".join(f) + " |" for f in filas]
    return [*lineas, ""]


def _ic(evaluacion: dict[str, Any]) -> str:
    ic = evaluacion["bootstrap"]["global_por_bloques_de_dia"]
    return f"[{_f3(ic['ic_inf'])}; {_f3(ic['ic_sup'])}]"


def _seccion_datos(cfg: Config, verif: dict[str, Any]) -> list[str]:
    dist = verif["distribucion_por_particion"]["obtenido"]
    filas = []
    for nombre, clave in (("Entrenamiento", "train"), ("Validación", "valid"), ("Prueba", "test")):
        ini, fin = getattr(cfg.particion, clave)
        n = sum(dist[clave].values())
        filas.append(
            [nombre, f"{ini} a {fin}", fmt(n)]
            + [f"{fmt(dist[clave][k])} ({pct(100 * dist[clave][k] / n)})" for k in NIVELES]
        )
    return [
        "## 1. Datos y unidad de modelado",
        "",
        f"- Incidencias depuradas: **{fmt(verif['incidencias_limpias']['obtenido'])}**.",
        f"- Microzonas activas (grilla de {fmt(cfg.microzona['tamano_m'])} m): "
        f"**{verif['microzonas_activas']['obtenido']}** de {verif['celdas_distrito']['obtenido']} celdas del distrito.",
        f"- Observaciones microzona × fecha × turno: **{fmt(verif['filas_tabla']['obtenido'])}** "
        f"({pct(verif['pct_ceros'])} sin incidencias).",
        "- Niveles: Bajo = 0 incidencias, Medio = 1, Alto = 2 o más "
        f"(umbral fijado con entrenamiento: b = {fmt(verif['umbral_b']['obtenido'])}).",
        "- La reconstrucción coincide con el análisis de la Fase 2: "
        + ("**sí**." if verif.get("coincide_con_handoff") else "**no** (ver verificacion_construccion.json)."),
        "",
        *_tabla(["Partición", "Fechas", "Observaciones", "Bajo", "Medio", "Alto"], filas),
    ]


def _seccion_desempeno(metricas: dict[str, Any]) -> list[str]:
    m, sel = metricas["modelos"], metricas["seleccionado"]
    filas = []
    for nombre in MODELOS:
        v, t = m[nombre]["valid"], m[nombre]["test"]
        legible = NOMBRE_LEGIBLE_MODELO[nombre] + (" **(seleccionado)**" if nombre == sel else "")
        filas.append([
            legible, _f3(v["macro_f1"]), _f3(t["macro_f1"]), _ic(t), _f3(t["exactitud"]),
            *(_f3(t["por_clase"][k]["f1"]) for k in NIVELES),
            pct(100 * t["proporcion_predicha"]["Alto"]),
        ])  # fmt: skip
    observado = pct(100 * m[sel]["test"]["proporcion_observada"]["Alto"])
    return [
        "## 2. Comparación de modelos",
        "",
        f"Criterio de selección: {metricas['criterio']}. La prueba no intervino en la selección, "
        "pero se leyó dos veces: antes (v1.0.0) y después (v1.1.0) de calibrar. "
        "Intervalos: bootstrap percentil del 95 % remuestreando días completos.",
        "",
        *_tabla(
            [
                "Modelo",
                "Macro F1 valid.",
                "Macro F1 prueba",
                "IC 95 % prueba",
                "Exactitud prueba",
                "F1 Bajo",
                "F1 Medio",
                "F1 Alto",
                "% Alto predicho",
            ],
            filas,
        ),  # fmt: skip
        f"Proporción de Alto observada en prueba: {observado}.",
        "",
    ]


def _seccion_por_dia_turno(metricas: dict[str, Any]) -> list[str]:
    m = metricas["modelos"]
    dias = list(m["persistencia"]["test"]["por_dia"])
    filas_dia = [[NOMBRE_LEGIBLE_MODELO[n], *(_f3(m[n]["test"]["por_dia"][d]) for d in dias)] for n in MODELOS]
    filas_turno = [[NOMBRE_LEGIBLE_MODELO[n], *(_f3(m[n]["test"]["por_turno"][t]) for t in TURNOS)] for n in MODELOS]
    return [
        "## 3. Estabilidad en prueba: Macro F1 por día y por turno",
        "",
        *_tabla(["Modelo", *(fecha_larga(d) for d in dias)], filas_dia),
        *_tabla(["Modelo", *TURNOS], filas_turno),
        "La variación entre días es del mismo orden que la diferencia entre modelos: con 4 días de prueba, "
        "las diferencias de pocas centésimas no son concluyentes.",
        "",
    ]


def _seccion_confusion(metricas: dict[str, Any]) -> list[str]:
    sel = metricas["seleccionado"]
    t = metricas["modelos"][sel]["test"]
    filas = [[f"**{real}**", *(fmt(v) for v in fila)] for real, fila in zip(t["etiquetas"], t["matriz_confusion"])]
    return [
        f"## 4. Matriz de confusión en prueba: {NOMBRE_LEGIBLE_MODELO[sel]}",
        "",
        "Filas: nivel observado. Columnas: nivel estimado.",
        "",
        *_tabla(["Observado \\ Estimado", *t["etiquetas"]], filas),
    ]


def _seccion_calibracion(metricas: dict[str, Any]) -> list[str]:
    filas = []
    for nombre in ("regresion_logistica", "random_forest", "gradient_boosting"):
        datos = metricas["modelos"][nombre]
        if "sin_calibrar" not in datos:
            continue
        crudo, cal = datos["sin_calibrar"]["test"], datos["test"]
        filas.append([
            NOMBRE_LEGIBLE_MODELO[nombre], _f3(crudo["macro_f1"]), _f3(cal["macro_f1"]),
            pct(100 * crudo["proporcion_predicha"]["Alto"]), pct(100 * cal["proporcion_predicha"]["Alto"]),
        ])  # fmt: skip
    if not filas:
        return []
    return [
        "## 5. Efecto de la calibración posterior (ADR 0007)",
        "",
        "La calibración se ajustó solo con validación. Corrige la sobreestimación del nivel Alto que produce "
        "el balanceo de clases.",
        "",
        *_tabla(
            [
                "Modelo",
                "Macro F1 prueba sin calibrar",
                "Macro F1 prueba calibrado",
                "% Alto predicho sin calibrar",
                "% Alto predicho calibrado",
            ],
            filas,
        ),  # fmt: skip
    ]


def _seccion_hipotesis(metricas: dict[str, Any], handoff2: dict[str, Any]) -> list[str]:
    m = metricas["modelos"]
    hip = {**metricas["hipotesis"], **handoff2.get("hipotesis", {})}
    enunciados = {
        "H1": "Al menos un modelo de ensamble (Random Forest o Gradient Boosting) obtiene en prueba un Macro F1 "
        "mayor que la regresión logística y que la línea base de persistencia.",
        "HE1": "Las variables de historial reciente tienen mayor importancia que las de calendario.",
        "HE2": "Las incidencias registradas se concentran espacialmente en una fracción reducida de microzonas.",
    }
    ensambles = ("random_forest", "gradient_boosting")
    mejor = max(ensambles, key=lambda n: m[n]["test"]["macro_f1"])
    ic_mejor = m[mejor]["test"]["bootstrap"]["global_por_bloques_de_dia"]
    ic_base = m["persistencia"]["test"]["bootstrap"]["global_por_bloques_de_dia"]
    notas = {}
    if ic_mejor["ic_inf"] <= ic_base["ic_sup"]:
        notas["H1"] = (
            f"**Cautela:** los intervalos del 95 % de {NOMBRE_LEGIBLE_MODELO[mejor]} {_ic(m[mejor]['test'])} "
            f"y de la persistencia {_ic(m['persistencia']['test'])} se solapan. La hipótesis se sostiene en la cifra "
            "puntual, pero la diferencia no es concluyente con 4 días de prueba."
        )
    lineas = ["## 6. Contraste de hipótesis", "",
              "Por el periodo corto, el contraste es descriptivo y exploratorio, como se planteó en la Parte I.", ""]  # fmt: skip
    for clave in ("H1", "HE1", "HE2"):
        if clave not in hip:
            continue
        lineas += [
            f"### {clave}: {ETIQUETA_RESULTADO.get(hip[clave]['resultado'], hip[clave]['resultado'])}",
            "",
            f"*{enunciados[clave]}*",
            "",
            hip[clave]["evidencia"],
            "",
        ]
        if clave in notas:
            lineas += [notas[clave], ""]
    return lineas


def _seccion_importancia(importancia: dict[str, Any]) -> list[str]:
    filas = [
        [NOMBRE_LEGIBLE_MODELO[n], *(_f3(imp["por_grupo"][g]["media"]) for g in GRUPOS)]
        for n, imp in importancia.items()
    ]
    return [
        "## 7. Importancia por grupo de variables",
        "",
        "Caída media del Macro F1 en validación al permutar cada grupo completo. Cuanto mayor es la caída, "
        "más depende el modelo de ese grupo.",
        "",
        *_tabla(["Modelo", "Historial", "Espacial (vecindad)", "Calendario", "Contexto del distrito"], filas),
    ]


def _seccion_ranking(cfg: Config) -> list[str]:
    from .priorizacion import ServicioPriorizacion

    servicio = ServicioPriorizacion(cfg)
    fecha, turno = cfg.fecha_operativa, TURNOS[0]
    ranking = servicio.ranking(fecha, turno)
    pesos = servicio.pesos_por_defecto()
    altos = sum(f.nivel == "Alto" for f in ranking)
    filas = [
        [str(f.posicion), f.microzona_id, f.sector, f.nivel, *(fmt(v, 2) for v in (f.r, f.g, f.f, f.p))]
        for f in ranking[:10]
    ]
    return [
        f"## 8. Priorización: ejemplo para la fecha operativa ({fecha_larga(fecha)}, turno {turno})",
        "",
        f"P = {fmt(pesos['w1'], 2)}·R + {fmt(pesos['w2'], 2)}·G + {fmt(pesos['w3'], 2)}·F (pesos por defecto, "
        f"ajustables en la app). {altos} de {len(ranking)} microzonas quedan en nivel estimado Alto. "
        "Las 10 primeras posiciones:",
        "",
        *_tabla(["#", "Microzona", "Sector", "Nivel estimado", "R", "G", "F", "P"], filas),
    ]


def _seccion_figuras(cfg: Config) -> list[str]:
    rep = cfg.rutas.reportes
    lineas = ["## 9. Figuras y capturas disponibles", ""]
    for carpeta, titulo in (("figuras", "Figuras del modelo"), ("capturas_app", "Capturas de la aplicación")):
        archivos = sorted((rep / carpeta).glob("*.png")) if (rep / carpeta).exists() else []
        if archivos:
            lineas += [f"**{titulo}** (`03_codigo/reportes/{carpeta}/`):", ""]
            lineas += [f"- `{a.name}`" for a in archivos]
            lineas.append("")
    return lineas


def _seccion_limitaciones(resultado: dict[str, Any]) -> list[str]:
    return ["## 10. Limitaciones", "", *(f"- {a}" for a in resultado.get("advertencias", [])), ""]


def _seccion_reproducir(resultado: dict[str, Any]) -> list[str]:
    tests = resultado.get("tests", {})
    return [
        "## 11. Cómo reproducir",
        "",
        "Desde `03_codigo`, con el entorno virtual de la raíz:",
        "",
        "```powershell",
        "..\\.venv\\Scripts\\python -m seguridad_ciudadana todo   # datos, modelos, reportes y este documento",
        "..\\.venv\\Scripts\\python -m pytest                     # pruebas automáticas",
        "..\\.venv\\Scripts\\streamlit run app/Inicio.py          # aplicación web",
        "```",
        "",
        f"Pruebas automáticas: {tests.get('pasados', 0)} de {tests.get('total', 0)} pasan. "
        "El pipeline es determinista: una copia limpia del repositorio reproduce las mismas cifras.",
        "",
    ]


def generar_informe(cfg: Config, destino: Path | None = None) -> Path:
    """Escribe el informe en `destino` (por defecto reportes/resultados_finales.md) y devuelve la ruta."""
    rep = cfg.rutas.reportes
    metricas = _json(rep / "metricas_modelos.json")
    importancia = _json(rep / "importancia_permutacion.json")
    verif = _json(rep / "verificacion_construccion.json")
    resultado = _json(rep / "resultado_fase3.json")
    handoff2 = _json(cfg.rutas.handoff_fase2)
    sel = metricas["seleccionado"]
    lineas = [
        f"# Resultados finales: {cfg.proyecto['nombre'].lower()} en {cfg.proyecto['distrito']}",
        "",
        f"Sistema v{cfg.proyecto['version_sistema']} · modelo vigente: {NOMBRE_LEGIBLE_MODELO[sel]} · "
        f"fuente: {cfg.proyecto['fuente_cita']}.",
        "",
        "> Documento generado automáticamente por `python -m seguridad_ciudadana todo` a partir de los reportes "
        "del pipeline. No editar a mano: copiar al informe final lo que se necesite.",
        "",
        "> Los niveles reflejan **incidencias registradas por el CCO**, no delitos ni una condición permanente "
        "de la zona.",
        "",
        *_seccion_datos(cfg, verif),
        *_seccion_desempeno(metricas),
        *_seccion_por_dia_turno(metricas),
        *_seccion_confusion(metricas),
        *_seccion_calibracion(metricas),
        *_seccion_hipotesis(metricas, handoff2),
        *_seccion_importancia(importancia),
        *_seccion_ranking(cfg),
        *_seccion_figuras(cfg),
        *_seccion_limitaciones(resultado),
        *_seccion_reproducir(resultado),
    ]
    ruta = destino or rep / ARCHIVO_INFORME
    ruta.write_text("\n".join(lineas), encoding="utf-8")
    return ruta
