# Guía del proyecto · Priorización de patrullaje preventivo en San Juan de Miraflores

Prácticas Preprofesionales · FISI · UNMSM

**Sistema web basado en aprendizaje automático para la predicción espaciotemporal de puntos críticos y priorización de recursos de patrullaje para el apoyo a la gestión de seguridad ciudadana en San Juan de Miraflores, Lima.**

Esta guía es para el equipo: qué hay en el repositorio, por dónde empezar a estudiar, cómo abrir la aplicación y qué conviene tener claro para la exposición.

---

## 1. El proyecto en un minuto

- **Datos:** el Centro de Control de Operaciones (CCO) de la Municipalidad de San Juan de Miraflores publica como dato abierto las incidencias que atiende: 2 592 registros del 16 de mayo al 10 de junio de 2026, con fecha, hora, turno, tipo y coordenadas. Los usamos como incidencias **registradas**, no como delitos: el 74,5 % viene de las cámaras.
- **Microzonas:** dividimos el distrito en celdas de 500 m. De ellas, 86 tienen registros, y cada observación es una combinación de **microzona × fecha × turno**, con 4 644 en total.
- **Modelo:** estimamos el nivel de incidencias del turno, que es **Bajo** (0), **Medio** (1) o **Alto** (2 o más), con regresión logística, Random Forest y Gradient Boosting. Los comparamos con una línea base de persistencia, que repite el nivel del día anterior.
- **Prioridad:** ordenamos las microzonas con **P = 0,5·R + 0,3·G + 0,2·F**:
  - R es el nivel estimado.
  - G es la gravedad reciente.
  - F es la frecuencia reciente.
  - Los pesos se pueden ajustar en la app.
- **Aplicación:** una web local en Streamlit con seis páginas: Inicio, Ranking, Mapa, Detalle de microzona, Tablero y Recursos.
- **Validación temporal:** entrenamiento del 22 al 31 de mayo, validación del 1 al 4 de junio (para elegir el modelo) y prueba del 5 al 8 de junio (solo para evaluar).

## 2. Lo que se entrega

Todo está en [`02_documentacion/05_entregable_final/`](02_documentacion/05_entregable_final/):

| Archivo | Qué es |
|---|---|
| `Informe_Final_Proyecto_SJM.docx` | Informe final: Parte I (secciones 1–12, corregida) y Parte II (13–18), con anexos. El PDF se exporta desde Word antes de entregar |
| `Presentacion_Final_Proyecto_SJM.pptx` | Exposición de 21 diapositivas. **Cada diapositiva trae el guion en las notas del orador** |

Lo que falta completar a mano: integrantes y docente en la carátula del Word y en la portada de la presentación.

## 3. Ruta de estudio recomendada

Sigue este orden; con los pasos 1 a 3 ya puedes exponer.

1. **La presentación con sus notas** (unos 30 minutos). Ábrela en PowerPoint en vista Normal para leer el guion de cada diapositiva. Es el resumen de todo.
2. **El informe final**, en este orden:
   - Secciones 7 y 8: objetivos e hipótesis.
   - Sección 12: diseño y arquitectura.
   - Sección 14: resultados por objetivo y contraste de hipótesis (14.8).
   - Sección 15: discusión.
   - Secciones 16 y 17: conclusiones y recomendaciones.
3. **La aplicación funcionando** (sección 4 de esta guía). Prueba a cambiar el turno, abrir el detalle de una microzona y mover los pesos.
4. **Para profundizar en el código**, empieza por [`03_codigo/README.md`](03_codigo/README.md) y luego lee [`03_codigo/docs/arquitectura.md`](03_codigo/docs/arquitectura.md) y [`03_codigo/docs/pipeline_ml.md`](03_codigo/docs/pipeline_ml.md).
5. **Para profundizar en los datos**, lee [`02_documentacion/02_analisis/informe_analisis.md`](02_documentacion/02_analisis/informe_analisis.md), que contiene el análisis exploratorio que justifica el diseño.

## 4. Cómo abrir la aplicación (Windows)

Necesitas **Python 3.10 o superior** (al instalarlo, marca "Add python.exe to PATH"). Desde la carpeta raíz del repositorio, en PowerShell:

```powershell
python -m venv .venv
cd 03_codigo
..\.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
..\.venv\Scripts\python -m pip install -e . --no-deps
..\.venv\Scripts\python -m seguridad_ciudadana todo      # crea la base, entrena y prioriza (~1 min)
..\.venv\Scripts\streamlit run app/Inicio.py             # abre http://localhost:8501
```

- **Las siguientes veces:** basta con la última línea, desde `03_codigo`.
- **Para cerrar la app:** pulsa `Ctrl + C` en la terminal.
- **Si algo falla:** revisa la tabla "Solución de problemas" del [README del código](03_codigo/README.md).

Para comprobar que todo está bien, ejecuta `..\.venv\Scripts\python -m pytest`; deben pasar las 74 pruebas.

## 5. Mapa del repositorio

```
prototipo-practicaspre/
├── 01_alcance/                    Material de partida: enunciado del parcial, Parte I original y el Excel del CCO
├── 02_documentacion/
│   ├── 00_contexto/               Alcance del proyecto extraído de los documentos iniciales
│   ├── 01_recoleccion/            FASE 1 · Recolección de datos
│   ├── 02_analisis/               FASE 2 · Análisis exploratorio y preparación para modelar
│   ├── 04_entregable_parcial/     Examen parcial (Parte I): Word, presentación y scripts que los generan
│   ├── 05_entregable_final/       ENTREGA FINAL: informe, presentación, figuras y scripts
│   ├── INFORME_EJECUCION.md       Bitácora técnica de cómo se construyó todo (fases 1 a 3)
│   └── bitacora.md                Registro cronológico de decisiones
└── 03_codigo/                     FASE 3 · El sistema: pipeline de ML + aplicación web
```

### 5.1 `02_documentacion/01_recoleccion/`: de dónde salen los datos

| Elemento | Para qué sirve |
|---|---|
| `informe_recoleccion.md` | Fuentes evaluadas y por qué se eligió el CCO de San Juan de Miraflores |
| `decision_dataset.md` | La decisión del distrito y del conjunto de datos, con sus argumentos |
| `diccionario_fuente.md` | Qué significa cada una de las 22 columnas del CSV del CCO |
| `catalogo_fuentes.csv` | Todas las fuentes revisadas: CCO, SIDPOL, INEI y otras |
| `scripts/01_descargar.py` … `05_handoff.py` | Descargan, unifican, normalizan y perfilan los datos, en ese orden |
| `datos/procesados/` | Resultados: `incidencias_canonico.csv` (la base del sistema), `sidpol_sjm_mensual.csv` (contraste con denuncias policiales) y `poblacion_sjm.csv` |
| `datos/cartografia/limite_distrito.geojson` | Límite oficial del distrito |

Las descargas crudas (`datos/raw/`) no se suben al repositorio porque pesan demasiado; `01_descargar.py` las vuelve a bajar.

### 5.2 `02_documentacion/02_analisis/`: análisis exploratorio

| Elemento | Para qué sirve |
|---|---|
| `informe_analisis.md` / `.html` | **El documento clave de esta fase**: calidad, patrones temporales y espaciales, concentración (Gini 0,63) |
| `especificacion_modelado.md` | Qué se iba a modelar y cómo: variable objetivo, partición, variables y métricas |
| `reglas_limpieza.md` · `diccionario_datos.md` | Reglas de depuración y definición de cada variable |
| `notebooks/01_calidad` … `04_preparacion_modelado` | Los cuatro notebooks del análisis, en orden |
| `datos/` | Incidencias limpias, microzonas, tabla de modelado y métricas en JSON |

### 5.3 `03_codigo/`: el sistema

| Elemento | Para qué sirve |
|---|---|
| `README.md` | Instalación, comandos, resultados y solución de problemas |
| `config/config.yaml` | **Todos los parámetros**: tamaño de microzona, fechas de la partición, pesos de P, semillas. Para cambiar algo, se cambia aquí, no en el código |
| `src/seguridad_ciudadana/` | El paquete de Python (ver 5.4) |
| `app/` | La aplicación web: `Inicio.py`, `pages/` (las otras cinco páginas), `componentes/` (gráficos, barra lateral) y `tema.py` (colores y estilos) |
| `tests/` | Las 74 pruebas automáticas (pytest) |
| `reportes/` | Lo que produce el pipeline: métricas de modelos, importancia de variables, búsqueda de hiperparámetros y `resultados_finales.md` |
| `docs/` | Arquitectura, modelo de datos, pipeline de ML, *model card*, *data card* y las ADR (decisiones de diseño justificadas, una por archivo) |
| `data/`, `modelos/` | La base SQLite y los modelos entrenados. **No están en el repositorio**: los crea el comando `todo` |

### 5.4 Dentro de `src/seguridad_ciudadana/`, en el orden del flujo

| Carpeta | Qué hace | Paso del pipeline |
|---|---|---|
| `db/` | Esquema SQLite (`schema.sql`, 12 tablas) y repositorios, el único lugar con SQL | `init-db` |
| `ingesta/` | Carga el CSV canónico y verifica su huella sha256 | `ingestar` |
| `espacial/` | Grilla de 500 m, proyección UTM 18S y asignación de cada incidencia a su microzona | `construir` |
| `features/` | Tabla microzona × fecha × turno, con ceros, y las 17 variables calculadas solo con el pasado | `construir` |
| `modelos/` | Línea base, entrenamiento, calibración, evaluación y registro de versiones | `entrenar`, `predecir` |
| `priorizacion/` | Cálculo de R, G, F y P | `priorizar` |
| `recursos/` | Asignación de recursos sin exceder lo declarado | (lo usa la app) |
| `servicios/` | Lo que conecta todo: el pipeline completo y las consultas que hace la app | `todo` |
| `__main__.py` | La línea de comandos: `python -m seguridad_ciudadana <comando>` | — |

### 5.5 `02_documentacion/05_entregable_final/`: cómo se generó el informe

Los documentos se generan con scripts, de modo que cada cifra sale de los reportes y no se copia a mano.

| Script | Qué hace |
|---|---|
| `contraste_hipotesis.py` | Las pruebas estadísticas: bootstrap pareado (H1), t de Welch (HE1) y chi-cuadrado (HE2). Escribe `contraste_hipotesis.json` |
| `generar_figuras.py` | Figuras de resultados y capturas de la app en `figuras/` |
| `informe_parte1.py`, `informe_parte2.py`, `construir_informe_final.py` | Arman el Word a partir del informe del parcial |
| `actualizar_y_exportar.ps1` | Abre el Word, actualiza los índices y exporta el PDF (requiere Microsoft Word) |
| `construir_presentacion.js` | Genera la presentación (requiere Node.js y `pptxgenjs`) |

**Ojo:** si editas el Word a mano (por ejemplo, para poner los nombres) y luego vuelves a ejecutar estos scripts, se sobrescribe. Para cambios pequeños, edita directamente el Word o el PowerPoint.

## 6. Resultados que hay que saber

| | Resultado |
|---|---|
| **Mejor modelo en validación** (el vigente) | Regresión logística: Macro F1 de 0,480 |
| **Mejor modelo en prueba** | Random Forest: 0,448, frente a 0,432 de la línea base y 0,435 de la regresión logística |
| **H1** (un ensamble supera a los demás) | **No se acepta.** La diferencia de +0,016 no es significativa: bootstrap pareado, IC 95 % [−0,020; 0,056], p = 0,21 |
| **HE1** (el historial importa más que el calendario) | **Se acepta.** Al permutar el historial el Macro F1 cae 0,142, y al permutar el calendario 0,044 (t de Welch, p < 0,001) |
| **HE2** (las incidencias se concentran) | **Se acepta.** χ² = 2 929,7, gl = 120, p < 0,001; el 14 % de las celdas acumula el 50 % de los registros |
| **Calibración** | Sin calibrar, la regresión logística marcaba como Alto el 34,3 % de las observaciones; calibrada, el 22,5 % (el real fue 13,8 %) |
| **Fecha que muestra la app** | 9 de junio de 2026, turno mañana: 26 de 86 microzonas en nivel Alto; la primera es MZ-0036 (Sector I) |

## 7. Preguntas probables en la exposición

- **¿Por qué no se acepta H1 si Random Forest sacó más?** La ventaja es pequeña y con solo 4 días de prueba el intervalo de confianza incluye el cero: la diferencia podría ser azar. Es el mismo hallazgo de Wheeler y Steenbeek (2021).
- **¿Por qué el modelo vigente es la regresión logística y no Random Forest?** El protocolo fijaba elegir por validación, antes de mirar la prueba. Elegir con la prueba habría sesgado la evaluación.
- **¿El sistema predice delitos?** No. Estima el nivel de **incidencias registradas por el CCO**, y tres de cada cuatro vienen de cámaras. Es un apoyo; la decisión es del operador.
- **¿Qué es la "fuga de información" y cómo se evita?** Usar datos del futuro para predecir el pasado. Las 17 variables se calculan solo con fechas anteriores, y siete pruebas automáticas lo verifican.
- **¿Los recursos son reales?** No. El módulo Recursos es el "segundo nivel" previsto desde el parcial (OE6): los recursos se ingresan a mano como ejemplo, y la base de datos impide asignar más de lo declarado.
- **¿Por qué microzonas de 500 m y por turno?** Se probaron grillas de 300, 750 y 1 000 m. La de 300 m deja muy pocos casos Alto y las grandes no sirven para orientar el patrullaje. El turno marca diferencias reales: la mañana concentra el 44,6 % de los registros.
- **¿Qué falta para usarlo de verdad?** Más datos (al menos tres meses), datos de exposición (población o flujo por zona) y un piloto con operadores del CCO.

## 8. Nota sobre los reportes del código

`03_codigo/reportes/resultados_finales.md` dice "H1: Se sostiene" porque solo compara la cifra puntual. **La conclusión oficial es la del informe final (H1 no se acepta)**, que sí aplica la prueba estadística. Si te preguntan, usa la del informe.

La carpeta `.claude/` contiene la configuración de los agentes de Claude Code que se usaron para construir el proyecto; no hace falta para estudiarlo ni para ejecutarlo.
