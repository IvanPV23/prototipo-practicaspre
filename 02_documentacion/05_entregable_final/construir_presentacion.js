// Presentación de la entrega final (exposición). Mismo estilo que Presentacion_Entregable1.pptx.
// Uso: NODE_PATH=<carpeta con pptxgenjs>/node_modules node construir_presentacion.js
// Las capturas ppt_*.png salen de figuras/app_recorte_*.png (recortadas al contenido).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const AQUI = __dirname;
const FIG = path.join(AQUI, "figuras");
const FIG1 = path.join(AQUI, "..", "04_entregable_parcial", "figuras");
const SALIDA = path.join(AQUI, "Presentacion_Final_Proyecto_SJM.pptx");
const APPLY = process.env.APPLY_THEME; // ruta a apply_theme.js del skill pptx (opcional)

const THEME = {
  name: "SJM Seguridad",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2933", lt1: "FFFFFF", dk2: "22344A", lt2: "F1F3F5",
    accent1: "7A2E3B", accent2: "4A6A88", accent3: "9AA8B6", accent4: "C8D1DA",
    accent5: "5F6B76", accent6: "E4E8EC", hlink: "4A6A88", folHlink: "5F6B76",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,333 × 7,5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "Sistema web de priorización de patrullaje preventivo · San Juan de Miraflores";
pres.subject = "Prácticas Preprofesionales · Entrega final";
const C = pres.SchemeColor;
const W = 13.333;
const MX = 0.6;
const CW = W - 2 * MX;
const PIE = "Informe final · Priorización de patrullaje preventivo · San Juan de Miraflores";

// ------------------------------------------------------------------ layouts
pres.defineSlideMaster({
  title: "CONTENIDO",
  background: { color: HEX.lt1 },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.35, w: CW, h: 0.3, fontSize: 10, bold: true,
      color: C.accent1, charSpacing: 2, margin: 0, valign: "middle" }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.68, w: CW, h: 0.7, fontSize: 28, bold: true,
      color: C.text2, fontFace: THEME.headFontFace, margin: 0, valign: "middle", align: "left" }, text: "" } },
    { text: { text: PIE, options: { x: MX, y: 7.05, w: 9, h: 0.25, fontSize: 9, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: W - MX - 0.6, y: 7.05, w: 0.6, h: 0.25, fontSize: 9, color: C.accent5, align: "right", margin: 0 },
});
pres.defineSlideMaster({
  title: "OSCURO",
  background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.45, w: CW, h: 0.3, fontSize: 10, bold: true,
      color: C.accent4, charSpacing: 2, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: MX, y: 1.0, w: 9.2, h: 2.3, fontSize: 30, bold: true,
      color: C.background1, fontFace: THEME.headFontFace, margin: 0, valign: "top", align: "left" }, text: "" } },
  ],
});

for (const t of ["Inicio", "Problema", "Diseño", "Prototipo", "Resultados", "Contraste", "Cierre"]) pres.addSection({ title: t });

// ------------------------------------------------------------------ utilidades
function tamPng(f) {
  const b = fs.readFileSync(f);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}
function imagen(slide, archivo, x, y, w, h, alt, alinear = "center") {
  const [pw, ph] = tamPng(archivo);
  const k = Math.min(w / pw, h / ph);
  const iw = pw * k, ih = ph * k;
  const ix = alinear === "left" ? x : x + (w - iw) / 2;
  slide.addImage({ path: archivo, x: ix, y, w: iw, h: ih, altText: alt });
  return { x: ix, y, w: iw, h: ih };
}
function nuevo(seccion, kicker, titulo) {
  const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: seccion });
  s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
  s.addText(titulo, { placeholder: "title" });
  return s;
}
function tarjeta(s, x, y, w, h, fill = C.background2) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" } });
}
function texto(s, t, o) {
  s.addText(t, { isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top", ...o });
}
function cifra(s, x, y, w, valor, etiqueta, color = C.accent1) {
  texto(s, valor, { x, y, w, h: 0.6, fontSize: 34, bold: true, color, fontFace: THEME.headFontFace });
  texto(s, etiqueta, { x, y: y + 0.62, w, h: 0.5, fontSize: 12, color: C.accent5 });
}
function leyenda(s, t, x, y, w) {
  texto(s, t, { x, y, w, h: 0.3, fontSize: 10, italic: true, color: C.accent5 });
}
function tabla(s, cab, filas, o) {
  const borde = { type: "solid", pt: 0.75, color: HEX.accent4 };
  const filasTxt = [
    cab.map((c) => ({ text: c, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } })),
    ...filas.map((f, i) => f.map((c) => (typeof c === "object" ? c : {
      text: c, options: { fill: { color: i % 2 ? HEX.lt2 : HEX.lt1 } } }))),
  ];
  s.addTable(filasTxt, { fontSize: 12, color: HEX.dk1, border: borde, margin: 0.06, valign: "middle", ...o });
}

// ------------------------------------------------------------------ 1. Portada
{
  const s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Inicio" });
  s.addText("UNIVERSIDAD NACIONAL MAYOR DE SAN MARCOS · FACULTAD DE INGENIERÍA DE SISTEMAS E INFORMÁTICA", { placeholder: "kicker" });
  s.addText("Sistema web basado en aprendizaje automático para la predicción espaciotemporal de puntos críticos y priorización de recursos de patrullaje", { placeholder: "title" });
  texto(s, "Apoyo a la gestión de seguridad ciudadana en San Juan de Miraflores, Lima",
    { x: MX, y: 3.55, w: 9.2, h: 0.4, fontSize: 16, color: C.accent4 });
  texto(s, [
    { text: "Informe final · Exposición", options: { bold: true, breakLine: true } },
    { text: "Parte I: planteamiento y diseño · Parte II: implementación, resultados y conclusiones" },
  ], { x: MX, y: 5.2, w: 6.4, h: 0.8, fontSize: 13, color: C.background1, paraSpaceAfter: 4 });
  texto(s, [
    { text: "Curso: Prácticas Preprofesionales", options: { breakLine: true } },
    { text: "Docente: [completar]", options: { breakLine: true } },
    { text: "Integrantes: [completar]", options: { breakLine: true } },
    { text: "Lima, diciembre de 2026" },
  ], { x: 7.6, y: 5.2, w: 5.1, h: 1.3, fontSize: 13, color: C.accent4 });
  s.addNotes("Presentamos el informe final del proyecto: un prototipo web que usa los datos abiertos del Centro de Control de Operaciones de la Municipalidad de San Juan de Miraflores para estimar el nivel de incidencias por microzona y turno, y ordenar las zonas donde conviene reforzar el patrullaje preventivo.");
}

// ------------------------------------------------------------------ 2. Contenido
{
  const s = nuevo("Inicio", "Estructura de la exposición", "Contenido");
  const items = [
    ["01", "Problema, objetivos e hipótesis"], ["02", "Diseño y arquitectura"], ["03", "Prototipo funcionando"],
    ["04", "Resultados por objetivo"], ["05", "Contraste de hipótesis"], ["06", "Conclusiones y recomendaciones"],
  ];
  const cw = (CW - 0.6) / 3, ch = 1.6;
  items.forEach(([n, t], i) => {
    const x = MX + (i % 3) * (cw + 0.3), y = 1.9 + Math.floor(i / 3) * (ch + 0.4);
    tarjeta(s, x, y, cw, ch);
    texto(s, n, { x: x + 0.3, y: y + 0.3, w: 1, h: 0.5, fontSize: 26, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: x + 0.3, y: y + 0.9, w: cw - 0.6, h: 0.5, fontSize: 16, bold: true, color: C.text2 });
  });
  s.addNotes("La exposición sigue lo que pide la guía: resumen del problema, objetivos e hipótesis; arquitectura; prototipo funcionando; resultados con el contraste de hipótesis; y conclusiones y recomendaciones.");
}

// ------------------------------------------------------------------ 3. Problema
{
  const s = nuevo("Problema", "01 · Planteamiento del problema", "Los datos del CCO existen, pero hoy no orientan el patrullaje");
  texto(s, [
    { text: "El CCO de la Municipalidad de San Juan de Miraflores registra las incidencias que atiende y las publica como dato abierto, con fecha, hora, turno, tipo y coordenadas.", options: { breakLine: true } },
    { text: "Se publican como eventos aislados: no hay un instrumento que las convierta en niveles estimados por zona y turno ni en un orden de prioridad explícito y revisable.", options: { breakLine: true } },
    { text: "El operador decide con recursos limitados en qué zonas y turnos reforzar la presencia preventiva." },
  ], { x: MX, y: 1.75, w: 6.9, h: 3.2, fontSize: 16, paraSpaceAfter: 12 });
  const xs = 8.1;
  cifra(s, xs, 1.7, 4.6, "2 592", "incidencias registradas por el CCO (16 may – 10 jun 2026)");
  cifra(s, xs, 3.0, 4.6, "86", "microzonas de 500 m con registros en el distrito");
  cifra(s, xs, 4.3, 4.6, "74,5 %", "de los registros proviene de las cámaras del CECOP");
  tarjeta(s, MX, 5.75, CW, 1.0);
  texto(s, [
    { text: "Problema general: ", options: { bold: true, color: C.accent1 } },
    { text: "¿En qué medida un sistema web con aprendizaje automático, entrenado con incidencias georreferenciadas del CCO, puede estimar el nivel de incidencias por microzona y turno y ordenar puntos críticos para apoyar la priorización del patrullaje?", options: { italic: true } },
  ], { x: MX + 0.3, y: 5.9, w: CW - 0.6, h: 0.75, fontSize: 14, valign: "middle" });
  s.addNotes("El problema no es la falta de datos, sino que no se convierten en una herramienta de decisión. Tres de cada cuatro registros vienen de cámaras, por eso hablamos de incidencias registradas y no de delitos.");
}

// ------------------------------------------------------------------ 4. Objetivos
{
  const s = nuevo("Problema", "07 · Objetivos", "Objetivos de la investigación");
  tarjeta(s, MX, 1.65, CW, 1.05);
  texto(s, [
    { text: "Objetivo general  ", options: { bold: true, color: C.accent1 } },
    { text: "Desarrollar un prototipo web basado en aprendizaje automático que estime niveles de incidencias por microzona y turno en San Juan de Miraflores y genere un ranking de puntos críticos para apoyar la priorización de recursos de patrullaje." },
  ], { x: MX + 0.3, y: 1.75, w: CW - 0.6, h: 0.85, fontSize: 14, valign: "middle" });
  const oe = [
    ["OE1", "Recopilar, depurar y validar los datos del CCO, con el SIDPOL como contexto."],
    ["OE2", "Definir microzonas y variables históricas sin información futura."],
    ["OE3", "Entrenar, calibrar y comparar tres modelos con validación temporal y una línea base."],
    ["OE4", "Implementar una priorización explicable: nivel, gravedad y frecuencia."],
    ["OE5", "Desarrollar la aplicación web: mapa, ranking, detalle y tablero."],
    ["OE6", "Segundo nivel: registrar recursos y asignarlos sin exceder lo declarado."],
  ];
  const cw = (CW - 0.6) / 3, ch = 1.75;
  oe.forEach(([n, t], i) => {
    const x = MX + (i % 3) * (cw + 0.3), y = 2.95 + Math.floor(i / 3) * (ch + 0.25);
    tarjeta(s, x, y, cw, ch);
    texto(s, n, { x: x + 0.25, y: y + 0.2, w: 1, h: 0.35, fontSize: 16, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: x + 0.25, y: y + 0.65, w: cw - 0.5, h: ch - 0.8, fontSize: 14 });
  });
  s.addNotes("Seis objetivos específicos, uno por cada etapa del flujo: datos, microzonas y variables, modelos, priorización, aplicación y, como segundo nivel, el módulo de recursos con datos ilustrativos.");
}

// ------------------------------------------------------------------ 5. Hipótesis
{
  const s = nuevo("Problema", "08 · Hipótesis", "Tres hipótesis, contrastadas con α = 0,05");
  const hs = [
    ["H1 · General", "En el periodo de prueba, al menos un modelo de ensamble (Random Forest o Gradient Boosting) obtiene un Macro F1 mayor que la regresión logística y que la línea base de persistencia.", "H0: ningún ensamble supera a ambos."],
    ["HE1 · Variables", "Las variables de historial reciente (conteos previos y promedios móviles) tienen mayor importancia en el modelo que las de calendario.", "Importancia por permutación."],
    ["HE2 · Concentración", "Las incidencias registradas se concentran espacialmente: una fracción reducida de las microzonas acumula la mayor parte de los registros.", "Distribución entre las 121 celdas."],
  ];
  const cw = (CW - 0.6) / 3;
  hs.forEach(([t, d, n], i) => {
    const x = MX + i * (cw + 0.3), y = 1.75, h = 4.6;
    tarjeta(s, x, y, cw, h);
    texto(s, t, { x: x + 0.3, y: y + 0.3, w: cw - 0.6, h: 0.45, fontSize: 18, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, d, { x: x + 0.3, y: y + 0.95, w: cw - 0.6, h: 2.6, fontSize: 15 });
    texto(s, n, { x: x + 0.3, y: y + h - 0.7, w: cw - 0.6, h: 0.4, fontSize: 12, italic: true, color: C.accent5 });
  });
  leyenda(s, "Con 18 días de datos el contraste es exploratorio: no se busca generalización estadística.", MX, 6.55, CW);
  s.addNotes("H1 compara modelos, HE1 qué variables aportan más y HE2 si las incidencias se concentran. Las tres se contrastan en el periodo de prueba del 5 al 8 de junio, que no se usó para ninguna decisión de diseño.");
}

// ------------------------------------------------------------------ 6. Diseño y muestra
{
  const s = nuevo("Diseño", "09–10 · Tipo de investigación, población y muestra", "Aplicada, cuantitativa y con validación temporal");
  const flujo = [["2 592", "registros publicados"], ["2 580", "incidencias depuradas"], ["86", "microzonas activas de 500 m"], ["4 644", "observaciones (86 × 18 días × 3 turnos)"]];
  const fw = 2.75;
  flujo.forEach(([v, e], i) => {
    const x = MX + i * (fw + 0.4), oscuro = i === 3;
    tarjeta(s, x, 1.7, fw, 1.35, oscuro ? C.text2 : C.background2);
    texto(s, v, { x: x + 0.25, y: 1.82, w: fw - 0.5, h: 0.55, fontSize: 28, bold: true, fontFace: THEME.headFontFace, color: oscuro ? C.background1 : C.accent1 });
    texto(s, e, { x: x + 0.25, y: 2.42, w: fw - 0.5, h: 0.5, fontSize: 12, color: oscuro ? C.accent4 : C.accent5 });
    if (i < 3) texto(s, "›", { x: x + fw + 0.08, y: 2.05, w: 0.25, h: 0.5, fontSize: 24, color: C.accent3, align: "center" });
  });
  imagen(s, path.join(FIG1, "fig_particion.png"), MX, 3.35, 8.2, 3.5, "Incidencias por día y partición temporal", "left");
  const ps = [["Entrenamiento", "22–31 may · 10 días"], ["Validación", "1–4 jun · 4 días · elige el modelo"], ["Prueba", "5–8 jun · 4 días · solo evalúa"]];
  ps.forEach(([t, d], i) => {
    const y = 3.45 + i * 1.12;
    tarjeta(s, 9.15, y, 3.58, 0.95);
    texto(s, t, { x: 9.4, y: y + 0.12, w: 3.1, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
    texto(s, d, { x: 9.4, y: y + 0.5, w: 3.1, h: 0.35, fontSize: 12, color: C.accent5 });
  });
  s.addNotes("Investigación aplicada, cuantitativa, no experimental y longitudinal retrospectiva. La unidad de modelado es microzona, fecha y turno. Se aprende del pasado y se evalúa después: entrenamiento, validación para elegir el modelo y prueba reservada.");
}

// ------------------------------------------------------------------ 7. Arquitectura
{
  const s = nuevo("Diseño", "12 · Diseño del modelo y arquitectura", "Un pipeline por lotes y una aplicación de solo consulta");
  imagen(s, path.join(FIG, "fig_arquitectura.png"), MX, 1.6, 8.3, 5.2, "Arquitectura del prototipo", "left");
  const ps = [
    ["Reproducible", "Un comando ejecuta todo el flujo y produce las mismas cifras."],
    ["Separación de funciones", "La aplicación solo consulta: nunca entrena ni modifica el modelo."],
    ["Por capas", "Páginas, servicios y repositorios sobre SQLite (12 tablas)."],
    ["Local", "Corre en una computadora personal, sin tarjeta gráfica."],
  ];
  ps.forEach(([t, d], i) => {
    const y = 1.75 + i * 1.25;
    texto(s, t, { x: 9.3, y, w: 3.45, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
    texto(s, d, { x: 9.3, y: y + 0.38, w: 3.45, h: 0.75, fontSize: 13, color: C.text1 });
  });
  s.addNotes("La arquitectura no cambió respecto al parcial. El pipeline ingiere el CSV oficial, verifica su huella, arma la grilla, calcula variables, entrena y calibra. La aplicación Streamlit solo lee la base de datos y el modelo vigente.");
}

// ------------------------------------------------------------------ 8. Priorización
{
  const s = nuevo("Diseño", "12 · Diseño del modelo y arquitectura", "Del nivel estimado a una prioridad explicable");
  texto(s, "Variables predictoras (17, todas con información anterior a la fecha)", { x: MX, y: 1.7, w: 6.3, h: 0.35, fontSize: 14, bold: true, color: C.accent1 });
  const vs = [["9", "Historial de la microzona", "conteos previos, promedios de 3 y 7 días, gravedad reciente"], ["2", "Vecindad", "incidencias de las 8 celdas vecinas"], ["3", "Calendario", "día de la semana, fin de semana, turno"], ["3", "Contexto del distrito", "nivel reciente de todo el distrito"]];
  vs.forEach(([n, t, d], i) => {
    const y = 2.2 + i * 0.85;
    texto(s, n, { x: MX, y, w: 0.6, h: 0.6, fontSize: 26, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: MX + 0.75, y, w: 5.5, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
    texto(s, d, { x: MX + 0.75, y: y + 0.32, w: 5.5, h: 0.3, fontSize: 12, color: C.accent5 });
  });
  texto(s, [
    { text: "Modelos comparados: ", options: { bold: true, color: C.text2 } },
    { text: "regresión logística, Random Forest y Gradient Boosting frente a la línea base de persistencia, con pesos de clase y calibración posterior." },
  ], { x: MX, y: 5.75, w: 6.3, h: 0.9, fontSize: 13 });
  tarjeta(s, 7.3, 1.7, 5.43, 4.95);
  texto(s, "Prioridad de cada microzona", { x: 7.6, y: 1.9, w: 4.8, h: 0.3, fontSize: 13, bold: true, color: C.accent1 });
  texto(s, "P = 0,5·R + 0,3·G + 0,2·F", { x: 7.6, y: 2.3, w: 4.9, h: 0.7, fontSize: 28, bold: true, color: C.text2, fontFace: THEME.headFontFace });
  const comp = [["R", "Nivel estimado", "valor esperado del nivel según las probabilidades calibradas"], ["G", "Gravedad histórica", "escala de 1 a 5 por tipo de incidencia, últimos 7 días"], ["F", "Frecuencia reciente", "incidencias de la microzona en los últimos 7 días"]];
  comp.forEach(([l, t, d], i) => {
    const y = 3.3 + i * 0.9;
    texto(s, l, { x: 7.6, y, w: 0.5, h: 0.5, fontSize: 22, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: 8.2, y, w: 4.3, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
    texto(s, d, { x: 8.2, y: y + 0.32, w: 4.3, h: 0.5, fontSize: 12, color: C.accent5 });
  });
  texto(s, "Los pesos son ajustables en la aplicación y la ficha de detalle muestra el aporte de cada componente.", { x: 7.6, y: 6.0, w: 4.9, h: 0.5, fontSize: 12, italic: true, color: C.accent5 });
  s.addNotes("El modelo estima la probabilidad de cada nivel: Bajo sin incidencias, Medio con una y Alto con dos o más. La prioridad combina ese nivel con la gravedad y la frecuencia recientes, y el operador puede cambiar los pesos.");
}

// ------------------------------------------------------------------ 9–11. Prototipo
function dosCapturas(kicker, titulo, a, b, notas) {
  const s = nuevo("Prototipo", kicker, titulo);
  const cw = (CW - 0.5) / 2, h = 4.75;
  [a, b].forEach(([f, cap], i) => {
    const x = MX + i * (cw + 0.5);
    const r = imagen(s, path.join(FIG, f), x, 1.65, cw, h, cap);
    s.addShape(pres.shapes.RECTANGLE, { x: r.x, y: r.y, w: r.w, h: r.h, fill: { type: "none" }, line: { color: HEX.accent4, width: 0.75 } });
    leyenda(s, cap, x, 1.65 + r.h + 0.12, cw);
  });
  s.addNotes(notas);
  return s;
}
dosCapturas("03 · Prototipo funcionando", "Inicio y mapa: el turno de un vistazo",
  ["ppt_01_Inicio.png", "Inicio: microzona sugerida, zonas prioritarias y reparto por nivel (9 jun, mañana)"],
  ["ppt_03_Mapa.png", "Mapa: nivel estimado por microzona sobre OpenStreetMap, con las diez primeras numeradas"],
  "La barra lateral fija la fecha, el turno y los pesos para todas las páginas. Inicio resume el turno y el mapa muestra dónde están las microzonas de nivel Alto. En la demostración en vivo cambiamos el turno y se actualiza todo.");
dosCapturas("03 · Prototipo funcionando", "Ranking y detalle: cada posición se explica",
  ["ppt_02_Ranking.png", "Ranking: orden por prioridad P con sus componentes R, G y F"],
  ["ppt_04_Detalle_de_microzona.png", "Detalle: aporte de cada componente, probabilidad de cada nivel e historial"],
  "El ranking ordena las 86 microzonas y se puede filtrar por sector o descargar. Al elegir una fila se abre el detalle, que explica por qué esa zona está en esa posición.");
dosCapturas("03 · Prototipo funcionando", "Tablero analítico y recursos de patrullaje",
  ["ppt_05_Tablero.png", "Tablero: incidencias por día, por día de la semana y turno, y por tipo"],
  ["ppt_06_Recursos.png", "Recursos (segundo nivel): disponibilidad y asignación manual, datos ilustrativos"],
  "El tablero describe el extracto completo. Recursos es el segundo nivel previsto desde el parcial: los recursos se ingresan a mano como ejemplo y la base de datos impide asignar más de lo declarado.");

// ------------------------------------------------------------------ 12. Implementación
{
  const s = nuevo("Prototipo", "13 · Implementación de la solución", "Implementación reproducible y probada");
  cifra(s, MX, 1.75, 3.6, "74 / 74", "pruebas automáticas aprobadas (pytest)");
  cifra(s, MX, 3.05, 3.6, "≈ 40 s", "entrenamiento, búsqueda de hiperparámetros y calibración");
  cifra(s, MX, 4.35, 3.6, "12", "tablas SQLite con claves foráneas y dos disparadores");
  texto(s, "Python 3.10 · pandas · scikit-learn · SciPy · Streamlit · Folium · Plotly · SQLite · Ruff", { x: MX, y: 5.75, w: 3.7, h: 0.9, fontSize: 12, color: C.accent5 });
  tabla(s, ["Módulo", "Pruebas", "Qué se verifica"], [
    ["Ingesta", "5", "Conteos, identificadores únicos y huella sha256"],
    ["Partición", "5", "Periodos contiguos y sin solapamiento"],
    ["Tabla de modelado", "6", "Ceros incluidos; filas = microzonas × fechas × 3"],
    ["No fuga de información", "7", "Las variables no cambian al alterar el futuro"],
    ["Modelos y calibración", "10", "Modelo vigente elegido por validación"],
    ["Reproducibilidad", "4", "Misma semilla, mismas métricas"],
    ["Priorización", "6", "R, G, F y P entre 0 y 1; orden correcto"],
    ["Base de datos y recursos", "12", "No se asigna más de lo disponible"],
    ["Servicios e informe", "10", "Contrato del ranking y de las consultas"],
    ["Aplicación web", "9", "Cada página carga; el ranking cambia con el turno"],
  ], { x: 4.7, y: 1.75, w: 8.03, colW: [2.5, 0.95, 4.58], rowH: 0.42 });
  s.addNotes("Todo el sistema es un paquete de Python con una línea de comandos y la aplicación. Las 74 pruebas verifican que cada módulo funciona y, sobre todo, que no hay fuga de información y que los resultados se reproducen.");
}

// ------------------------------------------------------------------ 13. OE1–OE2
{
  const s = nuevo("Resultados", "14.1–14.2 · Datos, microzonas y variables (OE1–OE2)", "Datos completos en ubicación y el historial como mejor señal");
  const k = [["2 580", "incidencias tras depurar (12 fuera del distrito)"], ["98,8 %", "de las coordenadas dentro del límite distrital"], ["18 de 26", "días utilizables para modelar"], ["71,1 %", "de las observaciones sin incidencias"]];
  k.forEach(([v, e], i) => {
    const x = MX + (i % 2) * 2.55, y = 1.75 + Math.floor(i / 2) * 1.55;
    tarjeta(s, x, y, 2.35, 1.35);
    texto(s, v, { x: x + 0.2, y: y + 0.15, w: 2, h: 0.55, fontSize: 24, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, e, { x: x + 0.2, y: y + 0.72, w: 2, h: 0.55, fontSize: 12, color: C.accent5 });
  });
  texto(s, "El SIDPOL confirma que mayo y junio de 2026 están dentro de la variación habitual del distrito; el aumento del registro en junio viene de las cámaras.", { x: MX, y: 4.95, w: 4.9, h: 1.2, fontSize: 13 });
  const r = imagen(s, path.join(FIG, "fig_importancia_grupos.png"), 5.9, 1.75, 6.83, 4.4, "Importancia por permutación por grupo de variables");
  leyenda(s, "Caída del Macro F1 en validación al permutar cada grupo (20 repeticiones).", 5.9, 1.75 + r.h + 0.12, 6.83);
  s.addNotes("El extracto está completo en los campos que usa el modelo, pero cubre pocos días. Al permutar el historial de la microzona, el Macro F1 de la regresión logística cae 0,142, frente a 0,044 del calendario: el historial es lo que más aporta en los tres modelos.");
}

// ------------------------------------------------------------------ 14. OE3 comparación
{
  const s = nuevo("Resultados", "14.3 · Desempeño de los modelos (OE3)", "Random Forest lidera en prueba, pero por márgenes pequeños");
  const r = imagen(s, path.join(FIG, "fig_comparacion_modelos.png"), MX, 1.7, 6.6, 3.6, "Macro F1 en validación y prueba con IC 95 %", "left");
  leyenda(s, "Puntos: prueba (5–8 jun) con IC 95 % bootstrap. Rombos: validación (1–4 jun).", MX, 1.7 + r.h + 0.1, 6.6);
  const neg = (t) => ({ text: t, options: { bold: true, fill: { color: HEX.accent6 } } });
  tabla(s, ["Modelo", "Macro F1 valid.", "Macro F1 prueba", "IC 95 % prueba"], [
    ["Línea base (persistencia)", "0,439", "0,432", "[0,416; 0,452]"],
    ["Regresión logística (vigente)", "0,480", "0,435", "[0,406; 0,456]"],
    [neg("Random Forest"), neg("0,477"), neg("0,448"), neg("[0,422; 0,466]")],
    ["Gradient Boosting", "0,474", "0,441", "[0,416; 0,465]"],
  ], { x: 7.55, y: 1.75, w: 5.18, colW: [2.0, 0.95, 0.95, 1.28], rowH: 0.5 });
  tarjeta(s, 7.55, 4.6, 5.18, 1.9);
  texto(s, [
    { text: "Lectura: ", options: { bold: true, color: C.accent1 } },
    { text: "la regresión logística fue la mejor en validación y es el modelo vigente, como fijaba el protocolo. En prueba gana Random Forest, pero los intervalos se superponen y el orden cambia de un día a otro." },
  ], { x: 7.8, y: 4.75, w: 4.7, h: 1.6, fontSize: 13 });
  s.addNotes("El modelo vigente se eligió en validación antes de mirar la prueba, para no sesgar la evaluación. En prueba Random Forest obtiene 0,448 frente a 0,432 de la línea base: una diferencia de 0,016 con intervalos que se superponen.");
}

// ------------------------------------------------------------------ 15. Calibración
{
  const s = nuevo("Resultados", "14.3 · Desempeño de los modelos (OE3)", "La calibración corrige la sobreestimación del nivel Alto");
  const r = imagen(s, path.join(FIG, "fig_calibracion.png"), MX, 1.75, 7.4, 3.6, "Observaciones estimadas en nivel Alto antes y después de calibrar", "left");
  leyenda(s, "Porcentaje de observaciones estimadas en nivel Alto en prueba; la línea marca el 13,8 % observado.", MX, 1.75 + r.h + 0.12, 7.4);
  const ps = [
    ["34,3 % → 22,5 %", "regresión logística, sin calibrar y calibrada"],
    ["11,1 % y 11,2 %", "Random Forest y Gradient Boosting calibrados, cerca del 13,8 % real"],
    ["47 % / 29 %", "del nivel Alto se detecta, con 29 % de precisión (modelo vigente)"],
  ];
  ps.forEach(([v, e], i) => {
    const y = 1.75 + i * 1.5;
    tarjeta(s, 8.4, y, 4.33, 1.3);
    texto(s, v, { x: 8.65, y: y + 0.15, w: 3.9, h: 0.5, fontSize: 22, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, e, { x: 8.65, y: y + 0.7, w: 3.9, h: 0.5, fontSize: 12, color: C.accent5 });
  });
  texto(s, "El nivel Medio (una sola incidencia) es el más difícil: la diferencia entre una y dos incidencias depende en buena parte del azar.", { x: MX, y: 6.05, w: 7.4, h: 0.7, fontSize: 13 });
  s.addNotes("Sin calibrar, los modelos marcaban como Alto mucho más de lo que ocurrió, porque se entrenaron con pesos de clase. La calibración con validación los acercó a la proporción real sin empeorar el Macro F1.");
}

// ------------------------------------------------------------------ 16. OE4–OE6
{
  const s = nuevo("Resultados", "14.4–14.6 · Priorización, aplicación y recursos (OE4–OE6)", "Un ranking explicable y una aplicación que cumple sus requisitos");
  const alto = (t) => ({ text: t, options: { align: "center" } });
  tabla(s, ["N.º", "Microzona", "Sector", "Nivel", "R", "G", "F", "P"], [
    ["1", "MZ-0036", "Sector I", alto("Alto"), "0,85", "0,45", "0,72", "0,70"],
    ["2", "MZ-0031", "Sector II", alto("Alto"), "0,76", "0,53", "0,82", "0,70"],
    ["3", "MZ-0051", "Sector III", alto("Medio"), "0,48", "0,61", "0,75", "0,57"],
    ["4", "MZ-0042", "Sector I", alto("Alto"), "0,62", "0,55", "0,44", "0,56"],
    ["5", "MZ-0050", "Sector III", alto("Alto"), "0,59", "0,55", "0,43", "0,55"],
  ], { x: MX, y: 1.75, w: 7.0, colW: [0.55, 1.25, 1.15, 0.9, 0.75, 0.8, 0.8, 0.8], rowH: 0.48, align: "center" });
  leyenda(s, "Cinco primeras microzonas del ranking para el 9 de junio de 2026, turno mañana.", MX, 4.75, 7.0);
  texto(s, "MZ-0051 queda tercera con nivel Medio: su frecuencia reciente es la segunda más alta y su gravedad (0,61) supera a la de las dos primeras.", { x: MX, y: 5.3, w: 7.0, h: 1.0, fontSize: 14 });
  const ps = [["26 de 86", "microzonas en nivel Alto para la fecha operativa"], ["7 / 7", "requisitos funcionales de la aplicación cumplidos"], ["6 pruebas", "y dos disparadores impiden asignar más recursos de los declarados"]];
  ps.forEach(([v, e], i) => {
    const y = 1.75 + i * 1.6;
    tarjeta(s, 8.1, y, 4.63, 1.4);
    texto(s, v, { x: 8.35, y: y + 0.15, w: 4.1, h: 0.55, fontSize: 26, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, e, { x: 8.35, y: y + 0.78, w: 4.1, h: 0.5, fontSize: 12, color: C.accent5 });
  });
  s.addNotes("La prioridad no repite solo el nivel estimado: combina los tres criterios y cada posición se puede explicar. La aplicación cumple los siete requisitos funcionales y el módulo de recursos nunca permite asignar más de lo declarado.");
}

// ------------------------------------------------------------------ 17. Contraste
{
  const s = nuevo("Contraste", "14.8 · Contraste de hipótesis", "H1 no se acepta; HE1 y HE2 se aceptan");
  const dec = (t, ok) => ({ text: t, options: { bold: true, color: ok ? HEX.dk2 : HEX.accent1, fill: { color: ok ? HEX.accent6 : "F3E6E8" } } });
  tabla(s, ["Hipótesis", "Prueba estadística", "Resultado", "Decisión"], [
    [{ text: "H1 · Un ensamble supera a la regresión logística y a la persistencia", options: { bold: true } },
      "Bootstrap pareado de la diferencia de Macro F1 (2 000 réplicas)",
      "RF − persistencia = +0,016; IC 95 % [−0,020; 0,056]; p = 0,21",
      dec("No se acepta H1 (no se rechaza H0)", false)],
    [{ text: "HE1 · El historial importa más que el calendario", options: { bold: true } },
      "Prueba t de Welch sobre 20 repeticiones de la permutación",
      "Caída 0,142 frente a 0,044 (regresión logística); t = 22,1; p < 0,001",
      dec("Se acepta HE1", true)],
    [{ text: "HE2 · Las incidencias se concentran espacialmente", options: { bold: true } },
      "Chi-cuadrado de bondad de ajuste frente a un reparto uniforme",
      "χ² = 2 929,7; gl = 120; p < 0,001; índice de Gini 0,63",
      dec("Se acepta HE2", true)],
  ], { x: MX, y: 1.7, w: CW, colW: [3.4, 3.0, 3.4, 2.33], rowH: [0.45, 1.0, 1.0, 1.0], fontSize: 13 });
  tarjeta(s, MX, 5.55, CW, 1.2);
  texto(s, [
    { text: "Por qué H1 no se acepta: ", options: { bold: true, color: C.accent1 } },
    { text: "Random Forest supera a la línea base, pero con cuatro días de prueba la diferencia no es significativa (α = 0,05). Lo mismo ocurre frente a la regresión logística (p = 0,20). Es el mismo hallazgo de Wheeler y Steenbeek (2021)." },
  ], { x: MX + 0.3, y: 5.65, w: CW - 0.6, h: 1.0, fontSize: 14, valign: "middle" });
  s.addNotes("Este es el resultado central. H1 no se acepta: la ventaja de Random Forest existe en la cifra puntual, pero el intervalo de confianza incluye el cero. HE1 y HE2 se aceptan con p menor a 0,001: el historial reciente es la mejor señal y las incidencias se concentran en pocas microzonas.");
}

// ------------------------------------------------------------------ 18. Discusión
{
  const s = nuevo("Contraste", "15 · Discusión", "Coincidimos con la literatura; el límite es el periodo corto");
  const cw = (CW - 0.4) / 2;
  tarjeta(s, MX, 1.7, cw, 4.95);
  texto(s, "Coincidencias con los antecedentes", { x: MX + 0.3, y: 1.9, w: cw - 0.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
  texto(s, [
    { text: "Chainey et al. (2008): ", options: { bold: true } }, { text: "el historial anticipa la concentración futura; aquí el orden de microzonas es estable (Spearman 0,82).", options: { breakLine: true } },
    { text: "Wheeler y Steenbeek (2021): ", options: { bold: true } }, { text: "Random Forest supera solo ligeramente al conteo previo; aquí, por 0,016 y sin significancia.", options: { breakLine: true } },
    { text: "Perry et al. (2013): ", options: { bold: true } }, { text: "la predicción apoya la decisión, no la reemplaza; aquí la prioridad es explicable y los pesos ajustables." },
  ], { x: MX + 0.3, y: 2.45, w: cw - 0.6, h: 4.0, fontSize: 14, paraSpaceAfter: 10 });
  const x2 = MX + cw + 0.4;
  tarjeta(s, x2, 1.7, cw, 4.95);
  texto(s, "Limitaciones", { x: x2 + 0.3, y: 1.9, w: cw - 0.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
  texto(s, [
    { text: "Cuatro días de prueba: los intervalos miden unas cuatro centésimas, el doble de la diferencia entre modelos.", options: { bullet: true, breakLine: true } },
    { text: "Tres de cada cuatro registros vienen de cámaras: la concentración refleja también dónde están.", options: { bullet: true, breakLine: true } },
    { text: "Sin datos de exposición (población o flujo por microzona): los conteos no son tasas.", options: { bullet: true, breakLine: true } },
    { text: "Recursos ilustrativos y sin evaluación con operadores del CCO.", options: { bullet: true } },
  ], { x: x2 + 0.3, y: 2.45, w: cw - 0.6, h: 4.0, fontSize: 14, paraSpaceAfter: 10 });
  s.addNotes("Los resultados coinciden con los antecedentes: el historial predice y los modelos complejos aportan poco frente a una regla simple. Mohler et al. no es comparable porque no hicimos ensayos de campo. La principal limitación es la cobertura temporal.");
}

// ------------------------------------------------------------------ 19. Conclusiones
{
  const s = nuevo("Cierre", "16 · Conclusiones", "Conclusiones");
  const cs = [
    ["OE1", "Datos del CCO depurados y validados: 2 580 incidencias, 18 días útiles; el SIDPOL confirma que el periodo es representativo."],
    ["OE2", "86 microzonas y 4 644 observaciones con 17 variables sin fuga; el historial reciente es lo más útil (se acepta HE1)."],
    ["OE3", "Random Forest alcanza 0,448 de Macro F1 frente a 0,432 de la línea base, sin significancia: no se acepta H1."],
    ["OE4", "La prioridad P = 0,5·R + 0,3·G + 0,2·F ordena las 86 microzonas y explica cada posición."],
    ["OE5", "Aplicación de seis páginas que cumple sus requisitos y pasa sus pruebas automáticas."],
    ["OE6", "Registro de recursos y asignación manual que la base de datos impide exceder."],
  ];
  const cw = (CW - 0.3) / 2, ch = 1.15;
  cs.forEach(([n, t], i) => {
    const x = MX + (i % 2) * (cw + 0.3), y = 1.65 + Math.floor(i / 2) * (ch + 0.2);
    tarjeta(s, x, y, cw, ch);
    texto(s, n, { x: x + 0.25, y: y + 0.15, w: 0.8, h: 0.4, fontSize: 16, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: x + 1.05, y: y + 0.15, w: cw - 1.3, h: ch - 0.3, fontSize: 14 });
  });
  tarjeta(s, MX, 5.6, CW, 1.1, C.text2);
  texto(s, [
    { text: "General: ", options: { bold: true, color: C.accent4 } },
    { text: "el prototipo funciona de principio a fin y es reproducible. Su capacidad predictiva es modesta, se apoya en el historial reciente de un registro concentrado en pocas microzonas, y su uso operativo requiere más datos." },
  ], { x: MX + 0.3, y: 5.7, w: CW - 0.6, h: 0.9, fontSize: 14, color: C.background1, valign: "middle" });
  s.addNotes("Una conclusión por objetivo específico y la conclusión general. Lo más importante: el sistema completo funciona y es honesto con sus datos; con 18 días no se puede afirmar que un modelo de ensamble supere a una regla simple.");
}

// ------------------------------------------------------------------ 20. Recomendaciones
{
  const s = nuevo("Cierre", "17 · Recomendaciones", "Recomendaciones");
  const rs = [
    ["Reentrenar con más datos", "al menos tres meses, con fines de semana y feriados en la validación, antes de cualquier uso operativo."],
    ["Revisar la selección del modelo", "si con más datos Random Forest mantiene su ventaja, debería reemplazar a la regresión logística."],
    ["Probar otras formulaciones", "un modelo de conteo (Poisson o binomial negativa) o dos niveles (Alto frente al resto)."],
    ["Incorporar datos de exposición", "ubicación de las cámaras, población o flujo de personas por microzona."],
    ["Validar con el CCO", "la escala de gravedad, y evaluar la herramienta con operadores mediante un piloto."],
    ["Mantener el uso responsable", "presentar los niveles como incidencias registradas, no como delitos, y dejar la decisión al operador."],
  ];
  rs.forEach(([t, d], i) => {
    const y = 1.75 + i * 0.85;
    texto(s, String(i + 1).padStart(2, "0"), { x: MX, y, w: 0.7, h: 0.6, fontSize: 22, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, [{ text: t + ": ", options: { bold: true, color: C.text2 } }, { text: d }], { x: MX + 0.85, y: y + 0.08, w: CW - 0.85, h: 0.6, fontSize: 16 });
  });
  s.addNotes("La recomendación principal es acumular más datos y repetir la evaluación; el sistema ya acepta nuevos extractos del CCO sin cambiar el código.");
}

// ------------------------------------------------------------------ 21. Cierre
{
  const s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Cierre" });
  s.addText("SÍNTESIS", { placeholder: "kicker" });
  s.addText("Un prototipo completo, reproducible y honesto con sus datos", { placeholder: "title" });
  const cs = [["01", "Datos y diseño", "Datos abiertos del CCO depurados, microzonas de 500 m y validación temporal sin fuga."], ["02", "Prototipo", "Pipeline reproducible y aplicación de seis páginas con 74 pruebas automáticas."], ["03", "Evidencia", "El historial predice y las incidencias se concentran; el ensamble aún no supera a una regla simple."]];
  const cw = (CW - 0.6) / 3;
  cs.forEach(([n, t, d], i) => {
    const x = MX + i * (cw + 0.3), y = 3.2;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: cw, h: 2.2, fill: { color: C.text1 }, line: { type: "none" } });
    texto(s, n, { x: x + 0.3, y: y + 0.25, w: 1, h: 0.45, fontSize: 20, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
    texto(s, t, { x: x + 0.3, y: y + 0.75, w: cw - 0.6, h: 0.35, fontSize: 16, bold: true, color: C.background1 });
    texto(s, d, { x: x + 0.3, y: y + 1.15, w: cw - 0.6, h: 0.95, fontSize: 13, color: C.accent4 });
  });
  texto(s, "Gracias · ¿Preguntas?", { x: MX, y: 6.0, w: 6, h: 0.5, fontSize: 20, color: C.background1, fontFace: THEME.headFontFace });
  texto(s, "github.com/IvanPV23/prototipo-practicaspre", { x: 6.7, y: 6.1, w: 6.03, h: 0.4, fontSize: 12, color: C.accent4, align: "right" });
  s.addNotes("Cerramos con la síntesis y abrimos las preguntas. El repositorio contiene los datos, el código, las pruebas y los scripts del informe.");
}

(async () => {
  await pres.writeFile({ fileName: SALIDA });
  if (APPLY) await require(APPLY).applyTheme(SALIDA, THEME);
  console.log("OK", SALIDA);
})();
