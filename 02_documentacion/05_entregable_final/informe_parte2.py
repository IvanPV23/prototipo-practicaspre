"""Contenido de la Parte II del informe final: secciones 13 (implementación) y 14 (resultados)."""

from __future__ import annotations

from informe_parte1 import BUS, CCO, FIG, IMP, NOMBRE, H, M, Numerador, n, p_valor, parrafo, parte, pct, tabla, titulo, vineta
from informe_parte1 import nota


def seccion13(img, num: Numerador) -> list:
    rl, rf, gb = BUS["regresion_logistica"], BUS["random_forest"], BUS["gradient_boosting"]
    return [
        parte("PARTE II. IMPLEMENTACIÓN, RESULTADOS Y CONCLUSIONES"),
        titulo("13. Implementación de la solución", 1),
        parrafo("El sistema diseñado en la sección 12 se implementó como un paquete de Python (seguridad_ciudadana) "
                "con dos puntos de entrada: una línea de comandos que ejecuta el pipeline por lotes y una aplicación "
                "web en Streamlit que consulta sus resultados. Todo se ejecuta en una computadora personal con "
                "Windows, sin tarjeta gráfica: el entrenamiento de los tres modelos, con su búsqueda de "
                "hiperparámetros y su calibración, tarda unos 40 segundos, y la predicción y la priorización, menos "
                "de un segundo."),
        titulo("13.1 Herramientas y lenguajes utilizados", 2),
        parrafo("La Tabla 6 resume las herramientas empleadas. Las versiones están fijadas en el archivo "
                "requirements.txt del repositorio para que el sistema se pueda reinstalar con los mismos resultados."),
        num.leyenda("Tabla", "Herramientas y versiones utilizadas en la implementación"),
        tabla(["Herramienta", "Versión", "Uso en el proyecto"], [
            ["Python", "3.10", "Lenguaje de todo el sistema"],
            ["pandas y NumPy", "2.3 y 2.2", "Limpieza, tabla de modelado y variables"],
            ["Shapely y pyproj", "2.1 y 3.7", "Límite distrital, grilla UTM 18S y asignación de microzonas"],
            ["scikit-learn", "1.7", "Regresión logística, Random Forest, Gradient Boosting y métricas"],
            ["SciPy", "1.15", "Ajuste de la calibración posterior y pruebas estadísticas"],
            ["SQLite", "3", "Base de datos local (12 tablas)"],
            ["Streamlit", "1.65", "Aplicación web de seis páginas"],
            ["Folium y Plotly", "0.20 y 7.1", "Mapa sobre OpenStreetMap y gráficos interactivos"],
            ["pytest y Ruff", "—", "74 pruebas automáticas y estilo de código"],
            ["Git y GitHub", "—", "Control de versiones"],
        ], [2600, 1500, 4926], ["left", "center", "left"]),
        nota("Elaboración propia. La biblioteca scikit-learn se describe en Pedregosa et al. (2011); Random Forest, "
             "en Breiman (2001), y Gradient Boosting, en Friedman (2001)."),
        titulo("13.2 Preparación de los datos", 2),
        parrafo("La preparación se ejecuta con el comando python -m seguridad_ciudadana todo y sigue los pasos de "
                "la sección 12.2:"),
        vineta("**Ingesta y verificación.** Se lee el CSV oficial del CCO y se comprueba su huella sha256 antes de "
               "procesarlo; si el archivo cambia, el pipeline se detiene. De las 22 columnas de la fuente se descartan "
               "las que se conocen después del evento: estado final, fecha y hora de cierre, tiempo de respuesta y "
               "nivel asignado por el operador."),
        vineta("**Limpieza.** De los 2 592 registros se excluyen 12 que caen a más de 150 m del límite distrital, y "
               "quedan 2 580 incidencias. El ubigeo de la fuente (150141) se corrige a 150133, y el sector se conserva "
               "solo como referencia porque falta en el 20,9 % de los registros."),
        vineta("**Gravedad.** Cada tipo de incidencia recibe un valor de 1 a 5 (Tabla 7), que alimenta el componente "
               "G de la prioridad. La escala es un supuesto de diseño y se puede modificar en el archivo de "
               "configuración."),
        vineta("**Microzonas y tabla de modelado.** Las coordenadas se proyectan a UTM 18S y se asignan a una grilla "
               "de 500 m: 121 celdas tocan el distrito y 86 tienen registros en entrenamiento. La tabla de modelado "
               "tiene 4 644 filas (86 microzonas × 18 días × 3 turnos), incluidas las combinaciones sin incidencias, "
               "y 17 variables calculadas solo con fechas anteriores (Tabla 5)."),
        vineta("**Partición.** Entrenamiento del 22 al 31 de mayo, validación del 1 al 4 de junio y prueba del 5 al "
               "8 de junio (Tabla 4). La prueba no interviene en ninguna decisión de diseño ni de selección."),
        num.leyenda("Tabla", "Escala de gravedad asignada a los tipos de incidencia del CCO"),
        tabla(["Tipo de incidencia", "Registros", "Gravedad", "Criterio"], [
            ["Presuntamente delictivas", "51", "5", "Conducta presuntamente delictiva; activa a la PNP"],
            ["Presuntas faltas", "618", "4", "Afecta a terceros, con menor entidad que un delito"],
            ["Presuntas infracciones", "1 347", "3", "Infracción administrativa que afecta la convivencia"],
            ["Infraestructura y riesgo", "265", "2", "Riesgo situacional sin conducta imputada"],
            ["Operativos, ayuda y apoyo, y acontecimientos especiales", "299", "1", "Actividad o servicio de la municipalidad"],
        ], [3100, 1100, 1100, 3726], ["left", "center", "center", "left"]),
        nota(CCO[:-1] + "; registros tras la depuración (2 580)."),
        titulo("13.3 Desarrollo de los módulos", 2),
        parrafo("**Modelos.** Se entrenaron la regresión logística multinomial, Random Forest (Breiman, 2001) y "
                "Gradient Boosting (Friedman, 2001) con el periodo de entrenamiento, y sus hiperparámetros se eligieron "
                "por el Macro F1 de validación (Tabla 8). La regresión logística y Random Forest usan pesos de clase "
                "balanceados, y Gradient Boosting recibe pesos de muestra equivalentes. Después se ajustó a cada modelo "
                "la calibración posterior de la sección 12.4, solo con validación; en la regresión logística, la "
                f"temperatura resultó de {n(rl['calibracion']['temperatura'], 2)}. Cada modelo se guarda como un archivo "
                "versionado, con la huella de los datos y de la configuración que lo produjeron, y se registra en la "
                "base de datos. La línea base de persistencia se calcula con la misma tabla."),
        num.leyenda("Tabla", "Búsqueda de hiperparámetros con el periodo de validación"),
        tabla(["Modelo", "Combinaciones evaluadas", "Hiperparámetros elegidos", "Macro F1 en validación, sin calibrar"], [
            ["Regresión logística", str(len(rl["candidatos"])), f"C = {n(rl['mejores_parametros']['C'], 0)}",
             n(rl["mejor_macro_f1_valid"])],
            ["Random Forest", str(len(rf["candidatos"])),
             f"{rf['mejores_parametros']['n_estimators']} árboles, profundidad {rf['mejores_parametros']['max_depth']}, "
             f"hoja mínima {rf['mejores_parametros']['min_samples_leaf']}", n(rf["mejor_macro_f1_valid"])],
            ["Gradient Boosting", str(len(gb["candidatos"])),
             f"{gb['mejores_parametros']['n_estimators']} árboles, tasa {n(gb['mejores_parametros']['learning_rate'], 2)}, "
             f"profundidad {gb['mejores_parametros']['max_depth']}", n(gb["mejor_macro_f1_valid"])],
        ], [2200, 1600, 3400, 1826], ["left", "center", "left", "center"]),
        nota("Elaboración propia a partir de reportes/busqueda_hiperparametros.json. El Macro F1 de validación de los "
             "modelos ya calibrados se presenta en la Tabla 12."),
        parrafo("**Priorización.** Para cada microzona, fecha y turno se calculan R, G y F según la sección 12.5 y se "
                "guarda la prioridad P con los pesos por defecto. La aplicación vuelve a calcular P cuando el operador "
                "cambia los pesos, sin ejecutar de nuevo el modelo."),
        parrafo("**Base de datos.** La base SQLite tiene 12 tablas: fuente de datos, tipos de incidencia, incidencias, "
                "microzonas, observaciones, variables, modelos, predicciones, prioridades, recursos disponibles, "
                "asignaciones y ejecuciones del pipeline. Las claves foráneas permiten rastrear cada predicción hasta "
                "el modelo y los datos que la produjeron, y dos disparadores rechazan una asignación que supere los "
                "recursos declarados."),
        parrafo("**Aplicación web.** La aplicación sigue una arquitectura por capas (páginas, servicios y "
                "repositorios) y solo lee la base de datos y el modelo vigente. La barra lateral permite elegir la "
                "fecha, el turno y los pesos de la prioridad, y todas las páginas comparten esa selección. La Tabla 9 "
                "resume las páginas y su función."),
        num.leyenda("Tabla", "Páginas de la aplicación web"),
        tabla(["Página", "Qué muestra", "Figura"], [
            ["Inicio", "Resumen del turno: microzona de mayor prioridad, número de microzonas en nivel Alto, las cinco "
             "primeras del ranking y su distribución por nivel", "8"],
            ["Ranking", "Microzonas ordenadas por P, con filtro por sector, descarga en CSV y gráfico del aporte de "
             "R, G y F", "5"],
            ["Mapa", "Microzonas coloreadas por nivel estimado sobre OpenStreetMap, con las diez primeras numeradas "
             "y, como opción, las incidencias recientes", "6"],
            ["Detalle de microzona", "Aporte de cada componente, probabilidad de cada nivel, serie de 21 días, "
             "incidencias por turno y por tipo, y últimos registros", "4"],
            ["Tablero", "Incidencias por día, promedio por día de la semana y turno, e incidencias por tipo", "9"],
            ["Recursos", "Registro de la disponibilidad del turno y asignación manual a microzonas", "10"],
        ], [2000, 6000, 1026], ["left", "left", "center"]),
        nota("Elaboración propia. La página Recursos indica que sus datos son ilustrativos y se ingresan a mano."),
        titulo("13.4 Pantallas principales", 2),
        parrafo("Las figuras 4 a 6 de la sección 12 muestran el detalle de microzona, el ranking y el mapa. Las "
                "figuras 8 a 10 muestran las páginas de inicio, tablero y recursos. Todas corresponden al 9 de junio de "
                "2026, turno mañana, que es la fecha operativa del extracto: el día siguiente al último día completo."),
        num.leyenda("Figura", "Página de inicio: resumen del turno"),
        img.figura(FIG / "app_recorte_01_Inicio.png", "Página de inicio de la aplicación", 0.7),
        nota("Captura del prototipo (9 de junio de 2026, turno mañana)."),
        num.leyenda("Figura", "Tablero de incidencias registradas"),
        img.figura(FIG / "app_recorte_05_Tablero.png", "Tablero de incidencias", 0.58),
        nota("Captura del prototipo. En gris, los días con registro incompleto (9 y 10 de junio)."),
        num.leyenda("Figura", "Página de recursos de patrullaje"),
        img.figura(FIG / "app_recorte_06_Recursos.png", "Página de recursos", 0.7),
        nota("Captura del prototipo. Los recursos son ilustrativos y se ingresan a mano; no provienen de la municipalidad."),
        titulo("13.5 Pruebas realizadas", 2),
        parrafo("El sistema tiene 74 pruebas automáticas escritas con pytest, y todas pasan (Tabla 10). Además de "
                "comprobar que cada módulo funciona, verifican tres propiedades que sostienen la validez de los "
                "resultados: que ninguna variable use información posterior a la fecha que se estima, que la "
                "partición temporal coincida con la del análisis sin solaparse y que dos entrenamientos con la misma "
                "semilla produzcan las mismas métricas y predicciones. El código también pasa la revisión de estilo de "
                "Ruff sin observaciones."),
        num.leyenda("Tabla", "Pruebas automáticas por módulo"),
        tabla(["Módulo", "Pruebas", "Qué se verifica"], [
            ["Ingesta", "5", "Conteos iguales a los de la recolección, identificadores únicos, columnas posteriores al "
             "evento excluidas y huella sha256"],
            ["Partición", "5", "Periodos contiguos y sin solapamiento; días de arranque e incompletos fuera del objetivo"],
            ["Tabla de modelado", "6", "Incluye ceros; filas = microzonas × fechas × 3; coincide con el análisis exploratorio"],
            ["No fuga de información", "7", "Las variables de una fecha no cambian al alterar datos de esa fecha o posteriores"],
            ["Modelos y calibración", "10", "Cuatro modelos registrados y uno vigente elegido por validación; calibración sin usar la prueba"],
            ["Reproducibilidad", "4", "Con la misma semilla se obtienen las mismas métricas y predicciones"],
            ["Priorización", "6", "R, G, F y P entre 0 y 1; pesos normalizados; orden correcto en un caso construido a mano"],
            ["Base de datos y recursos", "12", "Tablas y restricciones; no se puede asignar más de lo disponible"],
            ["Servicios e informe", "10", "Contrato del ranking y de las consultas; informe generado desde los reportes"],
            ["Aplicación web", "9", "Cada página carga sin errores; el ranking cambia con el turno y los filtros responden"],
            ["Total", "74", "Pasan 74 de 74"],
        ], [2300, 900, 5826], ["left", "center", "left"]),
        nota("Elaboración propia a partir de la ejecución de pytest sobre el repositorio del proyecto."),
    ]


def seccion14(img, num: Numerador) -> list:
    mod = M["modelos"]
    filas_comp = []
    for k in ["persistencia", "regresion_logistica", "random_forest", "gradient_boosting"]:
        v, t = mod[k]["valid"], mod[k]["test"]
        ic = t["bootstrap"]["global_por_bloques_de_dia"]
        nombre = NOMBRE[k] + (" (vigente)" if k == M["seleccionado"] else "")
        filas_comp.append([nombre, n(v["macro_f1"]), n(t["macro_f1"]), f"[{n(ic['ic_inf'])}; {n(ic['ic_sup'])}]",
                           n(t["exactitud"]), n(t["por_clase"]["Bajo"]["f1"]), n(t["por_clase"]["Medio"]["f1"]),
                           n(t["por_clase"]["Alto"]["f1"]), pct(t["proporcion_predicha"]["Alto"])])
    cm = mod["regresion_logistica"]["test"]["matriz_confusion"]
    alto_rec = cm[2][2] / sum(cm[2])
    alto_prec = cm[2][2] / sum(r[2] for r in cm)
    h1a, h1b = H["H1"]["random_forest-persistencia"], H["H1"]["random_forest-regresion_logistica"]
    he1, he2 = H["HE1"]["regresion_logistica"], H["HE2"]
    g = IMP["regresion_logistica"]["por_grupo"]
    sc = {k: mod[k]["sin_calibrar"]["test"] for k in ["regresion_logistica", "random_forest", "gradient_boosting"]}
    return [
        titulo("14. Resultados", 1),
        parrafo("Los resultados se presentan en el orden de los objetivos específicos de la sección 7.2, y al final se "
                "contrastan las hipótesis. Todas las cifras provienen de los reportes que genera el pipeline y se "
                "pueden reproducir con el repositorio (Anexo D)."),
        titulo("14.1 Calidad y cobertura de los datos (objetivo específico 1)", 2),
        parrafo("El extracto del CCO resultó completo en los campos que usa el modelo, pero con una cobertura temporal "
                "corta y no homogénea (Tabla 11). El contraste con el SIDPOL mostró que mayo y junio de 2026 están "
                "dentro de la variación habitual del distrito y que el aumento del registro del CCO en junio responde a "
                "la ampliación de las cámaras y no a una mayor incidencia (sección 10.3)."),
        num.leyenda("Tabla", "Indicadores de calidad y cobertura de los datos del CCO"),
        tabla(["Indicador", "Resultado"], [
            ["Registros del extracto / incidencias tras la depuración", "2 592 / 2 580"],
            ["Registros con coordenadas, fecha y hora completas", "100 %"],
            ["Registros dentro del límite distrital", "98,8 %"],
            ["Turno coherente con la hora / duplicados / datos personales", "100 % / 0 / 0"],
            ["Registros sin sector asignado", "20,9 %"],
            ["Días del extracto / días utilizables para modelar", "26 / 18"],
            ["Registros provenientes de cámaras", "74,5 %"],
            ["Distancia de mayo y junio de 2026 a la media mensual del SIDPOL (12 meses)", "+0,68 y −0,18 desviaciones estándar"],
        ], [6000, 3026], ["left", "center"]),
        nota(CCO[:-1] + " y del SIDPOL (Ministerio del Interior, 2026)."),
        titulo("14.2 Microzonas y variables (objetivo específico 2)", 2),
        parrafo("La grilla de 500 m produjo 86 microzonas activas y una tabla de 4 644 observaciones, de las cuales el "
                "71,1 % no tiene incidencias. Las 17 variables se calcularon solo con información anterior a cada "
                "fecha, como lo verifican las siete pruebas de no fuga. La importancia por permutación sobre validación "
                "muestra que el historial de la microzona es el grupo de variables más útil en los tres modelos: al "
                f"permutarlo, el Macro F1 de la regresión logística cae {n(g['historial']['media'])}, frente a "
                f"{n(g['calendario']['media'])} del calendario, {n(g['espacial']['media'])} de la vecindad y "
                f"{n(g['contexto']['media'])} del contexto del distrito (Figura 11). Las variables individuales más "
                "importantes son la suma de incidencias del mismo turno en los últimos tres días y la suma de la "
                "microzona en los últimos siete."),
        num.leyenda("Figura", "Importancia por permutación de cada grupo de variables"),
        img.figura(FIG / "fig_importancia_grupos.png", "Importancia por grupo de variables", 0.9),
        nota("Elaboración propia a partir del periodo de validación (1 al 4 de junio). Las barras de error indican una "
             "desviación estándar en 20 repeticiones de la permutación."),
        titulo("14.3 Desempeño de los modelos (objetivo específico 3)", 2),
        parrafo("La Tabla 12 compara los cuatro modelos. En validación, la regresión logística obtuvo el mayor Macro F1 "
                f"({n(mod['regresion_logistica']['valid']['macro_f1'])}) y, según el protocolo fijado antes de evaluar, "
                "es el modelo vigente de la aplicación. En prueba, el mejor fue Random Forest "
                f"({n(mod['random_forest']['test']['macro_f1'])}), seguido de Gradient Boosting "
                f"({n(mod['gradient_boosting']['test']['macro_f1'])}), la regresión logística "
                f"({n(mod['regresion_logistica']['test']['macro_f1'])}) y la línea base de persistencia "
                f"({n(mod['persistencia']['test']['macro_f1'])}). Los intervalos de confianza del 95 % se superponen "
                "(Figura 12), y el orden de los modelos cambia de un día a otro (Figura 13): con cuatro días de prueba, "
                "diferencias de una o dos centésimas no son concluyentes."),
        num.leyenda("Tabla", "Desempeño de los modelos en validación y en prueba"),
        tabla(["Modelo", "Macro F1 valid.", "Macro F1 prueba", "IC 95 % prueba", "Exact. prueba", "F1 Bajo",
               "F1 Medio", "F1 Alto", "% Alto est."], filas_comp,
              [1900, 820, 820, 1500, 850, 700, 760, 700, 976], ["left"] + ["center"] * 8),
        nota(CCO[:-1] + ". Validación: 1 al 4 de junio; prueba: 5 al 8 de junio (1 032 observaciones cada una). El "
             "intervalo es un bootstrap percentil que remuestrea días completos (2 000 réplicas). Exact.: exactitud; % Alto "
             "est.: proporción de observaciones estimadas en nivel Alto (en prueba, el 13,8 % fue de nivel Alto)."),
        num.leyenda("Figura", "Macro F1 de los modelos en validación y en prueba"),
        img.figura(FIG / "fig_comparacion_modelos.png", "Comparación de Macro F1 entre modelos", 0.9),
        nota(CCO[:-1] + ". Las líneas indican el intervalo de confianza del 95 % en prueba."),
        num.leyenda("Figura", "Macro F1 por día en el periodo de prueba"),
        img.figura(FIG / "fig_f1_por_dia.png", "Macro F1 por día en prueba", 0.9),
        nota(CCO[:-1] + ". Las barras de error son intervalos bootstrap del 95 % que remuestrean las observaciones de "
             "cada día."),
        parrafo("La matriz de confusión del modelo vigente (Tabla 13) muestra que el nivel Bajo se reconoce bien y que "
                f"el modelo detecta el {pct(alto_rec, 0)} de los casos de nivel Alto, con una precisión de "
                f"{pct(alto_prec, 0)}. El nivel Medio, que corresponde a una sola incidencia en el turno, es el más "
                "difícil de distinguir, porque la diferencia entre una y dos incidencias depende en buena parte del azar."),
        num.leyenda("Tabla", "Matriz de confusión del modelo vigente (regresión logística) en prueba"),
        tabla(["Nivel observado", "Estimado Bajo", "Estimado Medio", "Estimado Alto", "Total"],
              [[nv] + [str(x) for x in fila] + [str(sum(fila))] for nv, fila in zip(["Bajo", "Medio", "Alto"], cm)],
              [2426, 1650, 1650, 1650, 1650]),
        nota(CCO[:-1] + "; 5 al 8 de junio de 2026."),
        parrafo("La calibración posterior cumplió su propósito de no sobreestimar el nivel Alto (Figura 14). Sin "
                "calibrar, los modelos marcaban como Alto entre el "
                f"{pct(min(s['proporcion_predicha']['Alto'] for s in sc.values()))} y el "
                f"{pct(max(s['proporcion_predicha']['Alto'] for s in sc.values()))} de las observaciones de prueba, "
                "cuando la proporción real fue de 13,8 %. Calibrados, Random Forest y Gradient Boosting quedan cerca de "
                f"la proporción observada ({pct(mod['random_forest']['test']['proporcion_predicha']['Alto'])} y "
                f"{pct(mod['gradient_boosting']['test']['proporcion_predicha']['Alto'])}), y la regresión logística baja "
                f"a {pct(mod['regresion_logistica']['test']['proporcion_predicha']['Alto'])}. En el Macro F1 de prueba, "
                f"la calibración mejoró la regresión logística (de {n(sc['regresion_logistica']['macro_f1'])} a "
                f"{n(mod['regresion_logistica']['test']['macro_f1'])}) y Gradient Boosting (de "
                f"{n(sc['gradient_boosting']['macro_f1'])} a {n(mod['gradient_boosting']['test']['macro_f1'])}), y dejó "
                f"a Random Forest prácticamente igual (de {n(sc['random_forest']['macro_f1'])} a "
                f"{n(mod['random_forest']['test']['macro_f1'])})."),
        num.leyenda("Figura", "Proporción de observaciones estimadas en nivel Alto antes y después de calibrar"),
        img.figura(FIG / "fig_calibracion.png", "Efecto de la calibración", 0.9),
        nota(CCO[:-1] + "; periodo de prueba. La calibración se ajustó solo con el periodo de validación."),
        titulo("14.4 Priorización explicable (objetivo específico 4)", 2),
        parrafo("Para la fecha operativa (9 de junio de 2026, turno mañana), el modelo vigente estima nivel Alto en 26 "
                "de las 86 microzonas, y la prioridad permite ordenarlas. La Tabla 14 muestra las diez primeras con el "
                "valor de cada componente. El orden no se limita a repetir el nivel estimado: MZ-0051 queda tercera con "
                "nivel Medio porque su frecuencia reciente es la segunda más alta del grupo y su gravedad (0,61) supera a la de "
                "las dos primeras. Así, la prioridad combina los tres criterios y cada posición se puede explicar."),
        num.leyenda("Tabla", "Diez primeras microzonas del ranking para el 9 de junio de 2026, turno mañana"),
        tabla(["N.º", "Microzona", "Sector", "Nivel estimado", "R", "G", "F", "P"], [
            ["1", "MZ-0036", "Sector I", "Alto", "0,85", "0,45", "0,72", "0,70"],
            ["2", "MZ-0031", "Sector II", "Alto", "0,76", "0,53", "0,82", "0,70"],
            ["3", "MZ-0051", "Sector III", "Medio", "0,48", "0,61", "0,75", "0,57"],
            ["4", "MZ-0042", "Sector I", "Alto", "0,62", "0,55", "0,44", "0,56"],
            ["5", "MZ-0050", "Sector III", "Alto", "0,59", "0,55", "0,43", "0,55"],
            ["6", "MZ-0029", "Sector I", "Alto", "0,43", "0,48", "0,62", "0,48"],
            ["7", "MZ-0049", "Sector III", "Alto", "0,48", "0,53", "0,39", "0,48"],
            ["8", "MZ-0056", "Sector III", "Alto", "0,40", "0,65", "0,36", "0,47"],
            ["9", "MZ-0030", "Sector I", "Alto", "0,44", "0,50", "0,48", "0,47"],
            ["10", "MZ-0022", "Sector I", "Alto", "0,40", "0,62", "0,38", "0,46"],
        ], [700, 1400, 1300, 1600, 1000, 1000, 1000, 1026]),
        nota(CCO[:-1] + ". P = 0,50·R + 0,30·G + 0,20·F con los pesos por defecto. R: nivel estimado; G: gravedad "
             "reciente; F: frecuencia reciente."),
        titulo("14.5 Aplicación web (objetivo específico 5)", 2),
        parrafo("Se desarrolló la aplicación local con las seis páginas de la Tabla 9. La Tabla 15 resume la "
                "verificación de los requisitos funcionales definidos en el diseño. La aplicación no se evaluó con "
                "operadores del CCO, por lo que no se reportan medidas de usabilidad (sección 17)."),
        num.leyenda("Tabla", "Verificación de los requisitos funcionales de la aplicación"),
        tabla(["Requisito", "Evidencia", "Resultado"], [
            ["Mapa de microzonas por nivel estimado", "Página Mapa (Figura 6); prueba de carga", "Cumple"],
            ["Ranking por fecha y turno con pesos ajustables", "Página Ranking (Figura 5); prueba de cambio de turno", "Cumple"],
            ["Ficha de detalle con la descomposición de P", "Página Detalle (Figura 4)", "Cumple"],
            ["Tablero analítico de incidencias", "Página Tablero (Figura 9)", "Cumple"],
            ["Datos de recursos marcados como ilustrativos", "Página Recursos (Figura 10)", "Cumple"],
            ["La aplicación no entrena ni modifica el modelo", "Arquitectura por capas de solo lectura", "Cumple"],
            ["Registro de recursos y asignación sin exceder lo declarado", "Página Recursos (Figura 10); disparadores y seis pruebas", "Cumple"],
        ], [3500, 4026, 1500], ["left", "left", "center"]),
        nota("Elaboración propia."),
        titulo("14.6 Recursos de patrullaje (objetivo específico 6)", 2),
        parrafo("El módulo de segundo nivel permite registrar la cantidad de camionetas, motocicletas u otros recursos "
                "disponibles en un turno y asignarlos a las microzonas del ranking. Tanto el servicio como la base de "
                "datos rechazan una asignación que exceda lo declarado, lo que verifican seis pruebas automáticas. Los "
                "datos de recursos son ilustrativos."),
        titulo("14.7 Confiabilidad de la medición", 2),
        parrafo("El estudio no aplicó cuestionarios ni fichas de observación a personas, por lo que no corresponde "
                "calcular un coeficiente de confiabilidad como el alfa de Cronbach. El instrumento es el propio "
                "pipeline, y su confiabilidad se verificó por reproducibilidad: con los mismos datos, comprobados por "
                "su huella sha256, y la misma configuración, dos ejecuciones producen las mismas métricas y "
                "predicciones. Además, el Macro F1 recalculado de forma independiente para este informe coincide con "
                "el reportado en los cuatro modelos."),
        titulo("14.8 Contraste de hipótesis", 2),
        parrafo("La Tabla 16 resume el contraste, con un nivel de significancia de 0,05. Por el periodo corto, los "
                "resultados son exploratorios."),
        parrafo(f"**H1.** En prueba, Random Forest superó a la línea base de persistencia por {n(h1a['diferencia'])} "
                f"puntos de Macro F1 y a la regresión logística por {n(h1b['diferencia'])}, en la dirección que plantea "
                "la hipótesis. Sin embargo, el bootstrap pareado de 2 000 réplicas sobre las 1 032 observaciones de "
                "prueba no encontró diferencias significativas (frente a la persistencia: IC 95 % "
                f"[{n(h1a['ic95_filas'][0])}; {n(h1a['ic95_filas'][1])}], {p_valor(h1a['p_unilateral_filas'])}; frente a "
                f"la regresión logística: IC 95 % [{n(h1b['ic95_filas'][0])}; {n(h1b['ic95_filas'][1])}], "
                f"{p_valor(h1b['p_unilateral_filas'])}). Remuestrear días completos lleva a la misma conclusión. **No "
                "se rechaza H0**: con estos datos, los modelos de ensamble no superan de forma significativa a la "
                "regresión logística ni a la línea base."),
        parrafo(f"**HE1.** En el modelo vigente, permutar las variables de historial reduce el Macro F1 en "
                f"{n(he1['historial'])}, y permutar las de calendario, en {n(he1['calendario'])}. La prueba t de Welch "
                f"sobre las 20 repeticiones confirma la diferencia (t = {n(he1['t'], 1)}, {p_valor(he1['p'])}), y el "
                "resultado se repite en Random Forest y en Gradient Boosting. **Se acepta HE1.**"),
        parrafo(f"**HE2.** Entre el 22 de mayo y el 4 de junio, el 14,0 % de las {he2['celdas']} celdas del distrito "
                f"acumula la mitad de los {str(he2['registros'])[0]} {str(he2['registros'])[1:]} registros, y el 33,1 %, "
                f"el 80 %, con un índice de Gini de {n(he2['gini'], 2)} (Figura 7). La prueba chi-cuadrado rechaza que "
                f"los registros se repartan de forma uniforme entre las celdas (χ²({he2['gl']}) = {n(he2['chi2'], 1)}, "
                f"{p_valor(he2['p'])}). **Se acepta HE2**, entendida como concentración del registro del CCO y no del "
                "delito."),
        num.leyenda("Tabla", "Contraste de hipótesis"),
        tabla(["Hipótesis", "Resultado obtenido", "Prueba estadística", "Decisión"], [
            ["H1: un modelo de ensamble supera en Macro F1 a la regresión logística y a la persistencia",
             f"Random Forest {n(mod['random_forest']['test']['macro_f1'])}; regresión logística "
             f"{n(mod['regresion_logistica']['test']['macro_f1'])}; persistencia {n(mod['persistencia']['test']['macro_f1'])}",
             f"Bootstrap pareado: {p_valor(h1a['p_unilateral_filas'])} y {p_valor(h1b['p_unilateral_filas'])}",
             "No se acepta H1 (no se rechaza H0)"],
            ["HE1: el historial importa más que el calendario",
             f"Caída del Macro F1: {n(he1['historial'])} frente a {n(he1['calendario'])}",
             f"t de Welch = {n(he1['t'], 1)}; {p_valor(he1['p'])}", "Se acepta"],
            ["HE2: los registros se concentran en pocas microzonas",
             f"El 14,0 % de las celdas reúne el 50 % de los registros; Gini de {n(he2['gini'], 2)}",
             f"χ²({he2['gl']}) = {n(he2['chi2'], 1)}; {p_valor(he2['p'])}", "Se acepta"],
        ], [2600, 2600, 2300, 1526], ["left", "left", "left", "center"]),
        nota("Elaboración propia con el script contraste_hipotesis.py del repositorio. Nivel de significancia de 0,05 "
             "y pruebas unilaterales en la dirección de cada hipótesis."),
    ]
