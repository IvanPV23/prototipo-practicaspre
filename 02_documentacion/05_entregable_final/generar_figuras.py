"""Figuras del informe final (Parte II) a partir de los reportes del pipeline, sin cifras escritas a mano.

También regenera la figura de arquitectura de la Parte I con las seis páginas actuales de la aplicación y copia
las capturas de la aplicación. Uso (desde la raíz del proyecto):
    .venv/Scripts/python.exe 02_documentacion/05_entregable_final/generar_figuras.py <carpeta_capturas>
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "figuras"
REPORTES = RAIZ / "03_codigo" / "reportes"
PRIMARIO, SECUNDARIO, TERCIARIO, MORADO = "#1F4E79", "#6A8EAE", "#B7C9D9", "#54278F"
TEXTO, GRIS = "#1A1A1A", "#5A5A5A"
MODELOS = {
    "persistencia": ("Línea base (persistencia)", TERCIARIO),
    "regresion_logistica": ("Regresión logística", SECUNDARIO),
    "random_forest": ("Random Forest", PRIMARIO),
    "gradient_boosting": ("Gradient Boosting", MORADO),
}
DIAS = {"2026-06-05": "vie 5 jun", "2026-06-06": "sáb 6 jun", "2026-06-07": "dom 7 jun", "2026-06-08": "lun 8 jun"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
COMA = FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ","))
METRICAS = json.loads((REPORTES / "metricas_modelos.json").read_text(encoding="utf-8"))


def guardar(fig, nombre: str) -> None:
    fig.savefig(SALIDA / nombre, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def comparacion_modelos() -> None:
    """Macro F1 en validación y en prueba, con el intervalo bootstrap del 95 % por bloques de día en prueba."""
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    claves = list(MODELOS)[::-1]
    for i, k in enumerate(claves):
        m = METRICAS["modelos"][k]
        ic = m["test"]["bootstrap"]["global_por_bloques_de_dia"]
        t = m["test"]["macro_f1"]
        ax.plot([ic["ic_inf"], ic["ic_sup"]], [i, i], color=MODELOS[k][1], lw=2.2, solid_capstyle="round")
        ax.scatter(t, i, s=70, color=MODELOS[k][1], zorder=3, edgecolor="white", linewidth=1.5)
        ax.scatter(m["valid"]["macro_f1"], i, s=55, facecolor="white", edgecolor=GRIS, linewidth=1.3, zorder=3, marker="D")
        ax.text(t, i + 0.2, f"{t:.3f}".replace(".", ","), ha="center", va="bottom", fontsize=8.5, color=TEXTO)
    ax.set_yticks(range(len(claves)), [MODELOS[k][0] for k in claves])
    ax.xaxis.set_major_formatter(COMA)
    ax.set_xlim(0.39, 0.50)
    ax.set_ylim(-0.5, 3.55)
    ax.set_xlabel("Macro F1")
    ax.grid(axis="x", color="#E5E5E5", lw=0.8)
    ax.set_axisbelow(True)
    ax.scatter([], [], s=60, color=GRIS, label="Prueba (5–8 jun), con IC 95 %")
    ax.scatter([], [], s=50, facecolor="white", edgecolor=GRIS, marker="D", label="Validación (1–4 jun)")
    ax.legend(frameon=False, fontsize=8, loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=2)
    guardar(fig, "fig_comparacion_modelos.png")


def f1_por_dia() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ancho = 0.2
    x = np.arange(len(DIAS))
    for j, (k, (nombre, color)) in enumerate(MODELOS.items()):
        por_dia = METRICAS["modelos"][k]["test"]["bootstrap"]["por_dia_filas"]
        v = [por_dia[d]["macro_f1"] for d in DIAS]
        err = np.array([[por_dia[d]["macro_f1"] - por_dia[d]["ic_inf"] for d in DIAS],
                        [por_dia[d]["ic_sup"] - por_dia[d]["macro_f1"] for d in DIAS]])
        ax.bar(x + (j - 1.5) * ancho, v, ancho - 0.02, color=color, label=nombre, yerr=err,
               error_kw={"elinewidth": 0.8, "capsize": 2, "ecolor": GRIS})
    ax.set_xticks(x, list(DIAS.values()))
    ax.set_ylim(0, 0.7)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ",")))
    ax.set_ylabel("Macro F1")
    ax.grid(axis="y", color="#E5E5E5", lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7.5, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    guardar(fig, "fig_f1_por_dia.png")


def importancia_grupos() -> None:
    imp = json.loads((REPORTES / "importancia_permutacion.json").read_text(encoding="utf-8"))
    grupos = {"historial": "Historial de la microzona", "espacial": "Vecindad", "calendario": "Calendario",
              "contexto": "Contexto del distrito"}
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    y = np.arange(len(grupos))[::-1]
    alto = 0.26
    for j, k in enumerate(["regresion_logistica", "random_forest", "gradient_boosting"]):
        nombre, color = MODELOS[k]
        med = [imp[k]["por_grupo"][g]["media"] for g in grupos]
        de = [imp[k]["por_grupo"][g]["desv"] for g in grupos]
        ax.barh(y + (1 - j) * alto, med, alto - 0.03, xerr=de, color=color, label=nombre,
                error_kw={"elinewidth": 0.8, "capsize": 2, "ecolor": GRIS})
    ax.set_yticks(y, list(grupos.values()))
    ax.xaxis.set_major_formatter(COMA)
    ax.set_xlabel("Caída media del Macro F1 en validación al permutar el grupo")
    ax.grid(axis="x", color="#E5E5E5", lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    guardar(fig, "fig_importancia_grupos.png")


def calibracion() -> None:
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    claves = ["regresion_logistica", "random_forest", "gradient_boosting"]
    x = np.arange(len(claves))
    sin = [METRICAS["modelos"][k]["sin_calibrar"]["test"]["proporcion_predicha"]["Alto"] * 100 for k in claves]
    con = [METRICAS["modelos"][k]["test"]["proporcion_predicha"]["Alto"] * 100 for k in claves]
    obs = METRICAS["modelos"]["regresion_logistica"]["test"]["proporcion_observada"]["Alto"] * 100
    ax.bar(x - 0.18, sin, 0.34, color=TERCIARIO, label="Sin calibrar")
    ax.bar(x + 0.18, con, 0.34, color=PRIMARIO, label="Calibrado")
    for xi, a, b in zip(x, sin, con):
        ax.text(xi - 0.18, a + 0.6, f"{a:.1f} %".replace(".", ","), ha="center", fontsize=8)
        ax.text(xi + 0.18, b + 0.6, f"{b:.1f} %".replace(".", ","), ha="center", fontsize=8)
    ax.axhline(obs, color=MORADO, lw=1.2, ls="--", label=f"Observado en prueba: {obs:.1f} %".replace(".", ","))
    ax.set_xticks(x, [MODELOS[k][0] for k in claves])
    ax.set_ylabel("Observaciones estimadas\nen nivel Alto (%)")
    ax.set_ylim(0, 40)
    ax.set_xlim(-0.5, 2.5)
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    guardar(fig, "fig_calibracion.png")


def arquitectura() -> None:
    """La figura de la Parte I mencionaba la página Metodología, que ya no forma parte de la aplicación."""
    ruta = RAIZ / "02_documentacion" / "04_entregable_parcial" / "generar_figuras.py"
    spec = importlib.util.spec_from_file_location("figuras_parte1", ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SALIDA = SALIDA
    original = mod.caja

    def caja(ax, x, y, w, h, texto, *a, **k):
        return original(ax, x, y, w, h, texto.replace("\nRecursos · Metodología", "\nRecursos"), *a, **k)

    mod.caja = caja
    mod.arquitectura()


def capturas(origen: Path) -> None:
    """Copia las capturas de las seis páginas y prepara recortes sin la barra lateral para el cuerpo del informe."""
    for png in sorted(origen.glob("0*.png")):
        shutil.copy(png, SALIDA / f"app_{png.name}")
        with Image.open(png) as im:
            im.crop((340, 40, im.width - 40, im.height - 10)).save(SALIDA / f"app_recorte_{png.name}")


if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    comparacion_modelos()
    f1_por_dia()
    importancia_grupos()
    calibracion()
    arquitectura()
    if len(sys.argv) > 1:
        capturas(Path(sys.argv[1]))
    print("OK", sorted(p.name for p in SALIDA.glob("*.png")))
