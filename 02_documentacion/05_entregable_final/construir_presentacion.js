// Presentación de la entrega final (exposición). Mismo estilo que Presentacion_Entregable1.pptx.
// Recorre el informe de inicio a fin y pone el énfasis en cuatro ejes: propuesta, aporte,
// modelo y algoritmo, y prototipo.
// Uso: NODE_PATH=<carpeta con pptxgenjs>/node_modules [APPLY_THEME=<apply_theme.js>] node construir_presentacion.js
// Las capturas ppt_*.png salen de figuras/app_recorte_*.png (recortadas al contenido).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const AQUI = __dirname;
const FIG = path.join(AQUI, "figuras");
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
    { placeholder: { options: { name: "kicker", type: "body", x: MX, y: 0.35, w: 9, h: 0.3, fontSize: 10, bold: true,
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

const SECCIONES = ["Inicio", "Propuesta", "Aporte", "Modelo y algoritmo", "Prototipo", "Cierre"];
for (const t of SECCIONES) pres.addSection({ title: t });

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
function texto(s, t, o) {
  s.addText(t, { isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top", ...o });
}
// Etiqueta del eje destacado (propuesta, aporte, modelo y algoritmo, prototipo), arriba a la derecha.
function eje(s, nombre) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: W - MX - 2.6, y: 0.3, w: 2.6, h: 0.38, rectRadius: 0.19,
    fill: { color: C.accent1 }, line: { type: "none" }, objectName: "Eje" });
  texto(s, nombre.toUpperCase(), { x: W - MX - 2.6, y: 0.3, w: 2.6, h: 0.38, fontSize: 11, bold: true,
    color: C.background1, align: "center", valign: "middle", charSpacing: 1 });
}
function nuevo(seccion, kicker, titulo, ejeNombre) {
  const s = pres.addSlide({ masterName: "CONTENIDO", sectionTitle: seccion });
  s.addText(kicker.toUpperCase(), { placeholder: "kicker" });
  s.addText(titulo, { placeholder: "title" });
  if (ejeNombre) eje(s, ejeNombre);
  return s;
}
function tarjeta(s, x, y, w, h, fill = C.background2) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { type: "none" } });
}
function cifra(s, x, y, w, valor, etiqueta, color = C.accent1) {
  texto(s, valor, { x, y, w, h: 0.6, fontSize: 34, bold: true, color, fontFace: THEME.headFontFace });
  texto(s, etiqueta, { x, y: y + 0.62, w, h: 0.5, fontSize: 12, color: C.accent5 });
}
function leyenda(s, t, x, y, w) {
  texto(s, t, { x, y, w, h: 0.3, fontSize: 10, italic: true, color: C.accent5 });
}
function circulo(s, x, y, d, n, fill = C.accent1) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" } });
  texto(s, String(n), { x, y, w: d, h: d, fontSize: 16, bold: true, color: C.background1, align: "center", valign: "middle",
    fontFace: THEME.headFontFace });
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

// Portadilla oscura de cada eje.
function portadilla(seccion, n, titulo, lema, puntos, notas) {
  const s = pres.addSlide({ masterName: "OSCURO", sectionTitle: seccion });
  s.addText(`EJE ${n} DE 04`, { placeholder: "kicker" });
  texto(s, n, { x: MX, y: 1.3, w: 3, h: 1.3, fontSize: 72, bold: true, color: C.accent4, fontFace: THEME.headFontFace });
  texto(s, titulo, { x: MX, y: 2.75, w: 11, h: 0.9, fontSize: 40, bold: true, color: C.background1, fontFace: THEME.headFontFace });
  texto(s, lema, { x: MX, y: 3.75, w: 11, h: 0.6, fontSize: 18, color: C.accent4 });
  texto(s, puntos.map((t, k) => ({ text: t, options: { bullet: true, ...(k < puntos.length - 1 ? { breakLine: true } : {}) } })),
    { x: MX, y: 4.75, w: 11, h: 1.8, fontSize: 16, color: C.background1, paraSpaceAfter: 8 });
  s.addNotes(notas);
}

// ================================================================== INICIO
// 1. Portada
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
  s.addNotes("Buenos días. Presentamos nuestro proyecto final: un sistema web que usa inteligencia artificial para ayudar a decidir dónde y en qué turno reforzar el patrullaje preventivo en San Juan de Miraflores. Trabajamos con los datos abiertos del Centro de Control de Operaciones de la municipalidad, el CCO.");
}

// 2. Contenido
{
  const s = nuevo("Inicio", "Estructura de la exposición", "Cuatro ejes: propuesta, aporte, modelo y prototipo");
  const items = [
    ["01", "Propuesta", "Qué problema resolvemos y qué solución proponemos"],
    ["02", "Aporte", "Qué agrega el proyecto y qué demuestra con los datos"],
    ["03", "Modelo y algoritmo", "Arquitectura, datos, algoritmos de aprendizaje y priorización"],
    ["04", "Prototipo", "La aplicación web funcionando y cómo se implementó"],
  ];
  const cw = (CW - 0.9) / 4, ch = 4.4;
  items.forEach(([n, t, d], i) => {
    const x = MX + i * (cw + 0.3), y = 1.8;
    tarjeta(s, x, y, cw, ch, C.text2);
    texto(s, n, { x: x + 0.35, y: y + 0.4, w: 1.5, h: 0.9, fontSize: 48, bold: true, fontFace: THEME.headFontFace, color: C.accent4 });
    texto(s, t, { x: x + 0.35, y: y + 1.6, w: cw - 0.7, h: 0.9, fontSize: 22, bold: true, color: C.background1, fontFace: THEME.headFontFace });
    texto(s, d, { x: x + 0.35, y: y + 2.6, w: cw - 0.7, h: 1.4, fontSize: 15, color: C.accent4 });
  });
  s.addNotes("La exposición se organiza en cuatro ejes. Primero, la propuesta: qué problema resolvemos y cómo. Segundo, el aporte: qué agrega nuestro trabajo. Tercero, el modelo y los algoritmos que usamos. Y cuarto, el prototipo, la aplicación web funcionando.");
}

// ================================================================== PROPUESTA
portadilla("Propuesta", "01", "Propuesta", "Convertir los registros del CCO en un orden de prioridad por zona y turno",
  ["El problema: los datos existen, pero no orientan el patrullaje", "La solución en cinco pasos", "Qué hace y qué no hace"],
  "Empezamos con la propuesta: cuál es el problema y qué solución planteamos.");
// 3. Problema
{
  const s = nuevo("Propuesta", "Propuesta · El problema que resuelve", "Los datos del CCO existen, pero hoy no orientan el patrullaje", "Propuesta");
  texto(s, [
    { text: "El CCO de la Municipalidad de San Juan de Miraflores registra las incidencias que atiende y las publica como dato abierto, con fecha, hora, turno, tipo y coordenadas.", options: { breakLine: true } },
    { text: "Se publican como eventos aislados: no hay un instrumento que las convierta en niveles estimados por zona y turno ni en un orden de prioridad explícito y revisable.", options: { breakLine: true } },
    { text: "El operador decide con recursos limitados en qué zonas y turnos reforzar la presencia preventiva." },
  ], { x: MX, y: 1.75, w: 6.9, h: 3.2, fontSize: 16, paraSpaceAfter: 12 });
  const xs = 8.1;
  cifra(s, xs, 1.7, 4.6, "2 592", "incidencias registradas por el CCO (16 may – 10 jun 2026)");
  cifra(s, xs, 3.0, 4.6, "100 %", "de los registros con coordenadas geográficas");
  cifra(s, xs, 4.3, 4.6, "74,5 %", "de los registros proviene de las cámaras del CECOP");
  tarjeta(s, MX, 5.75, CW, 1.0);
  texto(s, [
    { text: "Problema general: ", options: { bold: true, color: C.accent1 } },
    { text: "¿En qué medida un sistema web con aprendizaje automático, entrenado con incidencias georreferenciadas del CCO, puede estimar el nivel de incidencias por microzona y turno y ordenar puntos críticos para apoyar la priorización del patrullaje?", options: { italic: true } },
  ], { x: MX + 0.3, y: 5.9, w: CW - 0.6, h: 0.75, fontSize: 14, valign: "middle" });
  s.addNotes("El problema no es que falten datos. El CCO ya registra cada incidencia con su ubicación exacta y la publica. Lo que falta es una herramienta que convierta esos registros en una respuesta concreta: en qué zonas y en qué turno conviene reforzar el patrullaje. Un dato importante: tres de cada cuatro registros vienen de las cámaras, por eso hablamos de incidencias registradas y no de delitos.");
}

// ================================================================== PROPUESTA
// 6. Propuesta
{
  const s = nuevo("Propuesta", "Propuesta · La solución", "De registros aislados a una prioridad por zona y turno", "Propuesta");
  const pasos = [
    ["Datos abiertos del CCO", "Incidencias con fecha, turno, tipo y coordenadas"],
    ["Microzonas por turno", "Grilla de 500 m; cada zona en mañana, tarde y noche"],
    ["Modelo de aprendizaje", "Estima el nivel: Bajo, Medio o Alto"],
    ["Prioridad explicable", "Combina nivel, gravedad y frecuencia recientes"],
    ["Aplicación web", "Mapa, ranking y detalle para el operador"],
  ];
  const pw = (CW - 4 * 0.25) / 5;
  pasos.forEach(([t, d], i) => {
    const x = MX + i * (pw + 0.25);
    tarjeta(s, x, 1.75, pw, 2.35);
    circulo(s, x + 0.25, 1.95, 0.55, i + 1);
    texto(s, t, { x: x + 0.25, y: 2.65, w: pw - 0.5, h: 0.6, fontSize: 15, bold: true, color: C.text2 });
    texto(s, d, { x: x + 0.25, y: 3.25, w: pw - 0.5, h: 0.8, fontSize: 12, color: C.accent5 });
    if (i < 4) texto(s, "›", { x: x + pw - 0.02, y: 2.65, w: 0.29, h: 0.5, fontSize: 24, color: C.accent3, align: "center" });
  });
  const cw = (CW - 0.4) / 2;
  tarjeta(s, MX, 4.4, cw, 2.3);
  texto(s, "Qué hace", { x: MX + 0.3, y: 4.55, w: cw - 0.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
  texto(s, [
    { text: "Estima, para cada microzona y turno, el nivel de incidencias registradas.", options: { bullet: true, breakLine: true } },
    { text: "Ordena las 86 microzonas por una prioridad que se puede explicar y ajustar.", options: { bullet: true, breakLine: true } },
    { text: "Lo muestra en una aplicación local, sin servidor ni tarjeta gráfica.", options: { bullet: true } },
  ], { x: MX + 0.3, y: 5.05, w: cw - 0.6, h: 1.55, fontSize: 14, paraSpaceAfter: 6 });
  const x2 = MX + cw + 0.4;
  tarjeta(s, x2, 4.4, cw, 2.3);
  texto(s, "Qué no hace", { x: x2 + 0.3, y: 4.55, w: cw - 0.6, h: 0.4, fontSize: 16, bold: true, color: C.accent1 });
  texto(s, [
    { text: "No predice delitos concretos ni identifica personas.", options: { bullet: true, breakLine: true } },
    { text: "No calcula rutas ni reemplaza la decisión del operador.", options: { bullet: true, breakLine: true } },
    { text: "No usa recursos reales de la municipalidad: el módulo es ilustrativo.", options: { bullet: true } },
  ], { x: x2 + 0.3, y: 5.05, w: cw - 0.6, h: 1.55, fontSize: 14, paraSpaceAfter: 6 });
  s.addNotes("Nuestra propuesta tiene cinco pasos. Uno: tomamos los datos abiertos del CCO. Dos: dividimos el distrito en cuadrados de 500 metros, que llamamos microzonas, y los analizamos por turno. Tres: un modelo de aprendizaje automático estima si en cada microzona y turno habrá un nivel bajo, medio o alto de incidencias. Cuatro: calculamos una prioridad que combina ese nivel con la gravedad y la frecuencia recientes. Y cinco: todo se muestra en una aplicación web para el operador. Es importante aclarar lo que no hace: no predice delitos ni reemplaza la decisión humana.");
}

// ================================================================== APORTE
portadilla("Aporte", "02", "Aporte", "Qué agrega el proyecto frente a lo que ya existía",
  ["Cuatro aportes concretos", "Qué agrega frente a los antecedentes", "Qué demuestra con los datos"],
  "El segundo eje es el aporte: qué agrega nuestro trabajo a lo que ya existía.");

// 7. Aporte
{
  const s = nuevo("Aporte", "Aporte del proyecto", "Cuatro aportes concretos", "Aporte");
  const as = [
    ["Un uso nuevo de un dato público", "Es el primer prototipo que usa el registro georreferenciado del CCO de San Juan de Miraflores para priorizar el patrullaje. No encontramos otro conjunto municipal abierto de Lima con incidencias a nivel de punto."],
    ["Una prioridad que se explica", "No es una caja negra: cada posición del ranking se descompone en nivel estimado, gravedad y frecuencia, y el operador puede cambiar cuánto pesa cada criterio."],
    ["Una evaluación honesta", "Validación temporal sin fuga de información, comparación con una regla simple, calibración y contraste estadístico. Reportamos también lo que no se cumple (H1)."],
    ["Un sistema reproducible y reutilizable", "Un solo comando reconstruye todo, con 74 pruebas automáticas. Acepta nuevos extractos del CCO sin cambiar el código, y el código es abierto."],
  ];
  const cw = (CW - 0.3) / 2, ch = 2.4;
  as.forEach(([t, d], i) => {
    const x = MX + (i % 2) * (cw + 0.3), y = 1.7 + Math.floor(i / 2) * (ch + 0.25);
    tarjeta(s, x, y, cw, ch);
    circulo(s, x + 0.3, y + 0.3, 0.55, i + 1);
    texto(s, t, { x: x + 1.05, y: y + 0.35, w: cw - 1.35, h: 0.45, fontSize: 17, bold: true, color: C.text2 });
    texto(s, d, { x: x + 1.05, y: y + 0.95, w: cw - 1.35, h: ch - 1.1, fontSize: 14 });
  });
  s.addNotes("¿Qué aporta el proyecto? Primero, usa por primera vez un dato público que ya existía, el registro del CCO, para planificar el patrullaje. Segundo, la prioridad es explicable: el operador puede ver por qué una zona está primera y ajustar los criterios. Tercero, la evaluación es honesta: no mezclamos datos del futuro, comparamos con una regla simple y aplicamos pruebas estadísticas, aunque eso signifique reportar que una hipótesis no se cumple. Y cuarto, cualquiera puede reproducir los resultados con un solo comando y actualizar el sistema con datos nuevos.");
}

// 8. Aporte frente a los antecedentes
{
  const s = nuevo("Aporte", "Sección 15 · Discusión frente a los antecedentes", "Qué agrega frente a los trabajos previos", "Aporte");
  tabla(s, ["Antecedente", "Qué hicieron", "Qué agrega este proyecto"], [
    ["Chainey et al. (2008)", "Mapas de puntos calientes: el historial anticipa la concentración", "Lo aplica a un CCO municipal por microzona y turno; el orden de zonas es estable (Spearman 0,82)"],
    ["Mohler et al. (2015)", "Ensayos de campo con patrullaje guiado por pronósticos", "No hace ensayo de campo; agrega una prioridad explicable y ajustable"],
    ["Perry et al. (2013)", "La predicción apoya la decisión policial, no la reemplaza", "Lleva esa recomendación a la interfaz: pesos ajustables y decisión del operador"],
    ["Wheeler y Steenbeek (2021)", "Random Forest supera solo ligeramente al conteo previo", "Reproduce el hallazgo con datos peruanos y lo contrasta estadísticamente"],
    ["Escobedo y Tapia (2024)", "Regresión sobre zonas de alto riesgo de Lima (R² = 0,79)", "Clasificación por microzona y turno, priorización y aplicación web"],
    ["Zevallos Trigoso et al.", "El registro policial limita los mapas del delito", "Cuantifica el sesgo del registro: el 74,5 % proviene de cámaras"],
  ], { x: MX, y: 1.7, w: CW, colW: [2.6, 4.4, 5.13], rowH: [0.45, 0.78, 0.78, 0.78, 0.78, 0.78, 0.78], fontSize: 13 });
  s.addNotes("Esta tabla compara nuestro trabajo con los antecedentes de la sección 4. Coincidimos con ellos: el historial predice, y los modelos complejos aportan poco frente a una regla simple, igual que encontraron Wheeler y Steenbeek. Lo que agregamos es aplicarlo a un CCO municipal peruano, con priorización explicable y una aplicación que el operador puede usar.");
}

// Aporte en evidencia
{
  const s = nuevo("Aporte", "Aporte · Lo que demuestra con los datos (sección 14.8)", "Tres hallazgos que respaldan el diseño", "Aporte");
  const hs = [
    ["Las incidencias se concentran", "El 14 % de las microzonas acumula la mitad de los registros (Gini 0,63; χ² = 2 929,7; p < 0,001).", "Se acepta HE2", "Por eso tiene sentido priorizar zonas."],
    ["Lo reciente predice mejor", "Al desordenar el historial, el Macro F1 cae 0,142; al desordenar el calendario, solo 0,044 (t = 22,1; p < 0,001).", "Se acepta HE1", "Por eso las variables se centran en el historial."],
    ["Una regla simple es competitiva", "Random Forest supera a la persistencia por 0,016, pero sin significancia (p = 0,21) con 4 días de prueba.", "No se acepta H1", "Por eso se recomienda reunir más datos."],
  ];
  const cw = (CW - 0.6) / 3, y = 1.7, h = 5.0;
  hs.forEach(([t, d, dec, imp], i) => {
    const x = MX + i * (cw + 0.3), ok = i < 2;
    tarjeta(s, x, y, cw, h);
    texto(s, t, { x: x + 0.3, y: y + 0.3, w: cw - 0.6, h: 0.8, fontSize: 19, bold: true, color: C.text2, fontFace: THEME.headFontFace });
    texto(s, d, { x: x + 0.3, y: y + 1.2, w: cw - 0.6, h: 1.7, fontSize: 14 });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.3, y: y + 3.05, w: 2.2, h: 0.42, rectRadius: 0.21,
      fill: { color: ok ? C.text2 : C.accent1 }, line: { type: "none" } });
    texto(s, dec, { x: x + 0.3, y: y + 3.05, w: 2.2, h: 0.42, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
    texto(s, imp, { x: x + 0.3, y: y + 3.75, w: cw - 0.6, h: 0.9, fontSize: 14, italic: true, color: C.accent5 });
  });
  s.addNotes("El proyecto también aporta evidencia. Primero, las incidencias se concentran en pocas zonas: el 14 % de las microzonas acumula la mitad de los registros, y eso justifica priorizar. Segundo, lo que pasó recientemente en la zona predice mucho mejor que el día de la semana. Y tercero, un hallazgo honesto: el modelo más complejo, Random Forest, no supera de forma significativa a una regla simple con solo cuatro días de prueba. Por eso recomendamos reunir más datos antes de usarlo en la realidad.");
}


// ================================================================== MODELO Y ALGORITMO
portadilla("Modelo y algoritmo", "03", "Modelo y algoritmo", "Cómo funciona por dentro",
  ["Arquitectura del sistema", "Datos y variables", "Algoritmos de aprendizaje y sus resultados", "Algoritmo de priorización"],
  "El tercer eje es el modelo y los algoritmos: cómo funciona el sistema por dentro.");

// 9. Arquitectura
{
  const s = nuevo("Modelo y algoritmo", "Sección 12 · Diseño del modelo y arquitectura", "Arquitectura: un pipeline por lotes y una aplicación de consulta", "Modelo y algoritmo");
  imagen(s, path.join(FIG, "fig_arquitectura.png"), MX, 1.6, 8.3, 5.2, "Arquitectura del prototipo", "left");
  const ps = [
    ["1. Pipeline por lotes", "Ingesta, microzonas, variables, entrenamiento, calibración, predicción y priorización, con un solo comando."],
    ["2. Base de datos SQLite", "12 tablas guardan datos, modelos, predicciones, prioridades y recursos."],
    ["3. Aplicación web", "Solo consulta: nunca entrena ni modifica el modelo."],
  ];
  ps.forEach(([t, d], i) => {
    const y = 1.75 + i * 1.6;
    texto(s, t, { x: 9.3, y, w: 3.45, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
    texto(s, d, { x: 9.3, y: y + 0.4, w: 3.45, h: 1.1, fontSize: 13 });
  });
  s.addNotes("El sistema tiene tres partes. A la izquierda, las fuentes de datos. En el centro, el pipeline: una secuencia de siete pasos que se ejecuta con un solo comando, desde leer los datos hasta calcular la prioridad. Todo se guarda en una base de datos SQLite. A la derecha está la aplicación web, que solo lee esos resultados; nunca entrena el modelo. Así, lo que ve el operador siempre corresponde a un modelo registrado y verificable.");
}

// 10. Datos del modelo
{
  const s = nuevo("Modelo y algoritmo", "Secciones 9–10 y 12 · Datos, variables y variable objetivo", "De 2 592 registros a 4 644 observaciones para el modelo", "Modelo y algoritmo");
  const flujo = [["2 592", "registros publicados"], ["2 580", "incidencias depuradas"], ["86", "microzonas activas de 500 m"], ["4 644", "observaciones: 86 × 18 días × 3 turnos"]];
  const fw = 2.75;
  flujo.forEach(([v, e], i) => {
    const x = MX + i * (fw + 0.4), oscuro = i === 3;
    tarjeta(s, x, 1.7, fw, 1.3, oscuro ? C.text2 : C.background2);
    texto(s, v, { x: x + 0.25, y: 1.8, w: fw - 0.5, h: 0.55, fontSize: 28, bold: true, fontFace: THEME.headFontFace, color: oscuro ? C.background1 : C.accent1 });
    texto(s, e, { x: x + 0.25, y: 2.4, w: fw - 0.5, h: 0.5, fontSize: 12, color: oscuro ? C.accent4 : C.accent5 });
    if (i < 3) texto(s, "›", { x: x + fw + 0.08, y: 2.0, w: 0.25, h: 0.5, fontSize: 24, color: C.accent3, align: "center" });
  });
  texto(s, "17 variables, todas calculadas solo con fechas anteriores", { x: MX, y: 3.3, w: 6.5, h: 0.35, fontSize: 15, bold: true, color: C.accent1 });
  const vs = [["9", "Historial de la microzona", "conteos previos, promedios de 3 y 7 días, gravedad"], ["2", "Vecindad", "incidencias de las 8 celdas vecinas"], ["3", "Calendario", "día de la semana, fin de semana, turno"], ["3", "Contexto del distrito", "nivel reciente de todo el distrito"]];
  vs.forEach(([n, t, d], i) => {
    const y = 3.8 + i * 0.75;
    texto(s, n, { x: MX, y, w: 0.6, h: 0.6, fontSize: 24, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: MX + 0.7, y, w: 5.8, h: 0.3, fontSize: 14, bold: true, color: C.text2 });
    texto(s, d, { x: MX + 0.7, y: y + 0.32, w: 5.8, h: 0.3, fontSize: 12, color: C.accent5 });
  });
  tarjeta(s, 7.4, 3.3, 5.33, 3.4);
  texto(s, "Variable objetivo: nivel del turno", { x: 7.7, y: 3.45, w: 4.8, h: 0.35, fontSize: 15, bold: true, color: C.accent1 });
  const niv = [["Bajo", "0 incidencias", "72,0 %"], ["Medio", "1 incidencia", "18,6 %"], ["Alto", "2 o más incidencias", "9,4 %"]];
  niv.forEach(([n, d, p], i) => {
    const y = 4.0 + i * 0.68;
    texto(s, n, { x: 7.7, y, w: 1.2, h: 0.4, fontSize: 18, bold: true, color: C.text2, fontFace: THEME.headFontFace });
    texto(s, d, { x: 8.95, y: y + 0.05, w: 2.3, h: 0.4, fontSize: 14 });
    texto(s, p, { x: 11.3, y: y + 0.05, w: 1.15, h: 0.4, fontSize: 14, bold: true, color: C.accent1, align: "right" });
  });
  texto(s, "Porcentajes en el periodo de entrenamiento. Investigación aplicada, cuantitativa, no experimental y longitudinal retrospectiva.", { x: 7.7, y: 6.05, w: 4.8, h: 0.6, fontSize: 11, italic: true, color: C.accent5 });
  s.addNotes("Así preparamos los datos. De 2 592 registros quedaron 2 580 al eliminar los que caían fuera del distrito. Los asignamos a 86 microzonas y armamos una tabla con una fila por microzona, día y turno: 4 644 filas. Para cada fila calculamos 17 variables, por ejemplo cuántas incidencias hubo en los días anteriores, o qué pasó en las zonas vecinas. Todas usan solo información del pasado, para no hacer trampa con el futuro. Lo que el modelo debe predecir es el nivel del turno: bajo si no hay incidencias, medio si hay una y alto si hay dos o más. El nivel alto es poco frecuente, un 9 %, y eso lo hace difícil de predecir.");
}

// 11. Algoritmos de clasificación
{
  const s = nuevo("Modelo y algoritmo", "Secciones 11.4 y 13.3 · Algoritmos y protocolo de evaluación", "Tres algoritmos frente a una regla simple, con validación temporal", "Modelo y algoritmo");
  const part = [["Entrenamiento", "22–31 may · 10 días", "el modelo aprende"], ["Validación", "1–4 jun · 4 días", "se elige el modelo y se calibra"], ["Prueba", "5–8 jun · 4 días", "solo se evalúa, al final"]];
  const pw = (CW - 0.6) / 3;
  part.forEach(([t, f, d], i) => {
    const x = MX + i * (pw + 0.3);
    tarjeta(s, x, 1.65, pw, 0.95, i === 2 ? C.text2 : C.background2);
    texto(s, [{ text: t + "  ", options: { bold: true } }, { text: f }], { x: x + 0.25, y: 1.75, w: pw - 0.5, h: 0.35, fontSize: 15,
      color: i === 2 ? C.background1 : C.text2 });
    texto(s, d, { x: x + 0.25, y: 2.15, w: pw - 0.5, h: 0.35, fontSize: 12, color: i === 2 ? C.accent4 : C.accent5 });
  });
  const algs = [
    ["Línea base: persistencia", "Repite el nivel del día anterior en esa zona y turno. Es la regla que los modelos deben superar.", "Sin entrenamiento"],
    ["Regresión logística", "Combina las variables con pesos y da la probabilidad de cada nivel. Simple e interpretable.", "Elegido: C = 10"],
    ["Random Forest", "Muchos árboles de decisión que votan; cada árbol ve una parte de los datos.", "300 árboles, profundidad 8"],
    ["Gradient Boosting", "Árboles en secuencia: cada uno corrige los errores del anterior.", "100 árboles, tasa 0,05"],
  ];
  const aw = (CW - 0.9) / 4;
  algs.forEach(([t, d, h], i) => {
    const x = MX + i * (aw + 0.3), y = 2.85;
    tarjeta(s, x, y, aw, 2.55);
    texto(s, t, { x: x + 0.25, y: y + 0.2, w: aw - 0.5, h: 0.6, fontSize: 15, bold: true, color: C.accent1 });
    texto(s, d, { x: x + 0.25, y: y + 0.85, w: aw - 0.5, h: 1.2, fontSize: 13 });
    texto(s, h, { x: x + 0.25, y: y + 2.1, w: aw - 0.5, h: 0.3, fontSize: 11, italic: true, color: C.accent5 });
  });
  texto(s, [
    { text: "Entrenamiento: ", options: { bold: true, color: C.accent1 } },
    { text: "búsqueda de hiperparámetros en validación → pesos de clase para el nivel Alto, que es poco frecuente → calibración posterior → se elige el modelo con mayor " },
    { text: "Macro F1", options: { bold: true } },
    { text: " en validación (la regresión logística, 0,480)." },
  ], { x: MX, y: 5.65, w: CW, h: 0.6, fontSize: 14 });
  leyenda(s, "Macro F1: promedio del acierto en los tres niveles, de modo que el nivel Alto cuenta igual que el Bajo aunque sea menos frecuente.", MX, 6.35, CW);
  s.addNotes("Comparamos tres algoritmos de aprendizaje automático con una regla simple, la persistencia, que solo repite lo del día anterior. La regresión logística es el modelo más simple e interpretable. Random Forest combina el voto de 300 árboles de decisión. Gradient Boosting construye árboles uno tras otro, corrigiendo errores. Separamos los datos en el tiempo: los modelos aprenden con los diez primeros días, elegimos el mejor con los cuatro siguientes y lo evaluamos con los últimos cuatro, que no se tocaron antes. La métrica es el Macro F1, que da el mismo peso a los tres niveles. El elegido fue la regresión logística.");
}

// 17. Desempeño de los modelos
{
  const s = nuevo("Modelo y algoritmo", "Sección 14.3 · Resultados de los algoritmos", "Random Forest lidera en prueba, pero por márgenes pequeños", "Modelo y algoritmo");
  const r = imagen(s, path.join(FIG, "fig_comparacion_modelos.png"), MX, 1.7, 6.6, 3.0, "Macro F1 en validación y prueba con IC 95 %", "left");
  leyenda(s, "Puntos: prueba (5–8 jun) con IC 95 % bootstrap. Rombos: validación (1–4 jun).", MX, 1.7 + r.h + 0.1, 6.6);
  const neg = (t) => ({ text: t, options: { bold: true, fill: { color: HEX.accent6 } } });
  tabla(s, ["Modelo", "Macro F1 valid.", "Macro F1 prueba", "IC 95 % prueba"], [
    ["Línea base (persistencia)", "0,439", "0,432", "[0,416; 0,452]"],
    ["Regresión logística (vigente)", "0,480", "0,435", "[0,406; 0,456]"],
    [neg("Random Forest"), neg("0,477"), neg("0,448"), neg("[0,422; 0,466]")],
    ["Gradient Boosting", "0,474", "0,441", "[0,416; 0,465]"],
  ], { x: 7.55, y: 1.75, w: 5.18, colW: [2.0, 0.95, 0.95, 1.28], rowH: 0.5 });
  const ps = [
    ["Calibración", "La regresión logística marcaba como Alto el 34,3 % de las observaciones; calibrada, el 22,5 % (el real fue 13,8 %)."],
    ["Por nivel", "El nivel Bajo se reconoce bien; el Alto se detecta en el 47 % de los casos; el Medio es el más difícil."],
  ];
  ps.forEach(([t, d], i) => {
    const x = i === 0 ? MX : 7.55, w = i === 0 ? 6.65 : 5.18;
    tarjeta(s, x, 5.3, w, 1.15);
    texto(s, [{ text: t + ": ", options: { bold: true, color: C.accent1 } }, { text: d }], { x: x + 0.25, y: 5.42, w: w - 0.5, h: 0.95, fontSize: 14 });
  });
  s.addNotes("Estos son los resultados de los modelos. En validación, la regresión logística fue la mejor y por eso es el modelo que usa la aplicación. En la prueba final ganó Random Forest con 0,448, frente a 0,432 de la regla simple. La diferencia es pequeña, y las líneas de los intervalos de confianza se cruzan. Además, la calibración corrigió que los modelos exageraban el nivel alto.");
}

// 12. Algoritmo de priorización
{
  const s = nuevo("Modelo y algoritmo", "Sección 12.5 · Algoritmo de priorización", "Del nivel estimado a una prioridad explicable", "Modelo y algoritmo");
  tarjeta(s, MX, 1.7, 6.6, 5.0);
  texto(s, "Prioridad de cada microzona (de 0 a 1)", { x: MX + 0.3, y: 1.9, w: 6.0, h: 0.3, fontSize: 13, bold: true, color: C.accent1 });
  texto(s, "P = 0,5·R + 0,3·G + 0,2·F", { x: MX + 0.3, y: 2.3, w: 6.0, h: 0.7, fontSize: 30, bold: true, color: C.text2, fontFace: THEME.headFontFace });
  const comp = [["R", "Nivel estimado", "lo que predice el modelo, según la probabilidad de cada nivel"], ["G", "Gravedad reciente", "escala de 1 a 5 por tipo de incidencia, últimos 7 días"], ["F", "Frecuencia reciente", "incidencias de la microzona en los últimos 7 días"]];
  comp.forEach(([l, t, d], i) => {
    const y = 3.3 + i * 0.95;
    texto(s, l, { x: MX + 0.3, y, w: 0.5, h: 0.5, fontSize: 24, bold: true, color: C.accent1, fontFace: THEME.headFontFace });
    texto(s, t, { x: MX + 0.95, y, w: 5.3, h: 0.3, fontSize: 15, bold: true, color: C.text2 });
    texto(s, d, { x: MX + 0.95, y: y + 0.34, w: 5.3, h: 0.5, fontSize: 13, color: C.accent5 });
  });
  texto(s, "Los tres componentes se llevan a la escala de 0 a 1 y los pesos son ajustables en la aplicación.", { x: MX + 0.3, y: 6.1, w: 6.0, h: 0.5, fontSize: 12, italic: true, color: C.accent5 });
  const x2 = 7.55, w2 = W - MX - x2;
  texto(s, "Ejemplo: MZ-0036, primera del ranking (9 jun, mañana)", { x: x2, y: 1.75, w: w2, h: 0.35, fontSize: 15, bold: true, color: C.text2 });
  tabla(s, ["Componente", "Valor", "Peso", "Aporte"], [
    ["R · Nivel estimado", "0,85", "0,5", "0,425"],
    ["G · Gravedad reciente", "0,45", "0,3", "0,135"],
    ["F · Frecuencia reciente", "0,72", "0,2", "0,144"],
    [{ text: "Prioridad P", options: { bold: true, fill: { color: HEX.accent6 } } }, { text: "", options: { fill: { color: HEX.accent6 } } },
      { text: "", options: { fill: { color: HEX.accent6 } } }, { text: "≈ 0,70", options: { bold: true, fill: { color: HEX.accent6 } } }],
  ], { x: x2, y: 2.25, w: w2, colW: [2.38, 0.85, 0.85, 1.1], rowH: 0.48, fontSize: 13 });
  tarjeta(s, x2, 4.85, w2, 1.85);
  texto(s, [
    { text: "Por qué es explicable: ", options: { bold: true, color: C.accent1 } },
    { text: "MZ-0051 queda tercera con nivel Medio, porque su frecuencia reciente es la segunda más alta y su gravedad (0,61) supera a la de las dos primeras. Cada posición se puede justificar." },
  ], { x: x2 + 0.25, y: 5.0, w: w2 - 0.5, h: 1.6, fontSize: 13 });
  s.addNotes("El modelo da el nivel estimado, pero para ordenar las zonas usamos una fórmula sencilla. La prioridad combina tres cosas: el nivel que estima el modelo, con un peso de 0,5; la gravedad de las incidencias recientes, con 0,3; y cuántas incidencias hubo en la última semana, con 0,2. Por ejemplo, la microzona 0036 tiene un nivel estimado de 0,85, gravedad de 0,45 y frecuencia de 0,72. Al aplicar la fórmula da 0,70 y queda primera. La ventaja es que cada posición se puede explicar, y el operador puede cambiar los pesos.");
}

// ================================================================== PROTOTIPO
portadilla("Prototipo", "04", "Prototipo", "La aplicación web funcionando",
  ["Inicio y mapa", "Ranking y detalle de microzona", "Tablero y recursos", "Implementación y pruebas"],
  "El cuarto eje es el prototipo: la aplicación web que usa el operador.");
function dosCapturas(kicker, titulo, a, b, notas) {
  const s = nuevo("Prototipo", kicker, titulo, "Prototipo");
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
// 13–15. Capturas
dosCapturas("Sección 13.4 · Pantallas principales", "Inicio y mapa: el turno de un vistazo",
  ["ppt_01_Inicio.png", "Inicio: microzona sugerida, zonas prioritarias y reparto por nivel (9 jun, mañana)"],
  ["ppt_03_Mapa.png", "Mapa: nivel estimado por microzona sobre OpenStreetMap, con las diez primeras numeradas"],
  "Este es el prototipo. En la barra lateral el operador elige la fecha, el turno y los pesos. La página de inicio resume el turno: la microzona con mayor prioridad es la 0036 del Sector I, y hay 26 de 86 microzonas en nivel alto. En el mapa, cada cuadrado es una microzona coloreada según su nivel, y los números marcan las diez primeras del ranking.");
dosCapturas("Sección 13.4 · Pantallas principales", "Ranking y detalle: cada posición se explica",
  ["ppt_02_Ranking.png", "Ranking: orden por prioridad P con sus componentes"],
  ["ppt_04_Detalle_de_microzona.png", "Detalle: aporte de cada componente, probabilidad de cada nivel e historial"],
  "El ranking ordena las 86 microzonas por prioridad, y el gráfico muestra cuánto aporta cada criterio a cada una. Se puede filtrar por sector y descargar en Excel. Al elegir una zona se abre su detalle: el aporte de cada componente, la probabilidad de cada nivel y su historial de las últimas tres semanas.");
dosCapturas("Sección 13.4 · Pantallas principales", "Tablero analítico y recursos de patrullaje",
  ["ppt_05_Tablero.png", "Tablero: incidencias por día, por día de la semana y turno, y por tipo"],
  ["ppt_06_Recursos.png", "Recursos (segundo nivel): disponibilidad y asignación manual, datos ilustrativos"],
  "El tablero describe todos los datos: incidencias por día, por día de la semana y turno, y por tipo. La página de recursos permite registrar cuántas camionetas o motos hay en el turno y asignarlas a las zonas prioritarias. Los datos son de ejemplo, y el sistema no permite asignar más de lo disponible.");

// 16. Implementación
{
  const s = nuevo("Prototipo", "Secciones 11 y 13 · Instrumentos e implementación", "Implementación reproducible y probada", "Prototipo");
  cifra(s, MX, 1.75, 3.6, "74 / 74", "pruebas automáticas aprobadas (pytest)");
  cifra(s, MX, 3.05, 3.6, "≈ 40 s", "entrenamiento, búsqueda de hiperparámetros y calibración");
  cifra(s, MX, 4.35, 3.6, "6 páginas", "Inicio, Ranking, Mapa, Detalle, Tablero y Recursos");
  texto(s, "Python 3.10 · pandas · scikit-learn · SciPy · Streamlit · Folium · Plotly · SQLite · Ruff · Git", { x: MX, y: 5.75, w: 3.7, h: 0.9, fontSize: 12, color: C.accent5 });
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
  s.addNotes("El sistema está hecho en Python, con Streamlit para la web y SQLite como base de datos. Todo corre en una computadora personal: entrenar los tres modelos toma unos 40 segundos. Tiene 74 pruebas automáticas, y todas pasan. Las más importantes verifican que no se use información del futuro y que, con los mismos datos, siempre se obtengan los mismos resultados.");
}

// ================================================================== CIERRE
// 20. Cierre
{
  const s = pres.addSlide({ masterName: "OSCURO", sectionTitle: "Cierre" });
  s.addText("SÍNTESIS", { placeholder: "kicker" });
  s.addText("Un prototipo completo, explicable y honesto con sus datos", { placeholder: "title" });
  const cs = [["Propuesta", "Registros del CCO convertidos en un orden de prioridad por zona y turno."], ["Aporte", "Un dato público nuevo, una prioridad explicable y una evaluación honesta."], ["Modelo y algoritmo", "Arquitectura por lotes, tres algoritmos frente a una regla simple y una fórmula de prioridad."], ["Prototipo", "Aplicación de seis páginas con 74 pruebas automáticas."]];
  const cw = (CW - 0.9) / 4;
  cs.forEach(([t, d], i) => {
    const x = MX + i * (cw + 0.3), y = 3.3;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: cw, h: 2.2, fill: { color: C.text1 }, line: { type: "none" } });
    texto(s, t, { x: x + 0.3, y: y + 0.3, w: cw - 0.6, h: 0.4, fontSize: 17, bold: true, color: C.background1 });
    texto(s, d, { x: x + 0.3, y: y + 0.85, w: cw - 0.6, h: 1.2, fontSize: 13, color: C.accent4 });
  });
  texto(s, "Gracias · ¿Preguntas?", { x: MX, y: 6.1, w: 6, h: 0.5, fontSize: 20, color: C.background1, fontFace: THEME.headFontFace });
  texto(s, "github.com/IvanPV23/prototipo-practicaspre", { x: 6.7, y: 6.2, w: 6.03, h: 0.4, fontSize: 12, color: C.accent4, align: "right" });
  s.addNotes("Para cerrar, resumimos los cuatro ejes: proponemos convertir los registros del CCO en un orden de prioridad; aportamos una prioridad explicable y una evaluación honesta; usamos tres algoritmos y una fórmula de priorización; y entregamos un prototipo funcional y probado. Muchas gracias. Quedamos atentos a sus preguntas.");
}

(async () => {
  await pres.writeFile({ fileName: SALIDA });
  if (APPLY) await require(APPLY).applyTheme(SALIDA, THEME);
  console.log("OK", SALIDA);
})();
