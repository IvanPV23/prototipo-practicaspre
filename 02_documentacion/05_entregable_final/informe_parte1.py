"""Piezas comunes (formato APA, tablas, campos) y correcciones de la Parte I del informe final.

Lo usa construir_informe_final.py, que es el punto de entrada.
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

from lxml import etree

RAIZ = Path(__file__).resolve().parents[2]
AQUI = Path(__file__).resolve().parent
FIG = AQUI / "figuras"
FIG1 = RAIZ / "02_documentacion" / "04_entregable_parcial" / "figuras"
BASE = RAIZ / "02_documentacion" / "04_entregable_parcial" / "Proyecto_Entregable1.docx"
SALIDA = AQUI / "Informe_Final_Proyecto_SJM.docx"
REPORTES = RAIZ / "03_codigo" / "reportes"
REPOSITORIO = "https://github.com/IvanPV23/prototipo-practicaspre"

_spec = importlib.util.spec_from_file_location("construir_docx", RAIZ / "02_documentacion" / "04_entregable_parcial" / "construir_docx.py")
cd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cd)
W, _xml, _runs, _esc = cd.W, cd._xml, cd._runs, cd._esc
parrafo, vineta, titulo, referencia = cd.parrafo, cd.vineta, cd.titulo, cd.referencia

M = json.loads((REPORTES / "metricas_modelos.json").read_text(encoding="utf-8"))
H = json.loads((AQUI / "contraste_hipotesis.json").read_text(encoding="utf-8"))
IMP = json.loads((REPORTES / "importancia_permutacion.json").read_text(encoding="utf-8"))
BUS = json.loads((REPORTES / "busqueda_hiperparametros.json").read_text(encoding="utf-8"))
NOMBRE = {"persistencia": "Línea base (persistencia)", "regresion_logistica": "Regresión logística",
          "random_forest": "Random Forest", "gradient_boosting": "Gradient Boosting"}
CCO = "Elaboración propia a partir del extracto del CCO (MDSJM, 2026)."


def n(x: float, d: int = 3) -> str:
    return f"{x:.{d}f}".replace(".", ",").replace("-", "−")


def pct(x: float, d: int = 1) -> str:
    return f"{x * 100:.{d}f} %".replace(".", ",")


def p_valor(p: float) -> str:
    return "p < 0,001" if p < 0.001 else f"p = {n(p)}"


# --------------------------------------------------------------------------- piezas APA y campos
def _campo(instr: str, cache: str, rpr: str = "") -> str:
    r = f"<w:rPr>{rpr}</w:rPr>" if rpr else ""
    return (f'<w:r>{r}<w:fldChar w:fldCharType="begin"/></w:r><w:r>{r}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="separate"/></w:r><w:r>{r}<w:t xml:space="preserve">{_esc(cache)}</w:t></w:r>'
            f'<w:r>{r}<w:fldChar w:fldCharType="end"/></w:r>')


class Numerador:
    def __init__(self) -> None:
        self.c = {"Tabla": 0, "Figura": 0}

    def leyenda(self, tipo: str, texto: str) -> etree._Element:
        """Etiqueta en negrita con campo SEQ (para el índice) y título en cursiva en la línea siguiente (APA 7)."""
        self.c[tipo] += 1
        return _xml(
            '<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120" w:line="360" w:lineRule="auto"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">{tipo} </w:t></w:r>'
            + _campo(f"SEQ {tipo} \\* ARABIC", str(self.c[tipo]), "<w:b/><w:bCs/>")
            + f'<w:r><w:br/></w:r><w:r><w:rPr><w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">{_esc(texto)}</w:t></w:r></w:p>'
        )


def leyenda_anexo(etiqueta: str, texto: str) -> etree._Element:
    return _xml(
        '<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120" w:line="360" w:lineRule="auto"/></w:pPr>'
        f'<w:r><w:rPr><w:b/><w:bCs/></w:rPr><w:t xml:space="preserve">{_esc(etiqueta)}</w:t></w:r><w:r><w:br/></w:r>'
        f'<w:r><w:rPr><w:i/><w:iCs/></w:rPr><w:t xml:space="preserve">{_esc(texto)}</w:t></w:r></w:p>'
    )


def nota(texto: str) -> etree._Element:
    return _xml('<w:p><w:pPr><w:spacing w:before="80" w:after="240" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr>'
                f'<w:r><w:rPr><w:i/><w:iCs/><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr><w:t xml:space="preserve">Nota. </w:t></w:r>'
                f"{_runs(texto, tam=20)}</w:p>")


def centrado(texto: str, tam: int = 24, negrita: bool = False, antes: int = 0, despues: int = 0) -> etree._Element:
    b = "<w:b/><w:bCs/>" if negrita else ""
    return _xml(f'<w:p><w:pPr><w:spacing w:before="{antes}" w:after="{despues}"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r><w:rPr>{b}<w:sz w:val="{tam}"/><w:szCs w:val="{tam}"/></w:rPr><w:t xml:space="preserve">{_esc(texto)}</w:t></w:r></w:p>')


def salto() -> etree._Element:
    return _xml('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')


def parte(texto: str) -> etree._Element:
    """Separador de parte: título de nivel 1 centrado, para que figure en el índice general."""
    return _xml('<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:pageBreakBefore/><w:jc w:val="center"/></w:pPr>'
                f"{_runs(texto)}</w:p>")


def indice(encabezado: str, instr: str) -> list[etree._Element]:
    return [
        centrado(encabezado, 28, True, 0, 240),
        _xml(f'<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>{_campo(instr, "Actualice el índice (clic derecho, Actualizar campos).")}</w:p>'),
    ]


def tabla(cab: list[str], filas: list[list[str]], anchos: list[int], al: list[str] | None = None) -> etree._Element:
    """Tabla con estilo APA: sin líneas verticales, regla superior e inferior y bajo la cabecera."""
    al = al or ["left"] + ["center"] * (len(cab) - 1)
    total = sum(anchos)
    escala = cd.ANCHO_TEXTO_DXA / total
    anchos = [int(a * escala) for a in anchos]
    anchos[-1] += cd.ANCHO_TEXTO_DXA - sum(anchos)

    def celda(t: str, a: int, j: str, cabecera: bool, ultima: bool) -> str:
        bordes = '<w:top w:val="single" w:sz="8" w:color="000000"/><w:bottom w:val="single" w:sz="6" w:color="000000"/>' if cabecera else (
            '<w:bottom w:val="single" w:sz="8" w:color="000000"/>' if ultima else "")
        rpr = "<w:b/><w:bCs/>" if cabecera else ""
        return (f'<w:tc><w:tcPr><w:tcW w:type="dxa" w:w="{a}"/><w:tcBorders>{bordes}</w:tcBorders>'
                '<w:tcMar><w:top w:type="dxa" w:w="40"/><w:left w:type="dxa" w:w="80"/><w:bottom w:type="dxa" w:w="40"/>'
                '<w:right w:type="dxa" w:w="80"/></w:tcMar><w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:jc w:val="{j}"/></w:pPr>'
                f'{_runs(t, tam=20) if not cabecera else f"<w:r><w:rPr>{rpr}<w:sz w:val=\"20\"/><w:szCs w:val=\"20\"/></w:rPr><w:t xml:space=\"preserve\">{_esc(t)}</w:t></w:r>"}'
                "</w:p></w:tc>")

    grid = "".join(f'<w:gridCol w:w="{a}"/>' for a in anchos)
    cabecera = "<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" + "".join(
        celda(t, a, "center" if j != "left" else "left", True, False) for t, a, j in zip(cab, anchos, al)) + "</w:tr>"
    cuerpo = "".join(
        "<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(celda(t, a, j, False, i == len(filas) - 1) for t, a, j in zip(f, anchos, al)) + "</w:tr>"
        for i, f in enumerate(filas))
    return _xml(f'<w:tbl><w:tblPr><w:tblW w:type="dxa" w:w="{cd.ANCHO_TEXTO_DXA}"/><w:jc w:val="center"/>'
                '<w:tblLayout w:type="fixed"/></w:tblPr>'
                f"<w:tblGrid>{grid}</w:tblGrid>{cabecera}{cuerpo}</w:tbl>")


# --------------------------------------------------------------------------- utilidades sobre el documento
def quitar_hasta(doc, inicio: etree._Element, fin: etree._Element | None) -> None:
    el = inicio
    while el is not None and el is not fin:
        sig = el.getnext()
        doc.cuerpo.remove(el)
        el = sig


def es_leyenda_vieja(el: etree._Element) -> re.Match | None:
    if el.tag != W + "p" or el.find(f"{W}pPr/{W}pStyle") is not None:
        return None
    return re.match(r"^(Tabla|Figura) (\d+)\. (.+)$", cd.Documento.texto(el))


def reemplazar_imagen(doc, img, prefijo_leyenda: str, ruta: Path, descr: str, frac: float = 1.0) -> None:
    """La imagen es el párrafo siguiente a la leyenda que empieza por el prefijo."""
    ley = doc.buscar(prefijo_leyenda)
    vieja = ley.getnext()
    assert vieja.findall(".//" + W + "drawing"), prefijo_leyenda
    vieja.addprevious(img.figura(ruta, descr, frac))
    doc.cuerpo.remove(vieja)


# --------------------------------------------------------------------------- Parte I
def parte1(doc, img) -> None:
    # Carátula
    doc.reescribir("PARTE I", "INFORME FINAL")
    doc.reescribir("Planteamiento y diseño metodológico", "Parte I: planteamiento y diseño de la investigación · Parte II: implementación, resultados y conclusiones")
    doc.reescribir("Curso:", "Curso: Prácticas Preprofesionales")
    doc.reescribir("Lima, 2026", "Lima, diciembre de 2026")

    # 6: la aplicación final ya no muestra un aviso de uso en cada página
    doc.reescribir(
        "Riesgo de estigmatización",
        "**Riesgo de estigmatización.** Mostrar zonas con nivel alto puede dar una imagen negativa de un sector. Los "
        "resultados se presentan como apoyo a la decisión y reflejan registros, no una condición permanente del "
        "lugar. Para mitigarlo, la interfaz habla de “nivel estimado” e “incidencias registradas”, usa una escala de "
        "color no alarmista y el modelo se calibra para no sobreestimar el nivel Alto. La decisión final queda en "
        "el operador.",
    )

    # 2.2: la brecha de disponibilidad es una cifra de revisión, no un hecho permanente
    # 4.3: esta es la versión final; la revisión se declara acotada en lugar de prometer ampliarla
    doc.reescribir(
        "En la búsqueda realizada no se identificó",
        "En la búsqueda realizada no se identificó un antecedente que combine datos de un CCO municipal, microzonas, "
        "evaluación temporal y priorización con interfaz web para San Juan de Miraflores. Esto no demuestra que no "
        "exista, porque la revisión se limitó a las fuentes citadas. Tampoco se encontró otro conjunto municipal "
        "abierto de Lima con incidencias georreferenciadas a nivel de punto, lo que refuerza la elección del distrito. "
        "La sección 15 compara los resultados obtenidos con cada uno de estos antecedentes.",
    )
    # 8: remitir al contraste formal
    doc.reescribir(
        "Dado el periodo corto de datos",
        "Dado el periodo corto de datos, las hipótesis se contrastan de forma exploratoria y no se busca "
        "generalización estadística. Los criterios y las pruebas estadísticas se describen en la sección 11.4, y el "
        "contraste, en la sección 14.8.",
    )
    # 11.2: Power BI no se usó; se agrega el control de calidad realmente aplicado
    doc.reescribir(
        "Git y GitHub para el control",
        "Git y GitHub para el control de versiones, y pytest y Ruff para las pruebas automáticas y el estilo de código.",
    )
    # 11.4: pruebas estadísticas del contraste de hipótesis
    ancla = doc.buscar("Ranking de prioridad P = w1·R")
    doc.insertar_despues(
        ancla,
        vineta("Pruebas estadísticas del contraste, con un nivel de significancia de 0,05: bootstrap pareado de la "
               "diferencia de Macro F1 entre modelos en el periodo de prueba (H1; Efron y Tibshirani, 1993), prueba t "
               "de Welch sobre las repeticiones de la importancia por permutación (HE1) y prueba chi-cuadrado de "
               "bondad de ajuste frente a un reparto uniforme de los registros entre microzonas (HE2)."),
    )
    # 12: figuras actualizadas con la aplicación final
    reemplazar_imagen(doc, img, "Figura 3.", FIG / "fig_arquitectura.png", "Arquitectura del prototipo")
    reemplazar_imagen(doc, img, "Figura 4.", FIG / "app_recorte_04_Detalle_de_microzona.png",
                      "Ficha de detalle de una microzona", 0.78)
    reemplazar_imagen(doc, img, "Figura 5.", FIG / "app_recorte_02_Ranking.png", "Página de ranking", 0.62)
    reemplazar_imagen(doc, img, "Figura 6.", FIG / "app_recorte_03_Mapa.png", "Mapa de microzonas")
    doc.reescribir(
        "Los pesos por defecto (0,5, 0,3 y 0,2)",
        "Los pesos por defecto (0,5, 0,3 y 0,2) dan más peso a la estimación del modelo sin ignorar la gravedad ni "
        "la tendencia reciente. El operador puede cambiarlos en la barra lateral de la aplicación, y la ficha de "
        "detalle muestra el aporte de cada componente (Figura 4).",
    )
    doc.reescribir(
        "La aplicación tiene siete páginas",
        "La aplicación tiene seis páginas: Inicio (resumen del turno), Ranking, Mapa, Detalle de microzona, Tablero y "
        "Recursos. El Ranking ordena las microzonas por P para la fecha y el turno elegidos (Figura 5), y el Mapa las "
        "colorea por nivel estimado sobre OpenStreetMap (Figura 6). La base SQLite tiene 12 tablas con claves "
        "foráneas, y dos disparadores impiden asignar más recursos de los declarados. El sistema cuenta con 74 "
        "pruebas automáticas (sección 13.5).",
    )
    doc.reescribir(
        "Con este diseño, el prototipo ya implementa",
        "Este diseño se implementó sin cambios de arquitectura. La sección 13 describe su desarrollo, y las secciones "
        "14 y 15 presentan la comparación de los modelos y el contraste de las hipótesis con el protocolo de la "
        "sección 11.4.",
    )


def apa_parte1(doc, num: Numerador) -> None:
    """Leyendas de la Parte I al formato APA 7 y notas 'Fuente:' a 'Nota.'."""
    for el in list(doc.cuerpo):
        m = es_leyenda_vieja(el)
        if m:
            el.addprevious(num.leyenda(m.group(1), m.group(3)))
            doc.cuerpo.remove(el)
            continue
        t = cd.Documento.texto(el)
        if el.tag == W + "p" and t.startswith("Fuente: "):
            resto = t[len("Fuente: "):]
            el.addprevious(nota(resto[0].upper() + resto[1:]))
            doc.cuerpo.remove(el)


def preliminares(doc) -> None:
    """Índice general, de tablas y de figuras después de la carátula."""
    primero = doc.buscar("1. Planteamiento del problema")
    salto_caratula = primero.getprevious()
    elementos = (
        indice("Índice general", 'TOC \\o "1-2" \\h \\z \\u') + [salto()]
        + indice("Índice de tablas", 'TOC \\h \\z \\c "Tabla"') + [salto()]
        + indice("Índice de figuras", 'TOC \\h \\z \\c "Figura"')
    )
    doc.insertar_despues(salto_caratula, *elementos)
    primero.addprevious(parte("PARTE I. PLANTEAMIENTO Y DISEÑO DE LA INVESTIGACIÓN"))


def tablas_apa(doc) -> None:
    """Todas las tablas al estilo APA: reglas horizontales arriba, bajo la cabecera y al final, sin sombreado ni
    líneas verticales. La última fila no queda unida al párrafo siguiente, para evitar saltos de página vacíos."""
    for tbl in doc.cuerpo.iter(W + "tbl"):
        tblpr = tbl.find(W + "tblPr")
        for viejo in tblpr.findall(W + "tblBorders"):
            tblpr.remove(viejo)
        bordes = (_xml('<w:tblBorders><w:top w:val="single" w:sz="8" w:color="000000"/><w:left w:val="nil"/>'
                          '<w:bottom w:val="single" w:sz="8" w:color="000000"/><w:right w:val="nil"/>'
                          '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'))
        despues = [tblpr.find(W + t) for t in ("shd", "tblLayout", "tblCellMar", "tblLook")]
        despues = [d for d in despues if d is not None]
        despues[0].addprevious(bordes) if despues else tblpr.append(bordes)  # orden del esquema OOXML
        filas = tbl.findall(W + "tr")
        for i, tr in enumerate(filas):
            for tc in tr.findall(W + "tc"):
                tcpr = tc.find(W + "tcPr")
                for viejo in tcpr.findall(W + "tcBorders") + tcpr.findall(W + "shd"):
                    tcpr.remove(viejo)
                if i == 0:
                    tcpr.find(W + "tcW").addnext(_xml('<w:tcBorders><w:bottom w:val="single" w:sz="6" w:color="000000"/></w:tcBorders>'))
                if i == len(filas) - 1:
                    for kn in tc.iter(W + "keepNext"):
                        kn.getparent().remove(kn)
