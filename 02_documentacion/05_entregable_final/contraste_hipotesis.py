"""Pruebas estadísticas del contraste de hipótesis del informe final (sección 14.4).

Recalcula las predicciones de prueba de los cuatro modelos a partir de los artefactos publicados y de las variables
guardadas en la base, comprueba que el Macro F1 coincide con reportes/metricas_modelos.json y aplica:
  H1  bootstrap pareado (2 000 réplicas) de la diferencia de Macro F1, por filas y por bloques de día.
  HE1 prueba t de Welch sobre las repeticiones de la importancia por permutación (historial vs calendario).
  HE2 bondad de ajuste chi-cuadrado frente a un reparto uniforme de los registros entre celdas.
Uso (desde 03_codigo):  ..\\.venv\\Scripts\\python ..\\02_documentacion\\05_entregable_final\\contraste_hipotesis.py
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from scipy import stats

CODIGO = Path(__file__).resolve().parents[2] / "03_codigo"
SALIDA = Path(__file__).resolve().parent / "contraste_hipotesis.json"
NIV = {"Bajo": 0, "Medio": 1, "Alto": 2}


def macro_f1(y, p):
    f = []
    for c in range(3):
        tp = np.sum((y == c) & (p == c)); fp = np.sum((y != c) & (p == c)); fn = np.sum((y == c) & (p != c))
        f.append(0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f))


def main():
    con = sqlite3.connect(CODIGO / "data" / "seguridad.db")
    obs = pd.read_sql("select id, microzona_id, fecha, turno, nivel from observacion where particion='test'", con)
    feat = pd.read_sql("select f.observacion_id id, f.nombre, f.valor from feature f join observacion o on o.id=f.observacion_id "
                       "where o.particion='test'", con).pivot(index="id", columns="nombre", values="valor")
    X = obs.drop(columns="turno").set_index("id").join(feat)
    y = X["nivel"].map(NIV).to_numpy()
    ref = json.loads((CODIGO / "reportes" / "metricas_modelos.json").read_text(encoding="utf-8"))
    preds = {"persistencia": X["nivel_lag1_turno"].astype(int).to_numpy()}
    for nombre, ruta in con.execute("select nombre, ruta_artefacto from modelo where ruta_artefacto is not null"):
        art = joblib.load(CODIGO / ruta)
        est = art["estimador"] if isinstance(art, dict) and "estimador" in art else art.get("modelo", art)
        cols = art.get("features") if isinstance(art, dict) else None
        Xm = X[cols] if cols else X[ref["features_modelo"]]
        p = est.predict(Xm)
        preds[nombre] = np.array([NIV.get(v, v) for v in p], dtype=int) if p.dtype == object else p.astype(int)
    res = {"macro_f1_recalculado": {}}
    for k, p in preds.items():
        m = macro_f1(y, p)
        assert abs(m - ref["modelos"][k]["test"]["macro_f1"]) < 6e-4, (k, m)
        res["macro_f1_recalculado"][k] = round(m, 4)

    rng = np.random.default_rng(20260610)
    fechas = X["fecha"].to_numpy(); dias = np.unique(fechas); idx_dia = {d: np.where(fechas == d)[0] for d in dias}
    B = 2000
    res["H1"] = {}
    for a, b in [("random_forest", "persistencia"), ("random_forest", "regresion_logistica"),
                 ("gradient_boosting", "persistencia"), ("regresion_logistica", "persistencia")]:
        d_obs = macro_f1(y, preds[a]) - macro_f1(y, preds[b])
        filas, bloques = [], []
        n = len(y)
        for _ in range(B):
            i = rng.integers(0, n, n)
            filas.append(macro_f1(y[i], preds[a][i]) - macro_f1(y[i], preds[b][i]))
            j = np.concatenate([idx_dia[d] for d in rng.choice(dias, len(dias))])
            bloques.append(macro_f1(y[j], preds[a][j]) - macro_f1(y[j], preds[b][j]))
        filas, bloques = np.array(filas), np.array(bloques)
        res["H1"][f"{a}-{b}"] = {
            "diferencia": round(d_obs, 4),
            "ic95_filas": [round(float(np.percentile(filas, 2.5)), 4), round(float(np.percentile(filas, 97.5)), 4)],
            "p_unilateral_filas": round(float(np.mean(filas <= 0)), 4),
            "ic95_dias": [round(float(np.percentile(bloques, 2.5)), 4), round(float(np.percentile(bloques, 97.5)), 4)],
            "p_unilateral_dias": round(float(np.mean(bloques <= 0)), 4),
        }

    imp = json.loads((CODIGO / "reportes" / "importancia_permutacion.json").read_text(encoding="utf-8"))
    cfg_rep = 20  # config.yaml: evaluacion.repeticiones_permutacion
    res["HE1"] = {}
    for mod, d in imp.items():
        h, c = d["por_grupo"]["historial"], d["por_grupo"]["calendario"]
        t, p = stats.ttest_ind_from_stats(h["media"], h["desv"], cfg_rep, c["media"], c["desv"], cfg_rep, equal_var=False,
                                          alternative="greater")
        res["HE1"][mod] = {"historial": h["media"], "calendario": c["media"], "t": round(float(t), 2), "p": float(f"{p:.2e}")}
    res["HE1"]["repeticiones_supuestas"] = cfg_rep

    cel = pd.read_sql("select mz_col, mz_fila, count(*) n from incidencia where excluida=0 and fecha between '2026-05-22' and "
                      "'2026-06-04' group by 1,2", con)
    total_celdas = con.execute("select count(*) from microzona").fetchone()[0]
    conteos = np.concatenate([cel["n"].to_numpy(), np.zeros(total_celdas - len(cel))])
    chi, p = stats.chisquare(conteos)
    s = np.sort(conteos); n = len(s)
    gini = float((2 * np.arange(1, n + 1) - n - 1).dot(s) / (n * s.sum()))
    res["HE2"] = {"celdas": int(total_celdas), "registros": int(conteos.sum()), "chi2": round(float(chi), 1), "gl": int(n - 1),
                  "p": float(f"{p:.2e}"), "gini": round(gini, 3)}
    SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
