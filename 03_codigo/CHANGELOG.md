# Cambios

## [1.1.1] — 2026-11-30

Cierre del código. El modelo, sus artefactos y todas las métricas no cambian (siguen siendo v1.1.0).

### Añadido
- `servicios/informe.py` y el comando `python -m seguridad_ciudadana informe`. Generan `reportes/resultados_finales.md` con todos los resultados para el informe final (datos, comparación de modelos, estabilidad, matriz de confusión, calibración, H1/HE1/HE2, importancia, ranking de ejemplo y limitaciones). `todo` lo genera al final.
- `tests/test_informe.py` (3 tests; 75 en total).
- Capturas de las 7 páginas de la app en `reportes/capturas_app/`.

### Corregido
- `pytest --collect-only`, `-m` o una corrida sin pruebas ejecutadas ya no sobrescriben `reportes/tests_resumen.json` con 0 pruebas.
- Una corrida de pytest con el mismo resultado ya no reescribe `tests_resumen.json` solo para cambiar la fecha.

### Verificado
- Una copia limpia del repositorio (sin base de datos ni modelos) reconstruye todo con `todo` en ~40 s y reproduce exactamente los mismos reportes y los mismos hashes de modelo.

## [1.1.0] — 2026-10-31

### Cambiado
- Calibración posterior de los modelos de ML con validación (ADR 0007): temperatura + sesgo por clase y desplazamientos de decisión para Medio y Alto. La regresión logística vigente pasa de marcar Alto en el 34,3 % de prueba a 22,5 % (observado 13,8 %); Macro F1 en prueba 0,418 → 0,435.
- El Macro F1 de validación de los modelos calibrados se calcula dejando un día fuera; la selección usa esa cifra.
- `predecir` toma el nivel de `predict` (incluye la regla de decisión calibrada) y guarda probabilidades calibradas, que alimentan R.

### Añadido
- `modelos/calibracion.py` (`Calibrador`, `ModeloCalibrado`), sección `calibracion` en `config.yaml`, `tests/test_calibracion.py`.
- Proporción predicha y observada por clase en las métricas; métricas `sin_calibrar` en `reportes/metricas_modelos.json`.

## [1.0.0] — 2026-10-31

Primera versión del sistema integrado (Fase 3 de /practicaspre).

### Añadido
- Paquete `seguridad_ciudadana` por capas, con la CLI `init-db`, `ingestar`, `construir`, `entrenar`, `predecir`, `priorizar` y `todo`.
- Base SQLite versionada (12 tablas, claves foráneas y triggers de recursos).
- Reconstrucción desde el CSV canónico de las microzonas (500 m), la tabla de modelado y las 18 variables de la Fase 2, verificada fila a fila.
- Línea base de persistencia, regresión logística, Random Forest y Gradient Boosting, con selección por validación, evaluación única en prueba, métricas por día y turno, IC bootstrap e importancia por permutación por grupos.
- Registro de modelos con versión, sha256 del dato, config y métricas; artefactos joblib.
- Priorización P = w1·R + w2·G + w3·F con pesos por defecto 0,5 / 0,3 / 0,2.
- App Streamlit con Inicio y 6 páginas (Ranking, Mapa, Detalle, Tablero, Recursos, Metodología).
- Tests (pytest + AppTest), ruff, documentación y 6 ADRs.
