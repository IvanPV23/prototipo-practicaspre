# Resultados finales: priorización preventiva en San Juan de Miraflores

Sistema v1.1.0 · modelo vigente: Regresión logística · fuente: extracto de incidencias del CCO (Municipalidad Distrital de San Juan de Miraflores, 2026).

> Documento generado automáticamente por `python -m seguridad_ciudadana todo` a partir de los reportes del pipeline. No editar a mano: copiar al informe final lo que se necesite.

> Los niveles reflejan **incidencias registradas por el CCO**, no delitos ni una condición permanente de la zona.

## 1. Datos y unidad de modelado

- Incidencias depuradas: **2 580**.
- Microzonas activas (grilla de 500 m): **86** de 121 celdas del distrito.
- Observaciones microzona × fecha × turno: **4 644** (71,1 % sin incidencias).
- Niveles: Bajo = 0 incidencias, Medio = 1, Alto = 2 o más (umbral fijado con entrenamiento: b = 1).
- La reconstrucción coincide con el análisis de la Fase 2: **sí**.

| Partición | Fechas | Observaciones | Bajo | Medio | Alto |
|---|---|---|---|---|---|
| Entrenamiento | 2026-05-22 a 2026-05-31 | 2 580 | 1 858 (72,0 %) | 480 (18,6 %) | 242 (9,4 %) |
| Validación | 2026-06-01 a 2026-06-04 | 1 032 | 756 (73,3 %) | 172 (16,7 %) | 104 (10,1 %) |
| Prueba | 2026-06-05 a 2026-06-08 | 1 032 | 686 (66,5 %) | 204 (19,8 %) | 142 (13,8 %) |

## 2. Comparación de modelos

Criterio de selección: Mejor Macro F1 en validación (entre los modelos de ML). La prueba no intervino en la selección, pero se leyó dos veces: antes (v1.0.0) y después (v1.1.0) de calibrar. Intervalos: bootstrap percentil del 95 % remuestreando días completos.

| Modelo | Macro F1 valid. | Macro F1 prueba | IC 95 % prueba | Exactitud prueba | F1 Bajo | F1 Medio | F1 Alto | % Alto predicho |
|---|---|---|---|---|---|---|---|---|
| Línea base (persistencia) | 0,439 | 0,432 | [0,416; 0,452] | 0,589 | 0,752 | 0,196 | 0,347 | 12,5 % |
| Regresión logística **(seleccionado)** | 0,480 | 0,435 | [0,406; 0,456] | 0,515 | 0,671 | 0,276 | 0,358 | 22,5 % |
| Random Forest | 0,477 | 0,448 | [0,422; 0,466] | 0,573 | 0,733 | 0,290 | 0,320 | 11,1 % |
| Gradient Boosting | 0,474 | 0,441 | [0,416; 0,465] | 0,567 | 0,727 | 0,263 | 0,333 | 11,2 % |

Proporción de Alto observada en prueba: 13,8 %.

## 3. Estabilidad en prueba: Macro F1 por día y por turno

| Modelo | vie 5 jun 2026 | sáb 6 jun 2026 | dom 7 jun 2026 | lun 8 jun 2026 |
|---|---|---|---|---|
| Línea base (persistencia) | 0,462 | 0,428 | 0,410 | 0,421 |
| Regresión logística | 0,459 | 0,399 | 0,443 | 0,412 |
| Random Forest | 0,459 | 0,438 | 0,470 | 0,408 |
| Gradient Boosting | 0,453 | 0,414 | 0,474 | 0,415 |

| Modelo | Mañana | Tarde | Noche |
|---|---|---|---|
| Línea base (persistencia) | 0,462 | 0,368 | 0,448 |
| Regresión logística | 0,415 | 0,377 | 0,454 |
| Random Forest | 0,462 | 0,380 | 0,460 |
| Gradient Boosting | 0,455 | 0,345 | 0,433 |

La variación entre días es del mismo orden que la diferencia entre modelos: con 4 días de prueba, las diferencias de pocas centésimas no son concluyentes.

## 4. Matriz de confusión en prueba: Regresión logística

Filas: nivel observado. Columnas: nivel estimado.

| Observado \ Estimado | Bajo | Medio | Alto |
|---|---|---|---|
| **Bajo** | 394 | 192 | 100 |
| **Medio** | 68 | 71 | 65 |
| **Alto** | 27 | 48 | 67 |

## 5. Efecto de la calibración posterior (ADR 0007)

La calibración se ajustó solo con validación. Corrige la sobreestimación del nivel Alto que produce el balanceo de clases.

| Modelo | Macro F1 prueba sin calibrar | Macro F1 prueba calibrado | % Alto predicho sin calibrar | % Alto predicho calibrado |
|---|---|---|---|---|
| Regresión logística | 0,418 | 0,435 | 34,3 % | 22,5 % |
| Random Forest | 0,451 | 0,448 | 22,7 % | 11,1 % |
| Gradient Boosting | 0,412 | 0,441 | 26,5 % | 11,2 % |

## 6. Contraste de hipótesis

Por el periodo corto, el contraste es descriptivo y exploratorio, como se planteó en la Parte I.

### H1: Se sostiene

*Al menos un modelo de ensamble (Random Forest o Gradient Boosting) obtiene en prueba un Macro F1 mayor que la regresión logística y que la línea base de persistencia.*

Macro F1 en prueba (modelos ajustados con train y elegidos con valid): persistencia 0.432, regresión logística 0.435, Random Forest 0.448, Gradient Boosting 0.441. El mejor ensamble (Random Forest) supera a la regresión logística y a la persistencia. Exploratorio: 4 días de prueba (1 032 filas).

**Cautela:** los intervalos del 95 % de Random Forest [0,422; 0,466] y de la persistencia [0,416; 0,452] se solapan. La hipótesis se sostiene en la cifra puntual, pero la diferencia no es concluyente con 4 días de prueba.

### HE1: Se sostiene

*Las variables de historial reciente tienen mayor importancia que las de calendario.*

Importancia por permutación sobre validación del modelo seleccionado (Regresión logística), permutando cada grupo completo: caída media del Macro F1 historial 0.142 vs calendario 0.044 (espacial 0.036, contexto 0.023). El historial supera al calendario en 3 de 3 modelos ML.

### HE2: Se sostiene

*Las incidencias registradas se concentran espacialmente en una fracción reducida de microzonas.*

Grilla 500 m, 22 may–4 jun (1 602 registros, 121 celdas que intersecan el distrito): el 14,0 % de las celdas acumula el 50 % de los registros y el 33,1 % el 80 %; Gini 0,63. Se mantiene con 300 y 750 m y por separado en entrenamiento y validación; Spearman entre ambos 0,82. Sin cámaras: Gini 0,60. Concentración del registro del CCO, no del delito; exploratorio.

## 7. Importancia por grupo de variables

Caída media del Macro F1 en validación al permutar cada grupo completo. Cuanto mayor es la caída, más depende el modelo de ese grupo.

| Modelo | Historial | Espacial (vecindad) | Calendario | Contexto del distrito |
|---|---|---|---|---|
| Regresión logística | 0,142 | 0,036 | 0,044 | 0,023 |
| Random Forest | 0,140 | 0,029 | 0,015 | 0,008 |
| Gradient Boosting | 0,122 | 0,037 | 0,032 | 0,012 |

## 8. Priorización: ejemplo para la fecha operativa (mar 9 jun 2026, turno Mañana)

P = 0,50·R + 0,30·G + 0,20·F (pesos por defecto, ajustables en la app). 26 de 86 microzonas quedan en nivel estimado Alto. Las 10 primeras posiciones:

| # | Microzona | Sector | Nivel estimado | R | G | F | P |
|---|---|---|---|---|---|---|---|
| 1 | MZ-0036 | Sector I | Alto | 0,85 | 0,45 | 0,72 | 0,70 |
| 2 | MZ-0031 | Sector II | Alto | 0,76 | 0,53 | 0,82 | 0,70 |
| 3 | MZ-0051 | Sector III | Medio | 0,48 | 0,61 | 0,75 | 0,57 |
| 4 | MZ-0042 | Sector I | Alto | 0,62 | 0,55 | 0,44 | 0,56 |
| 5 | MZ-0050 | Sector III | Alto | 0,59 | 0,55 | 0,43 | 0,55 |
| 6 | MZ-0029 | Sector I | Alto | 0,43 | 0,48 | 0,62 | 0,48 |
| 7 | MZ-0049 | Sector III | Alto | 0,48 | 0,53 | 0,39 | 0,48 |
| 8 | MZ-0056 | Sector III | Alto | 0,40 | 0,65 | 0,36 | 0,47 |
| 9 | MZ-0030 | Sector I | Alto | 0,44 | 0,50 | 0,48 | 0,47 |
| 10 | MZ-0022 | Sector I | Alto | 0,40 | 0,62 | 0,38 | 0,46 |

## 9. Figuras y capturas disponibles

**Figuras del modelo** (`03_codigo/reportes/figuras/`):

- `f1_por_dia_test.png`
- `f1_por_dia_valid.png`
- `importancia_permutacion.png`
- `matrices_confusion_test.png`
- `matrices_confusion_valid.png`

**Capturas de la aplicación** (`03_codigo/reportes/capturas_app/`):

- `01_Inicio.png`
- `02_Ranking.png`
- `03_Mapa.png`
- `04_Detalle_de_microzona.png`
- `05_Tablero.png`
- `06_Recursos.png`
- `07_Metodologia.png`

## 10. Limitaciones

- Periodo muy corto (18 días utilizables: 10 train / 4 valid / 4 test): métricas exploratorias y de alta varianza; ver Macro F1 por día y por turno e intervalos bootstrap en reportes/metricas_por_dia_turno.json.
- IC 95 % (bootstrap por bloques de día) del Macro F1 en prueba del modelo seleccionado: [0.406, 0.456].
- Desplazamiento de distribución: la proporción de Alto sube de 9,4 % (train) a 10,1 % (valid) y 13,8 % (test); validación no tiene fin de semana y prueba incluye sábado, domingo y el feriado del 7 jun.
- 9 y 10 jun están censurados en la fuente: la fecha operativa (9 jun) se predice con historia hasta el 8 jun y no puede evaluarse; las fechas de prueba se muestran en la app como demostración.
- lag7_turno nulo solo el 22 may (258 filas): imputado fila a fila con media7_turno (sin fuga).
- feriado es constante en train y valid: se conserva en la tabla y en la BD pero no entra al estimador.
- El objetivo mide incidencias registradas por el CCO (≈3/4 por cámaras), no delitos; no usar para etiquetar zonas.
- Los recursos del módulo de segundo nivel son ilustrativos (ingresados a mano), no datos de la municipalidad.
- El modelo vigente se ajustó solo con train y se calibró solo con valid (no se reentrenó con train+valid) para que la cifra de prueba corresponda exactamente al artefacto publicado.
- Calibración posterior con validación (ADR 0007): la proporción de Alto predicha en prueba pasa de 34,3 % sin calibrar a 22,5 % (observada 13,8 %). La calibración se decidió solo con validación, pero la prueba ya se había leído una vez con v1.0.0: esta es su segunda lectura y debe interpretarse con esa cautela.
- El Macro F1 de validación de los modelos calibrados se calcula dejando un día fuera (cada día con un calibrador ajustado en los otros tres), para no premiar el ajuste en la misma validación que elige el modelo.

## 11. Cómo reproducir

Desde `03_codigo`, con el entorno virtual de la raíz:

```powershell
..\.venv\Scripts\python -m seguridad_ciudadana todo   # datos, modelos, reportes y este documento
..\.venv\Scripts\python -m pytest                     # pruebas automáticas
..\.venv\Scripts\streamlit run app/Inicio.py          # aplicación web
```

Pruebas automáticas: 74 de 74 pasan. El pipeline es determinista: una copia limpia del repositorio reproduce las mismas cifras.
