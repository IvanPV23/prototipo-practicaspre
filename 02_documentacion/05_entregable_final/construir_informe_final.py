"""Construye el informe final (Parte I corregida + Parte II) a partir del documento del primer entregable.

Conserva los estilos del .docx del examen parcial y edita su XML. Las piezas comunes y las correcciones de la
Parte I están en informe_parte1.py; las secciones 13 y 14, en informe_parte2.py; aquí, las secciones 15 a 18, los
anexos y el ensamblado.

Uso (desde la raíz del proyecto):
    .venv/Scripts/python.exe 02_documentacion/05_entregable_final/contraste_hipotesis.py   (desde 03_codigo)
    .venv/Scripts/python.exe 02_documentacion/05_entregable_final/generar_figuras.py <carpeta_capturas>
    python 02_documentacion/05_entregable_final/construir_informe_final.py               (requiere lxml y Pillow)
    powershell -File 02_documentacion/05_entregable_final/actualizar_y_exportar.ps1      (índices con Word y PDF)
"""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

from informe_parte1 import (
    AQUI, BASE, FIG, REPOSITORIO, SALIDA, W, Numerador, _xml, apa_parte1, cd, leyenda_anexo, M, n, nota, parrafo, parte,
    parte1, preliminares, referencia, tabla, tablas_apa, titulo, vineta,
)
from informe_parte2 import seccion13, seccion14


def seccion15(num: Numerador) -> list:
    return [
        titulo("15. Discusión de resultados", 1),
        parrafo("El resultado central es que el historial reciente de cada microzona explica la mayor parte de lo que "
                "los modelos pueden anticipar, y que la complejidad adicional de los ensambles aporta poco sobre una "
                "regla de persistencia. Este hallazgo coincide con los antecedentes internacionales y se explica por "
                "las características de los datos (Tabla 17)."),
        parrafo("**Coincidencias.** Wheeler y Steenbeek (2021) encontraron que Random Forest superaba solo "
                "ligeramente a un modelo basado en el conteo previo de delitos. En este estudio ocurre lo mismo: "
                "Random Forest supera a la persistencia por menos de dos centésimas de Macro F1, sin significancia "
                "estadística. Chainey et al. (2008) mostraron que los mapas construidos con un periodo pasado anticipan "
                "dónde se concentrará el delito después; aquí, el orden de las microzonas se mantiene entre "
                "entrenamiento y validación (Spearman de 0,82) y el historial es el grupo de variables más importante "
                "(HE1). Por último, de acuerdo con Perry et al. (2013), la herramienta se diseñó para apoyar la "
                "decisión y no para reemplazarla: los pesos son ajustables, cada posición se puede explicar y la "
                "interfaz advierte que los niveles no describen delitos."),
        parrafo("**Diferencias.** Mohler et al. (2015) reportaron que sus pronósticos anticipaban entre 1,4 y 2,2 veces "
                "más delitos que un analista y midieron su efecto en ensayos de campo. Este estudio no compara el "
                "modelo con analistas ni interviene en el patrullaje, de modo que no puede afirmar efectos similares; "
                "además, su objetivo son incidencias registradas por un CCO municipal y no delitos. Escobedo Neyra y "
                "Tapia Aquino (2024) obtuvieron un coeficiente de determinación de 0,79 con Extra Trees en Lima. Esa "
                "cifra no es comparable con el Macro F1 de este trabajo: aquel estudio resolvió un problema de "
                "regresión sobre zonas y periodos más agregados, mientras que aquí se clasifica en tres niveles cada "
                "celda de 500 m en cada turno, una unidad mucho más pequeña y con más variación aleatoria. La "
                "diferencia de escala, más que la del algoritmo, explica la diferencia de desempeño."),
        num.leyenda("Tabla", "Comparación de los resultados con los antecedentes"),
        tabla(["Antecedente", "Hallazgo del antecedente", "Resultado de este estudio", "Relación"], [
            ["Chainey et al. (2008)", "El historial anticipa la concentración espacial futura",
             "Orden de microzonas estable (Spearman de 0,82); el historial es el grupo más importante", "Coincide"],
            ["Wheeler y Steenbeek (2021)", "Random Forest supera solo ligeramente al conteo previo",
             "Random Forest supera a la persistencia por 0,016 de Macro F1, sin significancia", "Coincide"],
            ["Perry et al. (2013)", "La predicción apoya la decisión policial, no la reemplaza",
             "Prioridad explicable y pesos ajustables; la decisión queda en el operador", "Coincide"],
            ["Mohler et al. (2015)", "Los pronósticos superan a los analistas y reducen el delito en campo",
             "Sin comparación con analistas ni ensayo de campo", "No comparable"],
            ["Escobedo Neyra y Tapia Aquino (2024)", "Extra Trees con R² de 0,79 en zonas de Lima",
             "Clasificación por microzona y turno; Macro F1 de 0,432 a 0,448", "Difiere por escala y tipo de problema"],
            ["Zevallos Trigoso et al. (s. f.)", "El registro limita los mapas del delito",
             "El 74,5 % de los registros proviene de cámaras; la concentración refleja también su ubicación", "Coincide"],
        ], [2100, 2500, 3100, 1326], ["left", "left", "left", "center"]),
        nota("Elaboración propia a partir de los antecedentes de la sección 4 y de los resultados de la sección 14."),
        parrafo("**Influencia de las limitaciones.** La cobertura temporal corta es la principal razón por la que H1 "
                "no se puede confirmar. Con cuatro días de prueba, los intervalos de confianza miden unas cuatro "
                "centésimas, el doble de la diferencia entre el mejor y el peor modelo. La distribución tampoco fue "
                "estable: la proporción de nivel Alto subió de 9,4 % en entrenamiento a 13,8 % en prueba, y la prueba "
                "incluyó un sábado, un domingo y el feriado del 7 de junio, que no aparecen en validación. Por eso el "
                "modelo elegido en validación, la regresión logística, no fue el mejor en prueba, y su calibración, "
                "ajustada con días laborables, sobreestimó el nivel Alto. El modelo vigente no se cambió después de ver "
                "la prueba, porque elegirlo con esos datos habría sesgado su evaluación."),
        parrafo("La naturaleza del dato también pesa, como advierten Zevallos Trigoso et al. (s. f.) sobre el registro "
                "policial: tres de cada cuatro registros provienen de cámaras, así que parte de la concentración "
                "refleja dónde están las cámaras. Sin esos registros la concentración se mantiene (Gini de 0,60), "
                "pero, sin datos de exposición, no se puede separar del todo el efecto del registro."),
        parrafo("En conjunto, los resultados no muestran que un modelo complejo sea necesario, pero sí que el sistema "
                "completo funciona: transforma registros aislados en un orden de prioridad trazable, explicable y "
                "evaluado sin fuga de información, que puede reentrenarse cuando la municipalidad publique más datos."),
    ]


def seccion16() -> list:
    mod = M["modelos"]
    return [
        titulo("16. Conclusiones", 1),
        vineta("**Objetivo específico 1.** Se recopilaron, depuraron y validaron los datos del CCO: de 2 592 registros "
               "quedaron 2 580 incidencias con coordenadas, fecha y hora completas, y 18 de los 26 días resultaron "
               "utilizables para modelar. El contraste con el SIDPOL mostró que el periodo es representativo del "
               "distrito y que el aumento del registro en junio se debe a las cámaras, no a una mayor incidencia."),
        vineta("**Objetivo específico 2.** Se definieron 86 microzonas de 500 m y se construyó una tabla de 4 644 "
               "observaciones por microzona, fecha y turno con 17 variables sin fuga de información, lo que verifican "
               "las pruebas automáticas. El historial reciente de la microzona resultó el grupo de variables más "
               "importante, con lo que se acepta HE1."),
        vineta("**Objetivo específico 3.** Se entrenaron, calibraron y compararon tres modelos con validación temporal. "
               f"En prueba, Random Forest alcanzó un Macro F1 de {n(mod['random_forest']['test']['macro_f1'])} y la "
               f"línea base, de {n(mod['persistencia']['test']['macro_f1'])}. La diferencia no es significativa, por lo "
               "que no se acepta H1. La calibración evitó que los modelos sobreestimaran el nivel Alto."),
        vineta("**Objetivo específico 4.** Se implementó una prioridad explicable, P = 0,5·R + 0,3·G + 0,2·F, con "
               "pesos ajustables. Para la fecha operativa ordena las 86 microzonas, distingue entre las 26 estimadas en "
               "nivel Alto y muestra el aporte de cada componente."),
        vineta("**Objetivo específico 5.** Se desarrolló una aplicación web local de seis páginas (inicio, ranking, "
               "mapa, detalle, tablero y recursos) que cumple los requisitos funcionales y pasa sus pruebas automáticas."),
        vineta("**Objetivo específico 6.** Se implementó el registro de recursos y su asignación manual, y la base de "
               "datos impide asignar más de lo declarado."),
        vineta("**Objetivo general.** Se desarrolló un prototipo web basado en aprendizaje automático que estima el "
               "nivel de incidencias por microzona y turno en San Juan de Miraflores y genera un ranking explicable "
               "para apoyar la priorización del patrullaje. El prototipo funciona de principio a fin y es "
               "reproducible. Su capacidad predictiva es modesta y se apoya sobre todo en el historial reciente (HE1) "
               "de un registro concentrado en pocas microzonas (HE2). Con 18 días de datos, los modelos de ensamble no "
               "demostraron superar a una regla simple, de modo que su uso operativo requiere más datos."),
    ]


def seccion17() -> list:
    return [
        titulo("17. Recomendaciones", 1),
        vineta("**Reentrenar con más datos antes de cualquier uso operativo.** El sistema acepta nuevos extractos del "
               "CCO sin cambios en el código. Se recomienda reunir al menos tres meses y repetir la evaluación con "
               "validación de origen móvil (varias ventanas sucesivas), de modo que la validación incluya fines de "
               "semana y feriados y que el contraste de H1 tenga suficiente potencia."),
        vineta("**Revisar la selección del modelo con la nueva evaluación.** Si con más datos Random Forest mantiene "
               "su ventaja, debería reemplazar a la regresión logística como modelo vigente. Mientras tanto, la línea "
               "base de persistencia debe seguir como referencia obligatoria."),
        vineta("**Probar otras formulaciones del objetivo.** Un modelo de conteo (Poisson o binomial negativa) o una "
               "clasificación de dos niveles (Alto frente al resto) podrían reducir la dificultad del nivel Medio."),
        vineta("**Incorporar datos de exposición y de cobertura.** La ubicación de las cámaras y la población o el flujo "
               "de personas por microzona permitirían separar la concentración real de la que produce el registro."),
        vineta("**Validar la escala de gravedad con el CCO.** Los valores de 1 a 5 son un supuesto de diseño y "
               "deberían revisarse con los operadores y la gerencia de seguridad ciudadana."),
        vineta("**Evaluar la herramienta con usuarios.** Antes de un despliegue, conviene un piloto con operadores del "
               "CCO que mida la usabilidad con un cuestionario validado y recoja si el ranking resulta útil para "
               "planificar el turno."),
        vineta("**Mantener el uso responsable.** Cualquier versión futura debe presentar los niveles como incidencias "
               "registradas y no como delitos, evitar etiquetar zonas de forma permanente y dejar la decisión final al "
               "operador."),
    ]


REFERENCIAS_NUEVAS = [
    "Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5-32. https://doi.org/10.1023/A:1010933404324",
    "Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall/CRC.",
    "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *The Annals of Statistics, "
    "29*(5), 1189-1232. https://doi.org/10.1214/aos/1013203451",
    "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., "
    "Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. "
    "(2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825-2830.",
]


def referencias(doc, ancla):
    """Mueve 'Referencias' después de la sección 17 como sección 18, agrega las nuevas y las ordena."""
    cab = doc.buscar("Referencias")
    refs = []
    el = cab.getnext()
    while el is not None and el.tag == W + "p":
        sig = el.getnext()
        refs.append(el)
        doc.cuerpo.remove(el)
        el = sig
    doc.cuerpo.remove(cab)
    refs += [referencia(t) for t in REFERENCIAS_NUEVAS]
    refs.sort(key=lambda p: cd.Documento.texto(p).lower())
    for p in refs:  # sangría francesa e interlineado 1,5 en todas
        ppr = p.find(W + "pPr")
        for viejo in ppr.findall(W + "spacing"):
            ppr.remove(viejo)
        ppr.insert(0, _xml('<w:spacing w:after="120" w:line="360" w:lineRule="auto"/>'))
    return doc.insertar_despues(ancla, titulo("18. Referencias", 1), *refs)


def anexos(img) -> list:
    matriz = [
        ["General: ¿En qué medida un sistema web con aprendizaje automático puede estimar el nivel de incidencias por "
         "microzona y turno y ordenar puntos críticos para apoyar el patrullaje?",
         "General: desarrollar un prototipo web que estime niveles de incidencias por microzona y turno y genere un "
         "ranking de puntos críticos", "H1: un modelo de ensamble supera en Macro F1 a la regresión logística y a la persistencia",
         "Nivel de incidencias (Bajo, Medio, Alto); Macro F1 en prueba"],
        ["PE1: calidad y cobertura de los datos del CCO y del SIDPOL", "OE1: recopilar, depurar y validar los datos",
         "—", "Completitud, registros dentro del límite, días utilizables"],
        ["PE2: tamaño de microzona y variables adecuadas", "OE2: definir las microzonas y las variables sin fuga",
         "HE1: el historial importa más que el calendario. HE2: los registros se concentran espacialmente",
         "Importancia por permutación; índice de Gini y curva de concentración"],
        ["PE3: modelo con mejor Macro F1 frente a una línea base", "OE3: entrenar, calibrar y comparar los modelos",
         "H1", "Macro F1, F1 por clase, IC 95 %"],
        ["PE4: combinación de criterios en un ranking explicable", "OE4: implementar la prioridad P", "—",
         "R, G, F y P entre 0 y 1"],
        ["PE5: presentación en una aplicación web", "OE5 y OE6: aplicación web y módulo de recursos", "—",
         "Requisitos funcionales y pruebas automáticas"],
    ]
    ficha = [
        ["FECHA_REGISTRO, HORA_REGISTRO, TURNO", "Fecha, hora y turno del registro", "Unidad temporal y variables de calendario"],
        ["LATITUD, LONGITUD", "Coordenadas WGS84", "Asignación a la microzona"],
        ["TIPO, SUBTIPO, MODALIDAD", "Clasificación de la incidencia", "Gravedad (componente G)"],
        ["SECTOR, ZONA, DIRECCION", "Ubicación administrativa y textual", "Referencia en la aplicación"],
        ["FUENTE, TIPO_REPORTANTE", "Canal de reporte y quién reporta", "Análisis de cobertura (cámaras)"],
        ["ID_INCIDENCIA", "Identificador público", "Control de duplicados"],
        ["ESTADO_FINAL, FECHA_CIERRE, HORA_CIERRE, TIEMPO_RESPUESTA_MIN, NIVEL", "Datos conocidos después del evento",
         "Excluidos del modelo para evitar fuga de información"],
        ["FECHA_CORTE, UBIGEO, AMBIENTAL", "Valores constantes del conjunto", "No utilizados (ubigeo corregido a 150133)"],
    ]
    capturas = [
        ("Figura C1", "Página de inicio", "app_01_Inicio.png", 0.68),
        ("Figura C2", "Página de ranking", "app_02_Ranking.png", 0.55),
        ("Figura C3", "Página del mapa", "app_03_Mapa.png", 0.68),
        ("Figura C4", "Página de detalle de microzona", "app_04_Detalle_de_microzona.png", 0.5),
        ("Figura C5", "Página del tablero", "app_05_Tablero.png", 0.68),
        ("Figura C6", "Página de recursos", "app_06_Recursos.png", 0.68),
    ]
    piezas = [
        parte("ANEXOS"),
        titulo("Anexo A. Matriz de consistencia", 2),
        leyenda_anexo("Tabla A1", "Matriz de consistencia de la investigación"),
        tabla(["Problemas", "Objetivos", "Hipótesis", "Variables e indicadores"], matriz, [2700, 2400, 2100, 1826],
              ["left"] * 4),
        nota("Elaboración propia. Tipo de investigación: aplicada, cuantitativa, no experimental y longitudinal "
             "retrospectiva. Muestra: 2 580 incidencias del CCO (16 de mayo al 10 de junio de 2026) y 4 644 observaciones."),
        titulo("Anexo B. Instrumento aplicado: ficha de registro de datos", 2),
        parrafo("El estudio no aplicó cuestionarios. El instrumento de recolección es la ficha de registro de datos, "
                "que define qué campos del extracto del CCO se usan y con qué fin (Tabla B1). El diccionario completo "
                "de las 22 columnas de la fuente se encuentra en el repositorio del proyecto (Anexo D)."),
        leyenda_anexo("Tabla B1", "Ficha de registro de datos del extracto del CCO"),
        tabla(["Campos de la fuente", "Contenido", "Uso en el estudio"], ficha, [3500, 2700, 2826], ["left"] * 3),
        nota("Elaboración propia a partir del diccionario oficial del conjunto de datos (MDSJM, 2026)."),
        titulo("Anexo C. Evidencias del desarrollo y de la aplicación", 2),
        parrafo("Capturas completas de las seis páginas de la aplicación para el 9 de junio de 2026, turno mañana, con "
                "la barra lateral donde se eligen la fecha, el turno y los criterios de prioridad."),
    ]
    for etq, txt, archivo, frac in capturas:
        piezas += [leyenda_anexo(etq, txt), img.figura(FIG / archivo, txt, frac), nota("Captura del prototipo.")]
    piezas += [
        titulo("Anexo D. Repositorio y archivos del prototipo", 2),
        parrafo(f"Repositorio del proyecto: {REPOSITORIO}"),
        parrafo("El repositorio contiene los datos de entrada y su documentación (01_alcance y 02_documentacion), el "
                "código del sistema con sus pruebas (03_codigo) y los scripts de este informe "
                "(02_documentacion/05_entregable_final). Para reproducir los resultados y abrir la aplicación, se "
                "ejecutan desde la carpeta 03_codigo:"),
        vineta("python -m pip install -r requirements.txt y luego python -m pip install -e . --no-deps"),
        vineta("python -m seguridad_ciudadana todo (datos, modelos, predicciones, prioridades y reportes)"),
        vineta("python -m pytest (74 pruebas automáticas)"),
        vineta("streamlit run app/Inicio.py (aplicación web en http://localhost:8501)"),
    ]
    return piezas


def interlineado(doc) -> None:
    """Interlineado 1,5 en el cuerpo, salvo carátula, imágenes, tablas y notas."""
    for p in doc.cuerpo.iter(W + "p"):
        if p.getparent().tag != W + "body" or p.findall(".//" + W + "drawing"):
            continue
        ppr = p.find(W + "pPr")
        if ppr is None:
            continue
        sp = ppr.find(W + "spacing")
        if sp is None or sp.get(W + "line") in (None, "276", "240"):
            continue
        sp.set(W + "line", "360")
        sp.set(W + "lineRule", "auto")


def ajustar_seccion(doc) -> None:
    sect = doc.cuerpo.find(W + "sectPr")
    if sect.find(W + "titlePg") is None:  # la carátula no lleva número de página
        sect.find(W + "pgNumType").addnext(_xml("<w:titlePg/>"))


def construir(trabajo: Path) -> None:
    if trabajo.exists():
        shutil.rmtree(trabajo)
    with zipfile.ZipFile(BASE) as z:
        z.extractall(trabajo)
    doc, img = cd.Documento(trabajo), cd.Imagenes(trabajo)
    img.siguiente = 300
    num = Numerador()
    parte1(doc, img)
    apa_parte1(doc, num)
    assert num.c == {"Tabla": 5, "Figura": 7}, num.c
    preliminares(doc)
    ancla = doc.buscar("Este diseño se implementó sin cambios")
    ancla = doc.insertar_despues(ancla, *seccion13(img, num), *seccion14(img, num), *seccion15(num), *seccion16(), *seccion17())
    assert num.c == {"Tabla": 17, "Figura": 14}, num.c
    ancla = referencias(doc, ancla)
    doc.insertar_despues(ancla, *anexos(img))
    interlineado(doc)
    tablas_apa(doc)
    ajustar_seccion(doc)
    doc.guardar()
    img.guardar()
    SALIDA.unlink(missing_ok=True)
    with zipfile.ZipFile(SALIDA, "w", zipfile.ZIP_DEFLATED) as z:
        for ruta in sorted(trabajo.rglob("*")):
            if ruta.is_file():
                z.write(ruta, ruta.relative_to(trabajo).as_posix())
    print("OK", SALIDA)


if __name__ == "__main__":
    construir(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AQUI / "_trabajo")
