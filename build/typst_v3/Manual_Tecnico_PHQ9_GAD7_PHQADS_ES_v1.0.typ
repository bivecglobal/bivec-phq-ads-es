// ==============================================================================
// MONOGRAFÍA TÉCNICA MAESTRA — BIVEC OPEN LAB (BIVEC-MT-02 · PHQ-GAD-ES · v1.0)
// Estándar Editorial BIVEC-STD-01 · Monocromático Atemporal · Typst
// ==============================================================================
#import "../../templates/bivec_monograph.typ": *

#set document(
  title: "Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español (incluye PHQ-8 y PHQ-ADS)",
  author: "Jaime Alexander Imbaquingo Castro",
  keywords: ("PHQ-9", "GAD-7", "PHQ-8", "PHQ-ADS", "Manual Técnico", "Psicometría Abierta", "Baremos Hispanos", "WHO-5", "TRI-MRG", "LOINC", "FHIR"),
)

#show: bivec-manual.with(
  code: "BIVEC-MT-02 · PHQ-GAD-ES",
  short-title: "MANUAL TÉCNICO · PHQ-9, GAD-7, PHQ-8 Y PHQ-ADS EN ESPAÑOL",
  version: "1.0",
  year: "2026",
  doi-footer: "BIVEC Open Lab · Manual Técnico N.° 02 · Versión 1.0 (2026) · CC BY 4.0 Internacional",
  lang: "es",
)

// ==============================================================================
// PORTADA EDITORIAL FIJA DE COLECCIÓN (PÁGINA 1 · RETÍCULA SUIZA B/N)
// ==============================================================================
#v(12mm)
#set par(justify: false)
#text(font: font-sans, size: 7.9pt, weight: "semibold", fill: ink-muted, tracking: 1.2pt)[
  BIVEC OPEN LAB · SERIE DE PSICOMETRÍA ABIERTA · MANUAL TÉCNICO N.° 02
]
#v(9mm)
#text(font: font-serif, size: 21.5pt, weight: "bold", fill: ink, tracking: -0.2pt)[
  #set par(leading: 0.56em)
  Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español
]
#v(4mm)
#text(font: font-serif, size: 12.0pt, fill: ink-sec)[
  #set par(leading: 0.68em)
  Baremos Estratificados, Equivalencia Internacional y Seguimiento Clínico (incluye PHQ-8 y Escala Combinada PHQ-ADS)
]
#v(12mm)

#table(
  columns: (38mm, 1fr),
  inset: (x: 4pt, y: 5.5pt),
  stroke: (x, y) => (
    top: if y == 0 { 0.9pt + ink } else { 0.35pt + rule-light },
    bottom: 0.35pt + rule-light,
    left: none,
    right: none,
  ),
  align: (left + top, left + top),
  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Instrumentos]],
  [#text(font: font-serif, size: 8.8pt)[Cuestionario sobre la Salud del Paciente (PHQ-9 y PHQ-8), Escala del Trastorno de Ansiedad Generalizada (GAD-7) y Escala Combinada de Ansiedad y Depresión (PHQ-ADS-16 y PHQ-ADS-15).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Base empírica y alcance geográfico]],
  [#text(font: font-serif, size: 8.8pt)[275.908 protocolos primarios auditados (264.011 en español estricto y 11.897 en hispanos de Estados Unidos entrevistados en inglés como contraste lingüístico). Cobertura probabilística nacional en Perú (ENDES 2018–2025), España (INE EESE/ESdE 2020–2025) y Estados Unidos (NHIS/NHANES), complementada con muestras urbanas y universitarias de Colombia y México y cohorte clínica ambulatoria de Lima, Perú. Cono Sur, Ecuador y Centroamérica se incorporarán en la edición v2.0.]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Estándares técnicos]],
  [#text(font: font-serif, size: 8.8pt)[AERA/APA/NCME (2014), ITC (2018), COSMIN Reporting Guideline 2.0 (2025), CET-R (2016), STROBE (2007), LOINC (30 códigos verificados) y HL7 FHIR R4.]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Licenciamiento]],
  [#text(font: font-serif, size: 8.8pt)[Manual, baremos abiertos, figuras y apéndices bajo *CC BY 4.0 Internacional* (Cláusula de No Endoso, Secc. 2(a)(6)). Código fuente y software bajo *Licencia MIT*. Reactivos literales de uso libre sin permiso ni regalías (copyright retenido por Pfizer Inc., liberación gratuita del 21 de julio de 2010).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Autor responsable]],
  [#text(font: font-serif, size: 8.8pt)[Jaime Alexander Imbaquingo Castro · ORCID: `https://orcid.org/0009-0001-3526-946X`]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Portal y DOI]],
  [#text(font: font-serif, size: 8.8pt)[`https://somosbivec.com/phq-gad/` · `https://github.com/bivecglobal/bivec-phq-ads-es` · Registro DOI en curso (Concept DOI Zenodo y Crossref PsyArXiv en depósito v1.0).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Verificación `SHA-256`]],
  [#text(font: font-mono, size: 7.9pt, fill: ink-sec)[5c508bfe65be0e4de0c839e32028b7aeab58cd8a...]],
  table.hline(stroke: 0.9pt + ink),
)

#v(1fr)
#line(length: 100%, stroke: 0.4pt + rule-light)
#v(4pt)
#grid(
  columns: (1fr, auto),
  text(font: font-sans, size: 8.3pt, weight: "semibold", fill: ink)[BIVEC Open Lab · Primera Edición · Versión 1.0 (2026)],
  text(font: font-sans, size: 8.1pt, fill: ink-muted)[El Playón de San Francisco, Sucumbíos, Ecuador]
)

// ==============================================================================
// PÁGINA 2: PÁGINA LEGAL, LICENCIAS, CITACIÓN, CONSORCIO ABIERTO Y TRAZABILIDAD
// ==============================================================================
#pagebreak()
#[
#set text(size: 9.35pt)
#set par(leading: 0.70em, spacing: 0.82em, justify: true)

#text(font: font-sans, size: 7.6pt, weight: "semibold", fill: ink-muted, tracking: 1.1pt)[CRÉDITOS, LICENCIAS Y TRAZABILIDAD METODOLÓGICA]
#v(2.5pt)
#text(font: font-serif, size: 14.4pt, weight: "bold", fill: ink)[Información Editorial, Derechos de Uso y Revisión Abierta]
#v(7pt)

*Identificación de la obra:* _Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español (incluye PHQ-8 y Escala Combinada PHQ-ADS)_. Manual Técnico N.° 02 (BIVEC-MT-02 · PHQ-GAD-ES), Primera Edición, Versión 1.0, 2026. Autor responsable: Jaime Alexander Imbaquingo Castro (ORCID: 0009-0001-3526-946X). Editado por BIVEC Open Lab (`https://somosbivec.com/`), Ecuador.

*Régimen de licencias y aviso oficial sobre los reactivos:* El texto de este manual técnico, sus tablas normativas, figuras científicas y apéndices imprimibles se distribuyen bajo licencia *Creative Commons Atribución 4.0 Internacional (CC BY 4.0)*, sujeta a la Cláusula de No Endoso (Sección 2(a)(6)): la reproducción o adaptación por terceros no implica aval clínico ni respaldo institucional de BIVEC Open Lab. El código reproducible, los paquetes de software (R, Python, Jamovi, SPSS, JavaScript, Excel sin macros) y los esquemas HL7 FHIR R4 se liberan bajo *Licencia MIT*. Los reactivos literales del PHQ-9, PHQ-8 y GAD-7 son de uso libre sin permiso ni regalías, reteniendo Pfizer Inc. la titularidad formal de derechos de autor conforme a su liberación gratuita del 21 de julio de 2010: _"Copyright © Pfizer Inc. All rights reserved. Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute."_ @pfizer2010release.

#note-box(
  "Citación oficial recomendada (APA 7)",
  [
    Imbaquingo Castro, J. A. (2026). _Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español. Baremos Estratificados, Equivalencia Internacional y Seguimiento Clínico (incluye PHQ-8 y Escala Combinada PHQ-ADS)_ (Manual Técnico BIVEC-MT-02, Versión 1.0). BIVEC Open Lab. `https://somosbivec.com/phq-gad/`

    _Recomendación académica:_ En informes clínicos y artículos científicos, cite este manual técnico junto con los artículos fundacionales de los autores originales de las escalas (Kroenke, Spitzer y Williams, 2001; Spitzer et al., 2006; Kroenke et al., 2016).
  ]
)

#note-box(
  "Revisión Abierta por Pares y Consorcio de Baremos Hispanos v2.0",
  [
    Esta primera edición se publica bajo un modelo de evaluación abierta y trazabilidad verificable. Se invita a investigadores, clínicos, docentes y tesistas de países aún no cubiertos por muestras probabilísticas en v1.0 (en particular Ecuador, Chile, Argentina, Uruguay, Centroamérica y muestras clínicas de España) a remitir observaciones técnicas mediante el registro público de incidencias del repositorio o aportar bases anonimizadas en `https://somosbivec.com/colaborar/`. Toda contribución auditada y verificada será reconocida de manera explícita en la actualización normativa v2.0.
  ]
)

*Nota técnica de reproducibilidad y transparencia metodológica:* Todas las estimaciones de esta obra proceden de microdatos oficiales primarios y repositorios abiertos verificados, estratificados por país, población y modalidad de aplicación. Cada tabla numérica y figura se compila de forma determinista desde `lock/psychometric_results.lock.json` bajo R 4.5.1 (`lavaan`, `mirt`, `survey`, `qgraph`, `sirt`, `metafor`, `quantreg`, `MASS`) y `Typst`. Antes de estimar modelos psicométricos, se verificó la exactitud de recodificación y ponderación frente a las cifras oficiales publicadas por el INE de España y el INEI de Perú (Tabla 6, Capítulo 4), registrando divergencias máximas de 0,04 puntos porcentuales. Se emplearon herramientas de asistencia computacional como apoyo en programación y edición técnica; todos los microdatos primarios, modelos estadísticos, resultados numéricos y criterios clínicos fueron verificados y son responsabilidad exclusiva del autor.
]

// ==============================================================================
// PÁGINA 3: ÍNDICE GENERAL + COMPOSICIÓN DEL PAQUETE REPRODUCIBLE
// ==============================================================================
#pagebreak()
#set par(justify: true)
#text(font: font-sans, size: 7.6pt, weight: "semibold", fill: ink-muted, tracking: 1.1pt)[ESTRUCTURA DEL MANUAL TÉCNICO]
#v(3pt)
#text(font: font-serif, size: 14.8pt, weight: "bold", fill: ink)[Índice General de Contenidos]
#v(8pt)

#show outline.entry.where(level: 1): it => {
  v(5pt, weak: true)
  text(font: font-serif, size: 9.4pt, weight: "bold", fill: ink)[#it]
}
#show outline.entry.where(level: 2): it => {
  text(font: font-sans, size: 8.5pt, fill: ink-sec)[#it]
}
#outline(title: none, depth: 2, indent: 1.2em)

#v(14pt)
#block(sticky: true, below: 5pt)[
  #text(font: font-sans, size: 9.0pt, weight: "bold", fill: ink)[Composición del paquete abierto reproducible BIVEC-MT-02 (Versión 1.0)]
]
#block(breakable: false)[
  #table(
    columns: (3.6cm, 1fr, 2.1cm),
    inset: (x: 4.5pt, y: 4.4pt),
    stroke: none,
    align: (left, left, left),
    table.header(
      table.hline(stroke: 1.0pt + ink),
      [*Componente*], [*Contenido y ruta en el repositorio abierto*], [*Licencia*],
      table.hline(stroke: 0.5pt + ink),
    ),
    [*Manual Técnico*], [Manual completo en tres partes (guía práctica, evidencia psicométrica y apéndices imprimibles A–D) con 14 tablas Booktabs y 6 figuras 300 DPI.], [CC BY 4.0],
    [*Apéndices Sueltos*], [Versiones independientes listas para imprimir en consulta: Cuadernillo 1 pág. (Apéndice A), Showcard 18 pt (Apéndice B), Hoja de Perfil 3D (Apéndice C) y Dossier CEISH/Crisis (Apéndice D).], [CC BY 4.0],
    [*Baremos y Lock*], [Tablas normativas estratificadas (`lock/open_norms_es.csv` y `.parquet`, 816 filas), tabla puente `crosswalk_phq8_who5_es.csv` y potencia `montecarlo_power_zero_inflated.csv`.], [CC BY 4.0],
    [*Suite de Software*], [Paquetes instalables `bivec-phq` (Python) y `bivecphq` (R), módulo Jamovi, sintaxis SPSS, motor JavaScript y dos libros Excel sin macros con paridad exacta `ROUND_HALF_UP`.], [MIT],
    [*Interoperabilidad*], [Recursos HL7 FHIR R4 (`fhir/`), mapeo verificado de 30 códigos LOINC y 50 viñetas de evaluación clínica (`lock/bivec_clinical_eval.jsonl`).], [MIT],
    table.hline(stroke: 1.0pt + ink),
  )
]

// ==============================================================================
// PARTE I · GUÍA PRÁCTICA DE USO CLÍNICO Y ACADÉMICO (CAPÍTULOS 1 A 3)
// ==============================================================================
#part-opener(
  "PARTE I",
  "Guía Práctica de Uso Clínico y Académico",
  "Qué miden las escalas, reglas de administración y puntuación, caso clínico resuelto, citación en tesis y tablas normativas estratificadas."
)

= Qué Miden las Escalas, Equivalencia Psicométrica y Alcance Ético

La evaluación rutinaria de sintomatología depresiva y ansiosa en atención primaria, servicios hospitalarios y tesis universitarias de habla hispana suele quedar atrapada entre dos extremos poco prácticos. Por un lado existen escalas extensas protegidas por licencias comerciales por hoja aplicada, difíciles de sostener en el seguimiento sesión a sesión dentro de servicios públicos o proyectos académicos con presupuesto acotado. Por el otro circulan hojas sueltas descargadas sin documentación psicométrica, sin reglas explícitas ante datos faltantes y sin baremos diferenciados por contexto de administración.

Este manual técnico ofrece un referente unificado para cuatro medidas complementarias originadas en el consorcio _Patient Health Questionnaire_ y autorizadas para uso libre sin permiso ni regalías por #cite(<pfizer2010release>, form: "prose"): el *PHQ-9* @kroenke2001phq9, el *PHQ-8* @kroenke2009phq8, el *GAD-7* @spitzer2006gad7 y la escala combinada *PHQ-ADS* en sus formatos de 16 y 15 ítems @kroenke2016phqads @chilcot2018phqads @kroenke2019phqads, en línea con la revisión acumulada sobre la familia PHQ @kroenke2010review. Todas comparten la misma ventana temporal de las últimas dos semanas y la misma escala ordinal de cuatro puntos (0 = Ningún día a 3 = Casi todos los días). En menos de cuatro minutos permiten obtener cribado ultrabreve (PHQ-2, GAD-2 y PHQ-4), puntuaciones específicas por síndrome, carga global de malestar emocional (PHQ-ADS), equivalencia internacional PROMIS T y seguimiento longitudinal individualizado.

El diseño metodológico y editorial de esta obra sigue las directrices internacionales para pruebas psicológicas y educativas @aera2014standards, la adaptación transcultural de tests @itc2018guidelines, el modelo español CET-R @hernandez2016cetr, la evaluación del riesgo de sesgo COSMIN @mokkink2018cosmin, la guía COSMIN Reporting Guideline 2.0 @gagnier2025cosmin2 y los estándares de reporte epidemiológico STROBE @vonelm2007strobe.

== Matriz psicométrica de equivalencia e intercambiabilidad

Seleccionar una escala exige valorar qué constructo cubre exactamente, qué tiempo demanda a la persona evaluada y si existe o no una conversión matemática verificada hacia otros instrumentos usados en el mismo servicio. La Tabla 1 resume la equivalencia técnica y los criterios de elección frente a los instrumentos más empleados en Iberoamérica y España.

#table-caption("1", "Matriz psicométrica de equivalencia, vinculación matemática e intercambiabilidad frente a instrumentos alternativos.")
#table(
  columns: (2.15cm, 1.45cm, 2.25cm, 2.55cm, 1fr),
  inset: (x: 4.0pt, y: 3.2pt),
  stroke: none,
  align: (left, left, left, left, left),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Instrumento*], [*Ítems / Min.*], [*Constructo principal*], [*Vinculación matemática*], [*Alcance clínico y cuándo preferirlo*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [*PHQ-9 + GAD-7 (PHQ-ADS)*], [16 ítems (3–4 min)], [Depresión DSM-5, ansiedad generalizada, ideación y distrés global.], [PROMIS T oficial vía PROsetta Stone @choi2014prosetta @schalet2014prosetta; estándares LOINC y FHIR R4.], [Opción primaria para atención primaria, psicología clínica, tesis y vigilancia epidemiológica con uso libre sin regalías.],
  [*PHQ-8*], [8 ítems (2 min)], [Sintomatología depresiva DSM-5 excluyendo el Ítem 9 de autolesión.], [Equivalencia diagnóstica comprobada con PHQ-9 @wu2020phq8; puente nacional con WHO-5 en Cap. 3.], [Indicado en encuestas anónimas masivas o investigaciones sin cobertura inmediata para atender respuestas positivas en el Ítem 9.],
  [*WHO-5*], [5 ítems (1 min)], [Bienestar psicológico positivo en las últimas dos semanas @topp2015who5.], [Tabla puente equipercentil española hacia PHQ-8 verificada en n = 40.720 (Tabla 4).], [Útil en tamizaje poblacional no estigmatizante o promoción de salud; requiere confirmación con PHQ-9/GAD-7 si WHO-5 ≤ 50.],
  [*DASS-21*], [21 ítems (5 min)], [Depresión anhedónica, activación autonómica ansiosa y estrés/tensión.], [Sin conversión directa 1-a-1 a PHQ-9 por ausencia de ítems somáticos de sueño y apetito.], [Adecuado cuando el objetivo principal es medir estrés laboral o académico junto a afecto negativo; no mapea criterios DSM-5.],
  [*HADS*], [14 ítems (4 min)], [Ansiedad y depresión hospitalaria sin reactivos vegetativos.], [No intercambiable de forma directa con PHQ-9 en puntuación bruta; licencia comercial.], [Preferible en pacientes oncológicos o internados donde fatiga y pérdida de apetito responden a la enfermedad médica, si existe licencia.],
  [*BDI-II / BAI*], [21 + 21 (12 min)], [Severidad cognitivo-afectiva depresiva y síntomas físicos de ansiedad.], [BDI-II convertible a métrica común PHQ-9 / PROMIS T mediante PROsetta Stone @choi2014prosetta.], [Útil cuando se requiere alta granularidad cognitiva en investigación clínica, asumiendo mayor tiempo y licencia comercial.],
  [*STAI*], [40 ítems (12 min)], [Diferenciación entre ansiedad estado transitoria y rasgo estable.], [Constructo parcialmente distinto al GAD-7 (estado/rasgo vs. frecuencia 14 días); licencia comercial.], [Indicado en investigación de vulnerabilidad de rasgo; demasiado extenso para monitoreo clínico semanal.],
  [*MINI / SCID-5*], [Entrevista (15–60 min)], [Diagnóstico categorial formal según criterios DSM-5 y CIE-11.], [Estándar de referencia diagnóstico externo frente al cual se calibran sensibilidad y especificidad.], [Necesaria tras un cribado positivo (PHQ-9 o GAD-7 ≥ 10) cuando se requiere confirmar diagnóstico o descartar bipolaridad.],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[La ausencia de conversión matemática directa indica que dos escalas miden aspectos distintos o en métricas no equivalentes y no deben intercambiarse en un mismo seguimiento longitudinal.]

== Contraindicaciones absolutas, alcance geográfico y vigencia normativa

Delimitar dónde una prueba no debe utilizarse protege tanto a las personas evaluadas como la validez legal de las decisiones profesionales @aera2014standards. El PHQ-9, el PHQ-8, el GAD-7 y el PHQ-ADS están validados únicamente para cribado clínico, seguimiento colaborativo del tratamiento e investigación científica.

#note-box(
  "SEGURIDAD ÉTICA · Contraindicación absoluta en selección laboral y peritajes forenses",
  [
    Los reactivos de PHQ-9 y GAD-7 son completamente transparentes y carecen de escalas internas de simulación, disimulación o deseabilidad social. En contextos con incentivos externos fuertes, una persona puede minimizar síntomas para acceder a un empleo o amplificarlos para obtener beneficios económicos o legales. Por esta razón, se establece como *contraindicación absoluta* el uso de estas escalas para descartar candidaturas en selección de personal, fundamentar sanciones laborales o emitir dictámenes forenses vinculantes sin evaluación clínica estructurada ni pruebas independientes de validez de síntomas.
  ],
  clinical-alert: true
)

*Límite de edad (solo población adulta ≥ 18 años):* Los baremos, percentiles y curvas normativas de este manual fueron calibrados exclusivamente en personas adultas de 18 años o más y *no deben aplicarse a niños ni a adolescentes menores de 18 años*. Para población adolescente deben emplearse adaptaciones validadas como el PHQ-A junto con baremos infantojuveniles específicos @casares2024spain.

*Alcance geográfico de esta edición y vigencia quinquenal (2026–2031):* Los baremos de la Versión 1.0 ofrecen cobertura probabilística nacional en Perú (ENDES), España (INE EESE/ESdE en PHQ-8 y WHO-5) y población hispana de Estados Unidos (NHIS/NHANES), junto con muestras urbanas y universitarias de Colombia y México y una cohorte clínica ambulatoria de Lima, Perú. Al emplear estas tablas en países aún no cubiertos por muestras probabilísticas propias (como Ecuador, Chile, Argentina, Uruguay o Centroamérica), el profesional debe seleccionar el estrato más próximo por modalidad de administración y documentar dicha referencia de forma explícita. Dada la variación epidemiológica observada entre 2018 y 2025 (Capítulo 4), se recomienda una vigencia normativa de cinco años (2026–2031), sujeta a recalibración con nuevas olas nacionales y aportes del Consorcio v2.0.

= Administración, Corrección, Caso Clínico Resuelto y Uso en Tesis

== Preparación, anclaje de 14 días y equivalencia léxica panhispánica

La calidad de una puntuación depende tanto del modelo estadístico como de una aplicación cuidada en el consultorio o en pantalla. Antes de entregar el cuadernillo, el evaluador debe garantizar privacidad, verificar la lectura sin dificultades visuales (ofreciendo la Tarjeta Visual de 18 pt del Apéndice B en adultos mayores o baja escolaridad) y anclar en fechas concretas la ventana de dos semanas. Preguntar en abstracto por "las últimas dos semanas" suele mezclar recuerdos del último mes o reducirse al malestar del mismo día; precisar verbalmente las fechas exactas ("desde el lunes de hace dos semanas hasta hoy") reduce ese sesgo retrospectivo.

Para preservar la comparabilidad entre países sin alterar el significado clínico original @pfizer2010release, se mantiene íntegra la formulación validada del PHQ-9 en España, Chile, México, Colombia y Ecuador @diezquevedo2001spain @baader2012chile @familiar2015mexico @cassianimiranda2021colombia @quinonezfreire2021ecuador @lopezguerra2022ecuador, junto con la adaptación española del GAD-7 @garciacampayo2010gad7es y referencias en población joven @casares2024spain. El Apéndice A ofrece la versión panhispánica neutra en una sola página A4 lista para fotocopiar; en `spec/instrument_spec.json` se registran en paralelo las variantes locales de España (Nunca / Casi cada día) y Latinoamérica (Ningún día / Casi todos los días).

== Reglas deterministas de puntuación, prorrateo `ROUND_HALF_UP` y cinco reglas de papel sucio

Una fuente frecuente de discrepancia silenciosa entre hojas de cálculo y programas estadísticos aparece al redondear mitades exactas (por ejemplo, 13,5 se redondea a 14 en Excel y SPSS, pero puede caer en 14 o 12 bajo redondeo bancario al par más cercano). Todo el ecosistema BIVEC fija la regla aritmética determinista `ROUND_HALF_UP` (redondeo simétrico hacia arriba desde 0,5), asegurando resultados idénticos al cuarto decimal entre corrección manual, Excel, R, Python, Jamovi, SPSS y web.

*Manejo de omisiones y bloqueo obligatorio del Ítem 9:* En el *PHQ-9* se permite prorratear únicamente cuando faltan 1 o 2 ítems y ninguno de ellos es el Ítem 9: `PHQ9 = ROUND_HALF_UP((Suma_observada / k_observados) * 9)`. Con 3 o más omisiones el protocolo resulta inválido. Si el *Ítem 9* queda en blanco, queda prohibido imputarlo con el promedio de los ítems 1 a 8, porque encubriría una negativa a responder sobre autolesión; el protocolo bloquea la puntuación PHQ-9 (`Bit 32`), reporta únicamente el *PHQ-8* (si tiene 7 u 8 respuestas válidas) y requiere aclaración verbal directa. En el *PHQ-8* y el *GAD-7* se admite como máximo 1 ítem omitido (`(Suma / 7) * 8` y `(Suma / 6) * 7` con `ROUND_HALF_UP`); con 2 o más omisiones la escala se invalida.

*Cinco reglas de campo para cuadernillos en papel:* Al corregir hojas impresas con marcas ambiguas, aplique siempre el mismo criterio:

1. *Doble marca contigua en la misma fila (por ejemplo, 1 y 2):* registre el valor mayor (2) por principio clínico conservador y anote la observación al margen.
2. *Doble marca no contigua (por ejemplo, 0 y 3):* considere ese ítem como omitido y aclárelo verbalmente antes de cerrar la consulta; si no es posible verificarlo, computa dentro del cupo máximo de omisiones.
3. *Marca situada entre dos columnas:* asigne el número más próximo solo si la intención gráfica es inequívoca; ante duda genuina, consulte a la persona o codifique como omitido.
4. *Tachadura limpia y nueva marca:* prevalece la corrección clara sin penalización.
5. *Anotación verbal en el Ítem 9 sin rodear número:* cualquier comentario al margen sobre cansancio de vivir o deseo de desaparecer activa de inmediato el protocolo de seguridad del Ítem 9.

== Protocolo invariante de seguridad del Ítem 9 y devolución anti-nocebo

El Ítem 9 del PHQ-9 ("Ha pensado que estaría mejor muerto(a) o se le ha ocurrido lastimarse de alguna manera") no puede tratarse como un sumando más. El seguimiento longitudinal de más de ochenta mil pacientes @simon2013item9 comprobó que cualquier respuesta igual o mayor a 1 eleva de manera sostenida el riesgo acumulado de intento o muerte por suicidio durante los doce meses posteriores.

#note-box(
  "SEGURIDAD CLÍNICA · Dos reglas innegociables del Ítem 9",
  [
    Primera regla: cualquier respuesta ≥ 1 en el Ítem 9 dispara valoración clínica inmediata de seguridad, *incluso cuando la puntuación total del PHQ-9 sea baja (menor a 10)*. Segunda regla: ninguna bandera de calidad de respuesta, rapidez extrema (`Bit 1`) o cadena repetitiva (`Bit 2`) @meade2012careless @curran2016careless @ward2023careless puede silenciar jamás la alerta del Ítem 9 (`Bit 16`). Ante una marca positiva, utilice el Guion C del Apéndice D y estructure la valoración de riesgo con la escala C-SSRS @posner2011cssrs junto al directorio de líneas gratuitas 24/7.
  ],
  clinical-alert: true
)

De igual modo, devolver un cribado positivo con etiquetas diagnósticas cerradas puede generar estigma, efecto nocebo o abandono temprano del tratamiento. El Apéndice D proporciona cuatro guiones verbales listos para consulta que explican las puntuaciones con claridad clínica sin patologizar.

== Caso clínico resuelto paso a paso (de la hoja marcada al seguimiento 3D)

Para ilustrar el flujo completo desde el cuadernillo hasta la decisión clínica, considere el caso de una mujer de 31 años evaluada en consulta psicológica ambulatoria (autoinforme en papel, sin omisiones).

*Paso 1 · Lectura de la hoja y puntuaciones directas (T0):* En el PHQ-9 marcó [2, 2, 3, 2, 1, 2, 2, 1, 1], lo que suma *PHQ-9 = 16* (banda *Moderadamente severa*) y *PHQ-8 = 15*, con dificultad funcional = *2* ("Muy difícil"). En el GAD-7 marcó [2, 2, 2, 2, 1, 2, 1], sumando *GAD-7 = 12* (banda *Moderada*). La suma combinada asciende a *PHQ-ADS-16 = 28* (banda *Moderado*, próximo al umbral severo de 30).

*Paso 2 · Cuadrante, Algoritmo Dual y controles de seguridad:* Dado que PHQ-9 ≥ 10 y GAD-7 ≥ 10, la paciente se ubica en el *Cuadrante Q4 (comorbilidad mixta depresivo-ansiosa)*. Ambos síntomas nucleares DSM-5 están presentes (`PHQ1 = 2` y `PHQ2 = 2`, con 6 síntomas ≥ 2 más Ítem 9 = 1), descartando un falso positivo puramente somático (`Bit 64` inactivo). Sin embargo, dos controles resultan obligatorios antes de planificar el abordaje: primero, al marcar *Ítem 9 = 1*, se activa la entrevista de seguridad (`Bit 16`) con valoración estructurada C-SSRS y plan de protección; segundo, al superar PHQ-9 ≥ 10, se tamizan antecedentes de hipomanía (HCL-32 o MDQ) para descartar depresión bipolar antes de considerar cualquier derivación farmacológica.

*Paso 3 · Ubicación normativa e internacional:* Como referencia comunitaria urbana en consulta, en la Tabla 2 un PHQ-9 = 16 corresponde al *percentil 91,0* en adultos urbanos (Cali 2022), a una puntuación internacional *PROMIS T = 66,9* (EE = 3,2) y a un rasgo latente *θ = 1,85* (SE = 0,22). En la Tabla 3, un GAD-7 = 12 equivale al *percentil 84,7* en adultos urbanos, *PROMIS T = 65,0* (EE = 3,1) y *θ = 1,91* (SE = 0,22).

*Paso 4 · Seguimiento longitudinal 3D a las 4 semanas (T1):* Tras cuatro sesiones de intervención (28 días, superando el periodo de cautela de 7 días de Shrout et al., 2018), la paciente puntúa *PHQ-9 = 7* (Ítem 9 = 0) y *GAD-7 = 5* (*PHQ-ADS-16 = 12*). Ambas escalas satisfacen simultáneamente los tres criterios de mejoría real: en PHQ-9 logra una reducción del *56,3 %* (supera el MCID del 20 % y la respuesta ≥ 50 %), un índice individualizado *Z#sub[RCI] = -2,26* (≤ -1,96, cambio fiable al 95 %) y remisión clínica (\< 10); en GAD-7 alcanza una reducción del *58,3 %*, *Z#sub[RCI] = -2,04* (≤ -1,96) y remisión bajo 10.

== Párrafo metodológico modelo para tesis y artículos (APA 7)

Quienes utilicen este manual en proyectos de grado, tesis de posgrado o artículos empíricos pueden adaptar el siguiente modelo en el apartado _Instrumentos_ del método, integrando los autores originales y las reglas psicométricas de la edición hispanohablante:

#note-box(
  "Modelo adaptable para la sección Instrumentos (APA 7)",
  [
    "Para evaluar sintomatología depresiva y ansiosa durante las últimas dos semanas se aplicaron las versiones en español del Cuestionario sobre la Salud del Paciente (PHQ-9; Kroenke et al., 2001) y la Escala del Trastorno de Ansiedad Generalizada (GAD-7; Spitzer et al., 2006), junto con su índice compuesto de distrés PHQ-ADS (Kroenke et al., 2016), instrumentos de uso libre sin permiso ni regalías autorizados por Pfizer Inc. (2010). Ambos emplean una escala ordinal de 0 (_Ningún día_) a 3 (_Casi todos los días_). La puntuación, el manejo de omisiones mediante redondeo determinista `ROUND_HALF_UP`, la salvaguarda clínica del Ítem 9 y la interpretación normativa estratificada por modalidad de administración siguieron el manual técnico unificado en español de Imbaquingo Castro (2026), en el cual los estratos hispanohablantes muestran consistencia interna α = 0,81–0,88 (ω ordinal = 0,87–0,94) en PHQ-9 y α = 0,87–0,90 (ω ordinal = 0,90–0,95) en GAD-7."
  ]
)

= Tablas Normativas Estratificadas, Equivalencia PROMIS T y WHO-5

Para interpretar una puntuación directa sin distorsiones de modalidad, siga tres pasos sencillos: (1) elija el bloque de columnas que corresponde al formato real en que se aplicó la prueba (*CAPI poblacional* en encuestas domiciliarias, *encuesta urbana cara a cara* de Cali 2022, o *autoinforme digital* universitario); (2) ubique la fila de la puntuación directa para leer el percentil `mid-rank` exacto; y (3) anote en la misma fila las dos métricas estandarizadas internacionales: *PROMIS T* de PROsetta Stone @choi2014prosetta @schalet2014prosetta (media poblacional estadounidense = 50, DE = 10) y *TRI-EAP* (θ y SE) para el cálculo longitudinal del Capítulo 7. Los archivos completos para las cinco escalas (816 filas en 27 estratos) se encuentran en `lock/open_norms_es.csv` y `.parquet`.

#table-caption("2", "Baremos hispanos estratificados de PHQ-9 (0–27), equivalencia PROMIS T (Choi et al., 2014) y puntuación latente TRI-EAP.")
#table(
  columns: (0.72cm, 1.50cm, 1.00cm, 1.00cm, 1.00cm, 1.08cm, 1.12cm, 1.12cm, 1.78cm, 1fr),
  inset: (x: 3.2pt, y: 3.1pt),
  stroke: none,
  align: (center, left, right, right, right, right, right, right, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Punt.*], [*Banda*], [*PE Tot.*], [*PE Hom.*], [*PE Muj.*], [*US CAPI*], [*CO 2022*], [*CO Uni.*], [*PROMIS T (EE)*], [*θ EAP (SE)*],
    table.hline(stroke: 0.5pt + ink),
  ),
  table.cell()[*0*], table.cell()[Mínima], table.cell()[25,3], table.cell()[30,0], table.cell()[21,0], table.cell()[18,6], table.cell()[10,2], table.cell()[1,9], table.cell()[*37,4* (6,4)], table.cell()[-0,73 (0,67)],
  table.cell()[*1*], table.cell()[Mínima], table.cell()[54,9], table.cell()[64,8], table.cell()[45,9], table.cell()[43,8], table.cell()[24,8], table.cell()[6,0], table.cell()[*42,7* (5,3)], table.cell()[0,06 (0,41)],
  table.cell()[*2*], table.cell()[Mínima], table.cell()[63,0], table.cell()[72,9], table.cell()[54,0], table.cell()[55,2], table.cell()[34,4], table.cell()[11,6], table.cell()[*45,9* (4,8)], table.cell()[0,36 (0,34)],
  table.cell()[*3*], table.cell()[Mínima], table.cell()[70,1], table.cell()[79,1], table.cell()[61,9], table.cell()[64,7], table.cell()[44,0], table.cell()[18,4], table.cell()[*48,3* (4,7)], table.cell()[0,54 (0,34)],
  table.cell()[*4*], table.cell()[Mínima], table.cell()[76,1], table.cell()[84,1], table.cell()[68,7], table.cell()[72,0], table.cell()[51,8], table.cell()[25,3], table.cell()[*50,5* (4,3)], table.cell()[0,72 (0,29)],
  table.cell(fill: rgb("#F8F9FA"), )[*5*], table.cell(fill: rgb("#F8F9FA"), )[Leve], table.cell(fill: rgb("#F8F9FA"), )[80,8], table.cell(fill: rgb("#F8F9FA"), )[87,6], table.cell(fill: rgb("#F8F9FA"), )[74,6], table.cell(fill: rgb("#F8F9FA"), )[77,5], table.cell(fill: rgb("#F8F9FA"), )[57,7], table.cell(fill: rgb("#F8F9FA"), )[32,1], table.cell(fill: rgb("#F8F9FA"), )[*52,5* (4,0)], table.cell(fill: rgb("#F8F9FA"), )[0,86 (0,27)],
  table.cell()[*6*], table.cell()[Leve], table.cell()[84,6], table.cell()[90,2], table.cell()[79,4], table.cell()[82,1], table.cell()[63,0], table.cell()[38,7], table.cell()[*54,2* (3,8)], table.cell()[0,98 (0,26)],
  table.cell()[*7*], table.cell()[Leve], table.cell()[87,6], table.cell()[92,5], table.cell()[83,3], table.cell()[86,0], table.cell()[68,1], table.cell()[44,9], table.cell()[*55,8* (3,7)], table.cell()[1,09 (0,25)],
  table.cell()[*8*], table.cell()[Leve], table.cell()[90,1], table.cell()[94,1], table.cell()[86,5], table.cell()[89,4], table.cell()[72,3], table.cell()[50,7], table.cell()[*57,2* (3,6)], table.cell()[1,19 (0,25)],
  table.cell()[*9*], table.cell()[Leve], table.cell()[92,2], table.cell()[95,5], table.cell()[89,1], table.cell()[91,5], table.cell()[75,9], table.cell()[56,8], table.cell()[*58,6* (3,5)], table.cell()[1,28 (0,24)],
  table.cell(fill: rgb("#F8F9FA"), )[*10*], table.cell(fill: rgb("#F8F9FA"), )[Moderada], table.cell(fill: rgb("#F8F9FA"), )[93,7], table.cell(fill: rgb("#F8F9FA"), )[96,6], table.cell(fill: rgb("#F8F9FA"), )[91,1], table.cell(fill: rgb("#F8F9FA"), )[93,0], table.cell(fill: rgb("#F8F9FA"), )[78,6], table.cell(fill: rgb("#F8F9FA"), )[62,1], table.cell(fill: rgb("#F8F9FA"), )[*59,9* (3,4)], table.cell(fill: rgb("#F8F9FA"), )[1,37 (0,24)],
  table.cell()[*11*], table.cell()[Moderada], table.cell()[94,9], table.cell()[97,3], table.cell()[92,7], table.cell()[94,1], table.cell()[80,9], table.cell()[66,3], table.cell()[*61,1* (3,3)], table.cell()[1,45 (0,23)],
  table.cell()[*12*], table.cell()[Moderada], table.cell()[95,7], table.cell()[97,8], table.cell()[93,8], table.cell()[95,0], table.cell()[83,5], table.cell()[70,6], table.cell()[*62,3* (3,3)], table.cell()[1,53 (0,23)],
  table.cell()[*13*], table.cell()[Moderada], table.cell()[96,4], table.cell()[98,2], table.cell()[94,7], table.cell()[95,9], table.cell()[86,0], table.cell()[75,0], table.cell()[*63,5* (3,2)], table.cell()[1,61 (0,23)],
  table.cell()[*14*], table.cell()[Moderada], table.cell()[96,9], table.cell()[98,5], table.cell()[95,5], table.cell()[96,5], table.cell()[88,1], table.cell()[78,8], table.cell()[*64,7* (3,2)], table.cell()[1,69 (0,22)],
  table.cell(fill: rgb("#F8F9FA"), )[*15*], table.cell(fill: rgb("#F8F9FA"), )[Mod. sev.], table.cell(fill: rgb("#F8F9FA"), )[97,5], table.cell(fill: rgb("#F8F9FA"), )[98,8], table.cell(fill: rgb("#F8F9FA"), )[96,3], table.cell(fill: rgb("#F8F9FA"), )[97,0], table.cell(fill: rgb("#F8F9FA"), )[89,7], table.cell(fill: rgb("#F8F9FA"), )[82,0], table.cell(fill: rgb("#F8F9FA"), )[*65,8* (3,2)], table.cell(fill: rgb("#F8F9FA"), )[1,77 (0,22)],
  table.cell()[*16*], table.cell()[Mod. sev.], table.cell()[98,0], table.cell()[99,1], table.cell()[97,0], table.cell()[97,5], table.cell()[91,0], table.cell()[85,2], table.cell()[*66,9* (3,2)], table.cell()[1,85 (0,22)],
  table.cell()[*17*], table.cell()[Mod. sev.], table.cell()[98,3], table.cell()[99,2], table.cell()[97,5], table.cell()[98,1], table.cell()[92,2], table.cell()[87,7], table.cell()[*68,0* (3,1)], table.cell()[1,92 (0,22)],
  table.cell()[*18*], table.cell()[Mod. sev.], table.cell()[98,6], table.cell()[99,3], table.cell()[97,9], table.cell()[98,5], table.cell()[93,4], table.cell()[89,7], table.cell()[*69,2* (3,2)], table.cell()[2,00 (0,23)],
  table.cell()[*19*], table.cell()[Mod. sev.], table.cell()[98,8], table.cell()[99,4], table.cell()[98,3], table.cell()[98,9], table.cell()[94,8], table.cell()[91,5], table.cell()[*70,3* (3,2)], table.cell()[2,08 (0,23)],
  table.cell(fill: rgb("#F8F9FA"), )[*20*], table.cell(fill: rgb("#F8F9FA"), )[Severa], table.cell(fill: rgb("#F8F9FA"), )[99,0], table.cell(fill: rgb("#F8F9FA"), )[99,5], table.cell(fill: rgb("#F8F9FA"), )[98,6], table.cell(fill: rgb("#F8F9FA"), )[99,1], table.cell(fill: rgb("#F8F9FA"), )[95,8], table.cell(fill: rgb("#F8F9FA"), )[93,2], table.cell(fill: rgb("#F8F9FA"), )[*71,5* (3,2)], table.cell(fill: rgb("#F8F9FA"), )[2,17 (0,24)],
  table.cell()[*21*], table.cell()[Severa], table.cell()[99,3], table.cell()[99,6], table.cell()[98,9], table.cell()[99,4], table.cell()[96,5], table.cell()[94,6], table.cell()[*72,7* (3,3)], table.cell()[2,26 (0,24)],
  table.cell()[*22*], table.cell()[Severa], table.cell()[99,4], table.cell()[99,7], table.cell()[99,2], table.cell()[99,7], table.cell()[97,4], table.cell()[95,8], table.cell()[*74,0* (3,4)], table.cell()[2,35 (0,25)],
  table.cell()[*23*], table.cell()[Severa], table.cell()[99,5], table.cell()[99,8], table.cell()[99,3], table.cell()[99,7], table.cell()[98,0], table.cell()[97,0], table.cell()[*75,3* (3,5)], table.cell()[2,45 (0,27)],
  table.cell()[*24*], table.cell()[Severa], table.cell()[99,6], table.cell()[99,8], table.cell()[99,5], table.cell()[99,8], table.cell()[98,4], table.cell()[98,0], table.cell()[*76,7* (3,6)], table.cell()[2,57 (0,29)],
  table.cell()[*25*], table.cell()[Severa], table.cell()[99,7], table.cell()[99,9], table.cell()[99,6], table.cell()[99,8], table.cell()[98,9], table.cell()[98,8], table.cell()[*78,3* (3,7)], table.cell()[2,71 (0,31)],
  table.cell()[*26*], table.cell()[Severa], table.cell()[99,8], table.cell()[99,9], table.cell()[99,7], table.cell()[99,9], table.cell()[99,3], table.cell()[99,3], table.cell()[*80,0* (3,8)], table.cell()[2,82 (0,32)],
  table.cell()[*27*], table.cell()[Severa], table.cell()[99,9], table.cell()[99,9], table.cell()[99,9], table.cell()[100,0], table.cell()[99,8], table.cell()[99,7], table.cell()[*82,3* (3,8)], table.cell()[3,12 (0,40)],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Percentiles `mid-rank` por estrato homogéneo: PE Tot./Hom./Muj. = Perú ENDES 2025 ponderado (n = 28.438, CAPI); US CAPI = EE. UU. NHANES en español estricto ponderado (n = 1.758); CO 2022 = Cali Adultos 2022 encuesta urbana cara a cara (n = 1.270); CO Uni. = Cali Universitarios autoinforme digital (n = 2.992). PROMIS T verificado fila a fila contra Choi et al. (2014, Tabla 3: 13 → 63,5; 14 → 64,7). θ EAP calibrado en ENDES 2025.]

#table-caption("3", "Baremos hispanos estratificados de GAD-7 (0–21), equivalencia PROMIS T (Schalet et al., 2014) y puntuación latente TRI-EAP.")
#table(
  columns: (0.72cm, 1.50cm, 1.02cm, 1.02cm, 1.02cm, 1.08cm, 1.08cm, 1.08cm, 1.78cm, 1fr),
  inset: (x: 3.2pt, y: 3.1pt),
  stroke: none,
  align: (center, left, right, right, right, right, right, right, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Punt.*], [*Banda*], [*NHIS ES*], [*NHIS H*], [*NHIS M*], [*CO 2022*], [*CO Uni.*], [*MX Med.*], [*PROMIS T (EE)*], [*θ EAP (SE)*],
    table.hline(stroke: 0.5pt + ink),
  ),
  table.cell()[*0*], table.cell()[Mínima], table.cell()[32,7], table.cell()[35,2], table.cell()[30,4], table.cell()[11,7], table.cell()[1,8], table.cell()[2,3], table.cell()[*38,5* (6,1)], table.cell()[-0,53 (0,73)],
  table.cell()[*1*], table.cell()[Mínima], table.cell()[70,6], table.cell()[75,7], table.cell()[66,0], table.cell()[27,7], table.cell()[5,6], table.cell()[7,8], table.cell()[*44,5* (4,6)], table.cell()[0,39 (0,42)],
  table.cell()[*2*], table.cell()[Mínima], table.cell()[78,8], table.cell()[83,7], table.cell()[74,4], table.cell()[36,5], table.cell()[10,5], table.cell()[14,6], table.cell()[*47,9* (4,0)], table.cell()[0,73 (0,33)],
  table.cell()[*3*], table.cell()[Mínima], table.cell()[84,2], table.cell()[88,1], table.cell()[80,7], table.cell()[45,2], table.cell()[16,7], table.cell()[21,9], table.cell()[*50,4* (3,7)], table.cell()[0,90 (0,34)],
  table.cell()[*4*], table.cell()[Mínima], table.cell()[88,2], table.cell()[91,2], table.cell()[85,5], table.cell()[53,1], table.cell()[23,7], table.cell()[31,1], table.cell()[*52,6* (3,5)], table.cell()[1,09 (0,28)],
  table.cell(fill: rgb("#F8F9FA"), )[*5*], table.cell(fill: rgb("#F8F9FA"), )[Leve], table.cell(fill: rgb("#F8F9FA"), )[91,2], table.cell(fill: rgb("#F8F9FA"), )[93,8], table.cell(fill: rgb("#F8F9FA"), )[88,9], table.cell(fill: rgb("#F8F9FA"), )[58,7], table.cell(fill: rgb("#F8F9FA"), )[31,8], table.cell(fill: rgb("#F8F9FA"), )[40,9], table.cell(fill: rgb("#F8F9FA"), )[*54,6* (3,4)], table.cell(fill: rgb("#F8F9FA"), )[1,23 (0,25)],
  table.cell()[*6*], table.cell()[Leve], table.cell()[93,6], table.cell()[95,8], table.cell()[91,5], table.cell()[63,8], table.cell()[40,5], table.cell()[49,4], table.cell()[*56,3* (3,3)], table.cell()[1,35 (0,24)],
  table.cell()[*7*], table.cell()[Leve], table.cell()[95,1], table.cell()[96,9], table.cell()[93,4], table.cell()[68,7], table.cell()[50,0], table.cell()[57,8], table.cell()[*57,9* (3,3)], table.cell()[1,46 (0,24)],
  table.cell()[*8*], table.cell()[Leve], table.cell()[95,9], table.cell()[97,6], table.cell()[94,4], table.cell()[72,7], table.cell()[58,5], table.cell()[65,6], table.cell()[*59,4* (3,3)], table.cell()[1,56 (0,23)],
  table.cell()[*9*], table.cell()[Leve], table.cell()[96,6], table.cell()[98,1], table.cell()[95,2], table.cell()[76,3], table.cell()[64,8], table.cell()[72,3], table.cell()[*60,9* (3,2)], table.cell()[1,65 (0,22)],
  table.cell(fill: rgb("#F8F9FA"), )[*10*], table.cell(fill: rgb("#F8F9FA"), )[Moderada], table.cell(fill: rgb("#F8F9FA"), )[97,3], table.cell(fill: rgb("#F8F9FA"), )[98,6], table.cell(fill: rgb("#F8F9FA"), )[96,0], table.cell(fill: rgb("#F8F9FA"), )[79,6], table.cell(fill: rgb("#F8F9FA"), )[70,1], table.cell(fill: rgb("#F8F9FA"), )[77,5], table.cell(fill: rgb("#F8F9FA"), )[*62,3* (3,2)], table.cell(fill: rgb("#F8F9FA"), )[1,74 (0,22)],
  table.cell()[*11*], table.cell()[Moderada], table.cell()[97,7], table.cell()[98,9], table.cell()[96,7], table.cell()[82,3], table.cell()[74,9], table.cell()[81,8], table.cell()[*63,7* (3,2)], table.cell()[1,83 (0,22)],
  table.cell()[*12*], table.cell()[Moderada], table.cell()[98,1], table.cell()[99,0], table.cell()[97,3], table.cell()[84,7], table.cell()[79,3], table.cell()[85,2], table.cell()[*65,0* (3,1)], table.cell()[1,91 (0,22)],
  table.cell()[*13*], table.cell()[Moderada], table.cell()[98,5], table.cell()[99,2], table.cell()[97,8], table.cell()[87,0], table.cell()[83,3], table.cell()[88,0], table.cell()[*66,4* (3,1)], table.cell()[2,00 (0,22)],
  table.cell()[*14*], table.cell()[Moderada], table.cell()[98,7], table.cell()[99,3], table.cell()[98,1], table.cell()[88,8], table.cell()[86,8], table.cell()[90,5], table.cell()[*67,7* (3,1)], table.cell()[2,08 (0,22)],
  table.cell(fill: rgb("#F8F9FA"), )[*15*], table.cell(fill: rgb("#F8F9FA"), )[Severa], table.cell(fill: rgb("#F8F9FA"), )[98,8], table.cell(fill: rgb("#F8F9FA"), )[99,4], table.cell(fill: rgb("#F8F9FA"), )[98,3], table.cell(fill: rgb("#F8F9FA"), )[90,6], table.cell(fill: rgb("#F8F9FA"), )[89,8], table.cell(fill: rgb("#F8F9FA"), )[92,4], table.cell(fill: rgb("#F8F9FA"), )[*69,0* (3,1)], table.cell(fill: rgb("#F8F9FA"), )[2,17 (0,22)],
  table.cell()[*16*], table.cell()[Severa], table.cell()[99,0], table.cell()[99,5], table.cell()[98,5], table.cell()[92,6], table.cell()[92,4], table.cell()[94,4], table.cell()[*70,4* (3,2)], table.cell()[2,26 (0,23)],
  table.cell()[*17*], table.cell()[Severa], table.cell()[99,0], table.cell()[99,5], table.cell()[98,6], table.cell()[94,5], table.cell()[94,3], table.cell()[96,5], table.cell()[*71,9* (3,3)], table.cell()[2,37 (0,24)],
  table.cell()[*18*], table.cell()[Severa], table.cell()[99,2], table.cell()[99,6], table.cell()[98,8], table.cell()[96,0], table.cell()[96,1], table.cell()[97,6], table.cell()[*73,5* (3,4)], table.cell()[2,47 (0,26)],
  table.cell()[*19*], table.cell()[Severa], table.cell()[99,3], table.cell()[99,7], table.cell()[98,9], table.cell()[97,2], table.cell()[97,6], table.cell()[98,4], table.cell()[*75,3* (3,6)], table.cell()[2,62 (0,29)],
  table.cell()[*20*], table.cell()[Severa], table.cell()[99,3], table.cell()[99,7], table.cell()[98,9], table.cell()[98,2], table.cell()[98,6], table.cell()[99,0], table.cell()[*77,2* (3,7)], table.cell()[2,73 (0,30)],
  table.cell()[*21*], table.cell()[Severa], table.cell()[99,7], table.cell()[99,9], table.cell()[99,5], table.cell()[99,3], table.cell()[99,5], table.cell()[99,5], table.cell()[*80,1* (4,1)], table.cell()[3,02 (0,39)],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[NHIS ES/H/M = EE. UU. NHIS 2019–2025 entrevista estricta en español ponderada (n = 2.323, CAPI); CO 2022 = Cali Adultos 2022 encuesta urbana cara a cara (n = 1.270); CO Uni. (n = 2.992) y MX Med. (n = 765) = autoinforme digital. PROMIS T verificado contra Schalet et al. (2014, Tabla 3). θ EAP calibrado en NHIS Español.]

== Puente nacional España WHO-5 ↔ PHQ-8 y normas de ciclo vital (18–85+)

La aplicación simultánea del Índice de Bienestar *WHO-5* @topp2015who5 y el *PHQ-8* en las encuestas nacionales oficiales de España (`ESdE 2023` y `ESdE 2025`, n = 40.720 adultos ponderados) permite traducir de forma empírica ambos cribados en atención primaria. Debido al cambio parcial de modalidad señalado por el INE entre 2023 y 2025, se reportan primero las cifras por ola: en *ESdE 2023* (n = 20.333), el WHO-5 alcanza una AUC ponderada de 0,8970, con sensibilidad del 57,7 % y especificidad del 93,9 % en WHO-5 ≤ 50 (anclaje equipercentil para PHQ-8 = 10 en *WHO-5 = 52*); en *ESdE 2025* (n = 20.387), la AUC asciende a 0,9004, la sensibilidad en WHO-5 ≤ 50 sube a 72,4 % (especificidad 90,0 %) y el punto equipercentil se sitúa en *WHO-5 = 44*. En el conjunto 2023–2025 (AUC = 0,8967, equipercentil = 48), el umbral estricto WHO-5 ≤ 28 logra una especificidad del 98,1 % (Tabla 4).

#table-caption("4", "Distribución ponderada del Índice WHO-5 por banda oficial PHQ-8 en España (INE ESdE 2023 y 2025, n = 40.720).")
#block(breakable: false)[
  #table(
    columns: (2.2fr, 0.72fr, 1.38fr, 1.25fr, 0.94fr, 0.94fr),
    inset: (x: 4.2pt, y: 4.2pt),
    stroke: none,
    align: (left, right, center, center, right, right),
    table.header(
      table.hline(stroke: 1.0pt + ink),
      [*Banda oficial PHQ-8 (INE)*], [*n*], [*Media WHO-5 (2023 / 2025)*], [*Mediana (P25–P75)*], [*WHO-5 ≤ 50*], [*WHO-5 ≤ 28*],
      table.hline(stroke: 0.5pt + ink),
    ),
  [*Ninguna (PHQ-8: 0-4)*], [26.837], [82,8 / 79,4], [80 (72–96)], [3,2 %], [0,9 %],
  [*Leve (PHQ-8: 5-9)*], [7.967], [62,6 / 59,0], [60 (48–72)], [25,1 %], [5,3 %],
  [*Moderada (PHQ-8: 10-14)*], [3.309], [51,2 / 44,7], [48 (36–64)], [53,4 %], [18,3 %],
  [*Moderadamente grave (PHQ-8: 15-19)*], [1.759], [41,5 / 32,8], [36 (20–52)], [73,5 %], [37,5 %],
  [*Grave (PHQ-8: 20-24)*], [848], [24,1 / 20,6], [20 (8–32)], [95,7 %], [72,1 %],
    table.hline(stroke: 1.0pt + ink),
  )
]
#table-note[Estimaciones ponderadas mediante `FACTORADULTO` sobre microdatos oficiales del INE España. Las medias se desglosan por ola para transparentar el cambio parcial de modo entre ESdE 2023 y ESdE 2025.]

Por su parte, la regresión cuantílica ponderada con splines naturales sobre ENDES Perú 2025 (n = 28.438, edades de 18 a 85 años, corte transversal) muestra una trayectoria en forma de U a lo largo de la adultez (Figura 1B): el percentil 90 femenino desciende desde 10,7 a los 20 años hasta su mínimo exacto de *7,7 a los 35 años*, y vuelve a ascender progresivamente hacia la adultez mayor (11,1 a los 65 años y 12,3 a los 80 años, con P95 = 18,2). En hombres se observa una trayectoria paralela en un nivel inferior (P90 = 7,0 a los 20 años, mínimo exacto de *3,9 a los 35 años*, y 8,6 a los 80 años).

#bivec-figure(
  "/build/figures_v2/fig05_who5_crosswalk_and_lifespan.png",
  "1",
  "Puente empírico nacional WHO-5 ↔ PHQ-8 sobre ESdE 2023 y 2025 (Panel A) y curvas normativas transversales de ciclo vital 18–85+ en ENDES Perú 2025 (Panel B).",
  note: [Panel A muestra la mediana, rango intercuartílico P25–P75 y media ponderada del WHO-5 en cada banda oficial PHQ-8. Panel B estima los cuantiles ponderados P90 y P95 mediante splines naturales cúbicos.]
)

// ==============================================================================
// PARTE II · EVIDENCIA PSICOMÉTRICA Y METODOLÓGICA (CAPÍTULOS 4 A 7)
// ==============================================================================
#part-opener(
  "PARTE II",
  "Evidencia Psicométrica y Metodológica",
  "Trazabilidad de microdatos oficiales, consistencia interna estratificada, modelos WLSMV, invarianza y DIF ordinal, calibración TRI-MRG, validez externa y seguimiento 3D."
)

= Arquitectura Empírica, Microdatos Oficiales y Deriva 2018–2025

#in-practice[Un baremo único que mezcla encuestas domiciliarias con muestras universitarias distorsiona los percentiles de ambos grupos. Aquí se auditan ocho fuentes independientes por separado y se muestra cómo la prevalencia real cambia entre 2018 y 2025.]

Mezclar encuestas probabilísticas de hogares con muestras universitarias digitales produce un tamaño muestral aparente muy elevado que no describe adecuadamente a ninguna población clínica concreta. Esta edición adopta la estratificación estricta por país, población y modalidad de entrevista, registrando la huella criptográfica (`SHA-256` en `data/raw/manifest_sources.json`) de los 33 archivos primarios descargados de organismos oficiales y repositorios científicos abiertos. En total se analizaron 275.908 protocolos: 264.011 administrados estrictamente en español y 11.897 en población hispana de Estados Unidos entrevistada en inglés (conservados únicamente como contraste lingüístico y nunca combinados en baremos en español).

#table-caption("5", "Inventario de fuentes primarias abiertas analizadas (N total = 275.908 protocolos).")
#table(
  columns: (2.25cm, 1.45cm, 2.38cm, 1.50cm, 1.52cm, 1fr),
  inset: (x: 3.5pt, y: 3.8pt),
  stroke: none,
  align: (left, left, left, left, left, left),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Fuente primaria*], [*País / Años*], [*Modo / Diseño*], [*n analítico*], [*Escalas*], [*Rol analítico principal*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [*INEI ENDES* @inei2026endes], [Perú (2018–2025, 6 olas)], [CAPI domiciliario (`svydesign` PSU)], [191.905 (≥ 15 a); 28.599 (2025 ≥ 18 a)†], [PHQ-9, PHQ-8, `QS702`], [Baremos ponderados, ciclo vital 18–85+, WLSMV, DIF ordinal, TRI-EAP, deriva 2018–2025 y auditoría Ítem 9.],
  [*INE España* @ine2021eese2020 @ine2025esde2023 @ine2026esde2025], [España (2020, 2023, 2025)], [Ponderado nacional #linebreak() (#text(font: font-mono, size: 7.0pt)[FACTORADULTO])], [62.628 válidos (40.720 WHO-5)], [Bandas PHQ-8, Cuadro activo, WHO-5], [Convergencia oficial INE (≤ 0,04 pp), deriva 2020–2025 y tabla puente WHO-5 ↔ PHQ-8 por ola.],
  [*CDC NHIS* @nchs2020nhis @nchs2023nhis @nchs2026nhis2025], [EE. UU. (2019, 2022, 2025)], [CAPI complejo (`WTFA_A` + PSU)], [11.100 hisp. (2.323 español)], [PHQ-8, GAD-7, PHQ-ADS-15], [Baremos ponderados GAD-7/PHQ-8 en español, WLSMV Bifactor-15, TRI-EAP GAD-7 y redes CAPI.],
  [*CDC NHANES* @nchs2024nhanes], [EE. UU. (2013–2023, 4 ciclos)], [CAPI complejo (`WTMEC2YR`)], [4.878 hisp. (1.758 español)], [PHQ-9, PHQ-8, `DPQ100`], [Curva ponderada de discapacidad `DPQ100`, invarianza CAPI transnacional y baremos PHQ-9.],
  [*Cali Adultos* @martinez2024cali], [Colombia (2022)], [Encuesta urbana cara a cara], [1.270], [PHQ-9, GAD-7, PHQ-ADS-16], [Baremos adultos urbanos, AFC/Bifactor-16, redes EBICglasso y contraste frente a CAPI nacional.],
  [*Cali Universitarios* @martinez2022students @martinez2024data], [Colombia (2022)], [Autoinforme digital], [2.992], [PHQ-9, GAD-7, PHQ-ADS-16], [Baremos universitarios, contraste de modo puro CAPI vs. digital, replicabilidad de redes y ajuste `Zh`.],
  [*Medicina México* @lopeztavera2018mxmed], [México (2018)], [Autoinforme digital], [765], [PHQ-9, GAD-7, PHQ-ADS-16], [Replicación en ciencias de la salud, contraste de modo puro, Algoritmo Dual somático y redes puente.],
  [*Clínica YACHAY* @villarrealzegarra2025bipolar], [Perú, Lima (2025)], [Clínica psiquiátrica ambulatoria], [370], [PHQ-9, GAD-7, HCL-32, MDQ], [Prueba empírica de la Trampa Bipolar (depresión bipolar CIE-10 F31 frente a depresión unipolar F32/F33).],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[† En ENDES 2025 adultos (≥ 18 años) existen 28.599 protocolos completos para análisis no ponderados y 28.438 con factor de expansión positivo (`PESO15_AMAS > 0`); los 161 registros sin factor válido se excluyen de las estimaciones ponderadas.]

*Verificación de diccionarios, convergencia oficial y exclusiones:* Antes de estimar modelos psicométricos, se contrastó la exactitud de recodificación y ponderación frente a las cifras oficiales publicadas por el INE de España y el INEI de Perú (Tabla 6), obteniendo divergencias máximas de 0,04 puntos porcentuales. Durante la inspección primaria se comprobó que el depósito de Honduras en Zenodo (`10.5281/zenodo.24543189`) permanece bajo acceso restringido (HTTP 403), por lo que quedó fuera de esta edición. Asimismo, la lectura directa de los libros de códigos oficiales evitó tres errores habituales en análisis secundarios: en `CSALUD01` (ENDES Perú) las variables `QS700A–QS700I` no siguen la numeración estándar `PHQ1–PHQ9` (`QS700I` corresponde al Ítem 6 de culpa, `QS700F` al Ítem 7 de concentración, `QS700G` al Ítem 8 psicomotor y `QS700H` al Ítem 9 de ideación); la interferencia funcional `QS702` se codifica en sentido inverso (1 = Mucho, 2 = Poco, 3 = Nada); y los microdatos públicos del INE España (`EESE 2020`, `ESdE 2023`, `ESdE 2025`) publican únicamente variables derivadas por secreto estadístico, por lo que los modelos factoriales de ítems se restringen a las fuentes con reactivos individuales.

#table-caption("6", "Convergencia entre las estimaciones ponderadas calculadas en esta edición y las cifras oficiales publicadas (tolerancia ≤ 0,50 pp).")
#block(breakable: false)[
  #table(
    columns: (2.2fr, 0.78fr, 0.78fr, 0.78fr, 0.72fr),
    inset: (x: 4.5pt, y: 4.0pt),
    stroke: none,
    align: (left, right, right, right, right),
    table.header(
      table.hline(stroke: 1.0pt + ink),
      [*Operación estadística oficial*], [*n válido*], [*Oficial*], [*Calculado*], [*Diferencia*],
      table.hline(stroke: 0.5pt + ink),
    ),
  [España INE ESdE 2023 (cuadro activo, ≥ 15 años)], [20.333], [14,60 %], [14,62 %], [+0,02 pp],
  [España INE ESdE 2025 (cuadro activo, ≥ 15 años)], [20.387], [16,20 %], [16,24 %], [+0,04 pp],
  [España INE EESE 2020 (cuadro activo, ≥ 15 años)], [21.908], [5,40 %], [5,36 %], [-0,04 pp],
  [Perú INEI ENDES 2018 (PHQ-9 ≥ 10, ≥ 15 años)], [34.291], [6,20 %], [6,22 %], [+0,02 pp],
    table.hline(stroke: 1.0pt + ink),
  )
]
#table-note[Diferencias expresadas en puntos porcentuales (pp) respecto a las notas técnicas oficiales del INE España (`EESE 2020`, `ESdE 2023`, `ESdE 2025`) y del INEI Perú (`ENDES 2018`).]

#bivec-figure(
  "/build/figures_v2/fig01_stratified_drift_and_distributions.png",
  "2",
  "Deriva temporal ponderada (2018–2025) en Perú, España y Estados Unidos (Panel A) y distribución estratificada por modo y cohorte en el PHQ-9 (Panel B).",
  note: [En ESdE 2025 el INE advierte cambio parcial de modalidad respecto a 2023. En el Panel B se diferencia encuesta domiciliaria nacional CAPI, encuesta urbana cara a cara (Cali 2022) y autoinforme digital universitario.]
)

La Figura 2 muestra dos hechos determinantes para el uso clínico. En el Panel A, las prevalencias nacionales oscilan con el ciclo epidemiológico: en Perú (ENDES ≥ 18 años), el PHQ-9 ≥ 10 pasó de 6,40 % en 2018 a 8,03 % en 2024 y descendió a 6,91 % en 2025; en España los cuadros depresivos activos pasaron de 5,36 % (2020) a 14,62 % (2023) y 16,24 % (2025, con cambio parcial de modo reportado por el INE); y en hispanos de Estados Unidos (NHIS) el PHQ-8 ≥ 10 se ubicó en 6,34 % (2019), 6,96 % (2022) y 5,22 % (2025). En el Panel B se observa la distancia sostenida entre entrevistas domiciliarias CAPI (M = 2,60 en Perú y 3,07 en NHANES español), encuesta urbana cara a cara (M = 5,86 en Cali 2022) y autoinforme digital universitario (M = 7,14 en México Medicina y 8,98 en universitarios de Colombia).

= Fiabilidad, Estructura Factorial WLSMV, Invarianza y DIF Ordinal

== Consistencia interna por estrato homogéneo

#in-practice[Las cinco escalas mantienen alta precisión interna en todos los países y formatos (α = 0,81 a 0,93; ω ordinal = 0,87 a 0,97). La suma combinada PHQ-ADS ofrece el menor error de medida para monitorear malestar global.]

Estimar consistencia interna sobre muestras heterogéneas mezcladas introduce varianza entre grupos que eleva artificialmente los coeficientes por encima del valor real de cada subpoblación. La Tabla 7 presenta los coeficientes calculados estrictamente dentro de cada estrato homogéneo (alfa de Cronbach con intervalo de confianza bootstrap al 95 % sobre 2.000 réplicas, omega lineal y versiones ordinales policóricas) junto con una síntesis metaanalítica de efectos aleatorios REML mediante la transformación de #cite(<bonett2002alpha>, form: "prose").

#table-caption("7", "Consistencia interna por estrato homogéneo (α bootstrap 2.000, ω lineal, α ordinal y ω ordinal) y síntesis REML intragrupo.")
#[
#show table: set text(font: font-sans, size: 7.45pt, number-width: "tabular", hyphenate: false)
#table(
  columns: (1.36cm, 1.44fr, 1.28cm, 3.06cm, 0.78cm, 0.78cm, 0.78cm),
  inset: (x: 2.8pt, y: 3.4pt),
  stroke: none,
  align: (left, left, right, center, center, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Escala*], [*Estrato homogéneo*], [*n / I²*], [*α (IC 95~%)*], [*ω*], [*α ord.*], [*ω ord.*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [*PHQ-9*], [Perú Nacional (ENDES 2025, CAPI)], [28.599], [0,876 (0,872–0,880)], [0,878], [0,942], [0,942],
  [*PHQ-9*], [Perú Nacional (ENDES 2024, CAPI)†], [29.591], [0,875 (0,871–0,878)], [0,877], [0,939], [0,940],
  [*PHQ-9*], [EE. UU. Español estricto (NHANES, CAPI)], [1.758], [0,854 (0,838–0,868)], [0,860], [0,932], [0,932],
  [*PHQ-9*], [Colombia Adultos (Cali 2022, cara a cara)], [1.270], [0,882 (0,868–0,893)], [0,886], [0,930], [0,930],
  [*PHQ-9*], [Colombia Universitarios (Autoinf. digital)], [2.992], [0,877 (0,869–0,884)], [0,878], [0,910], [0,911],
  [*PHQ-9*], [México Medicina (Autoinf. digital)], [765], [0,810 (0,785–0,833)], [0,814], [0,865], [0,866],
  table.cell(fill: rgb("#F8F9FA"))[*PHQ-9*], table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = 5, rango 0,810–0,882)*], table.cell(fill: rgb("#F8F9FA"))[I² = 98~%], table.cell(fill: rgb("#F8F9FA"))[*0,862* (0,838–0,883)], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[*0,920*],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [*PHQ-8*], [Perú Nacional (ENDES 2025, CAPI)], [28.599], [0,874 (0,870–0,878)], [0,875], [0,938], [0,938],
  [*PHQ-8*], [EE. UU. Español estricto (NHIS, CAPI)], [2.323], [0,862 (0,843–0,879)], [0,870], [0,945], [0,945],
  [*PHQ-8*], [EE. UU. Español estricto (NHANES, CAPI)], [1.758], [0,857 (0,841–0,871)], [0,861], [0,926], [0,927],
  [*PHQ-8*], [Colombia Adultos (Cali 2022, cara a cara)], [1.270], [0,878 (0,863–0,890)], [0,882], [0,923], [0,924],
  [*PHQ-8*], [Colombia Universitarios (Autoinf. digital)], [2.992], [0,868 (0,860–0,876)], [0,870], [0,899], [0,900],
  [*PHQ-8*], [México Medicina (Autoinf. digital)], [765], [0,810 (0,783–0,833)], [0,812], [0,852], [0,853],
  table.cell(fill: rgb("#F8F9FA"))[*PHQ-8*], table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = 6, rango 0,810–0,878)*], table.cell(fill: rgb("#F8F9FA"))[I² = 97~%], table.cell(fill: rgb("#F8F9FA"))[*0,860* (0,842–0,876)], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[*0,919*],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [*GAD-7*], [EE. UU. Español estricto (NHIS, CAPI)], [2.323], [0,892 (0,873–0,908)], [0,894], [0,952], [0,952],
  [*GAD-7*], [EE. UU. Hispanos extendido (NHIS)†], [11.100], [0,902 (0,896–0,907)], [0,902], [0,953], [0,954],
  [*GAD-7*], [Colombia Adultos (Cali 2022, cara a cara)], [1.270], [0,890 (0,879–0,901)], [0,891], [0,927], [0,928],
  [*GAD-7*], [Colombia Universitarios (Autoinf. digital)], [2.992], [0,867 (0,859–0,875)], [0,870], [0,898], [0,899],
  [*GAD-7*], [México Medicina (Autoinf. digital)], [765], [0,886 (0,871–0,899)], [0,885], [0,913], [0,915],
  table.cell(fill: rgb("#F8F9FA"))[*GAD-7*], table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = 4, rango 0,867–0,892)*], table.cell(fill: rgb("#F8F9FA"))[I² = 87~%], table.cell(fill: rgb("#F8F9FA"))[*0,884* (0,872–0,895)], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[*0,927*],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [*PHQ-ADS-16*], [Colombia Adultos (Cali 2022, cara a cara)], [1.270], [0,931 (0,924–0,937)], [0,933], [0,957], [0,957],
  [*PHQ-ADS-16*], [Colombia Universitarios (Autoinf. digital)], [2.992], [0,921 (0,917–0,925)], [0,922], [0,941], [0,942],
  [*PHQ-ADS-16*], [México Medicina (Autoinf. digital)], [765], [0,902 (0,890–0,913)], [0,899], [0,928], [0,929],
  table.cell(fill: rgb("#F8F9FA"))[*PHQ-ADS-16*], table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = 3, rango 0,902–0,931)*], table.cell(fill: rgb("#F8F9FA"))[I² = 95~%], table.cell(fill: rgb("#F8F9FA"))[*0,919* (0,902–0,934)], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[*0,944*],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [*PHQ-ADS-15*], [EE. UU. Español estricto (NHIS, CAPI)], [2.323], [0,928 (0,916–0,937)], [0,931], [0,970], [0,971],
  [*PHQ-ADS-15*], [Colombia Adultos (Cali 2022, cara a cara)], [1.270], [0,930 (0,923–0,936)], [0,932], [0,955], [0,955],
  [*PHQ-ADS-15*], [Colombia Universitarios (Autoinf. digital)], [2.992], [0,918 (0,913–0,923)], [0,920], [0,938], [0,938],
  [*PHQ-ADS-15*], [México Medicina (Autoinf. digital)], [765], [0,903 (0,891–0,914)], [0,901], [0,925], [0,926],
  table.cell(fill: rgb("#F8F9FA"))[*PHQ-ADS-15*], table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = 4, rango 0,903–0,930)*], table.cell(fill: rgb("#F8F9FA"))[I² = 94~%], table.cell(fill: rgb("#F8F9FA"))[*0,921* (0,909–0,931)], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[N/A], table.cell(fill: rgb("#F8F9FA"))[*0,951*],
  table.hline(stroke: 1.0pt + ink),
)
]
#table-note[Los estratos marcados con daga (†) se presentan como contraste longitudinal (ENDES 2024) o lingüístico extendido (NHIS Hispanos inglés + español) y no ingresan en la síntesis REML primaria (k = 5 en PHQ-9, k = 4 en GAD-7) para evitar doble conteo. La columna α (IC 95 %) muestra el IC bootstrap por estrato y el IC 95 % REML en cada fila de síntesis.]

Los coeficientes son consistentes a través de contextos culturales y modalidades: el PHQ-9 oscila entre α = 0,810 (México Medicina) y 0,882 (Cali Adultos 2022), con omega ordinal de 0,866 a 0,942. El GAD-7 resulta todavía más estable (α = 0,867 a 0,902; ω ordinal = 0,899 a 0,954). Al integrar ambas escalas en el PHQ-ADS-16 o PHQ-ADS-15, la consistencia interna supera 0,90 en todos los estratos (ω ordinal = 0,926 a 0,971).

== Estructura factorial categórica WLSMV, modelos rivales PHQ-ADS (Bifactor S-1) y Multiverso

#in-practice[Tanto PHQ-9 como GAD-7 miden una dimensión clara en sus puntuaciones totales. Cuando se aplican juntos, el modelo Bifactor (S-1) respalda reportar el puntaje total PHQ-ADS (distrés global) junto con ambas subescalas por separado.]

Debido a que los ítems 0–3 son ordinales con marcada asimetría positiva e inflación de ceros, todos los análisis factoriales confirmatorios se estimaron con `WLSMV` sobre matrices policóricas (`lavaan`, `ordered = TRUE`, `std.lv = TRUE`), aplicando ponderación muestral normalizada en las encuestas nacionales. Todos los modelos convergieron sin soluciones impropias (Tabla 8).

#table-caption("8", "Ajuste factorial confirmativo unidimensional (WLSMV ordinal) de PHQ-9 y GAD-7 por estrato.")
#table(
  columns: (2.3fr, 0.75fr, 0.65fr, 0.65fr, 1.55fr, 0.65fr, 0.65fr),
  inset: (x: 3.8pt, y: 3.8pt),
  stroke: none,
  align: (left, right, center, center, center, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Escala y estrato*], [*n*], [*CFI*], [*TLI*], [*RMSEA (IC 90 %)*], [*SRMR*], [*Heywood*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [PHQ-9 (1F) Perú ENDES 2025 (pond.)], [28.438], [0,981], [0,975], [0,039 (0,037–0,041)], [0,048], [No],
  [PHQ-9 (1F) EE. UU. NHANES Esp. (pond.)], [1.758], [0,985], [0,980], [0,051 (0,043–0,059)], [0,046], [No],
  [PHQ-9 (1F) Cali Adultos 2022 (cara a cara)], [1.270], [0,987], [0,982], [0,063 (0,054–0,073)], [0,036], [No],
  [PHQ-9 (1F) Colombia Universitarios (digital)], [2.992], [0,971], [0,962], [0,091 (0,085–0,097)], [0,046], [No],
  [PHQ-9 (1F) México Medicina (digital)], [765], [0,942], [0,922], [0,093 (0,081–0,105)], [0,068], [No],
  [GAD-7 (1F) EE. UU. NHIS Esp. (pond.)], [2.323], [0,996], [0,995], [0,032 (0,022–0,042)], [0,020], [No],
  [GAD-7 (1F) Cali Adultos 2022 (cara a cara)], [1.270], [0,989], [0,983], [0,085 (0,072–0,097)], [0,032], [No],
  [GAD-7 (1F) Colombia Universitarios (digital)], [2.992], [0,992], [0,988], [0,066 (0,058–0,074)], [0,026], [No],
  [GAD-7 (1F) México Medicina (digital)], [765], [0,990], [0,986], [0,098 (0,082–0,114)], [0,040], [No],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Estimación `WLSMV` con parametrización estandarizada sobre ítems ordinales 0–3. En encuestas nacionales (ENDES, NHANES, NHIS) se incorporaron pesos muestrales normalizados.]

Para comprobar si el puntaje combinado *PHQ-ADS* se sostiene psicométricamente frente a puntuar depresión y ansiedad solo por separado, se contrastaron cuatro modelos rivales `WLSMV` en cuatro estratos: unifactorial (1F), dos factores correlacionados (2F), Bifactor simétrico ortogonal y *Bifactor (S-1)* @eid2017bifactor (tomando depresión como dominio de referencia del factor general G y especificando un factor residual de ansiedad `S_ANX`), junto con los índices bifactoriales de #cite(<rodriguez2016bifactor>, form: "prose") (Tabla 9).

#table-caption("9", "Modelos rivales WLSMV (1F, 2F, Bifactor Simétrico y Bifactor S-1) e índices bifactoriales para PHQ-ADS.")
#table(
  columns: (2.45fr, 0.62fr, 0.66fr, 0.62fr, 0.62fr, 0.62fr, 0.62fr, 1.02fr),
  inset: (x: 3.4pt, y: 3.4pt),
  stroke: none,
  align: (left, center, center, center, center, center, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Estrato y modelo WLSMV*], [*CFI*], [*RMSEA*], [*SRMR*], [*ω#sub[H]*], [*ECV*], [*H (G)*], [*ω#sub[HS] D / A*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [Cali Adultos 2022 (PHQ-ADS-16) · 1F], [0,967], [0,078], [0,047], [N/A], [N/A], [N/A], [N/A],
  [Cali Adultos 2022 (PHQ-ADS-16) · 2F (r = 0,89)], [0,984], [0,054], [0,034], [N/A], [N/A], [N/A], [N/A],
  [Cali Adultos 2022 (PHQ-ADS-16) · Bifactor Sim.], [0,991], [0,044], [0,026], [0,896], [0,855], [0,957], [0,19 / 0,03],
  table.cell(fill: rgb("#F8F9FA"))[*Cali Adultos 2022 (PHQ-ADS-16) · Bifactor (S-1)*], table.cell(fill: rgb("#F8F9FA"))[*0,987*], table.cell(fill: rgb("#F8F9FA"))[*0,051*], table.cell(fill: rgb("#F8F9FA"))[*0,031*], table.cell(fill: rgb("#F8F9FA"))[*0,922*], table.cell(fill: rgb("#F8F9FA"))[0,904], table.cell(fill: rgb("#F8F9FA"))[0,959], table.cell(fill: rgb("#F8F9FA"))[Ref. / 0,18],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [Cali Univ. (PHQ-ADS-16) · 1F], [0,942], [0,096], [0,055], [N/A], [N/A], [N/A], [N/A],
  [Cali Univ. (PHQ-ADS-16) · 2F (r = 0,85)], [0,971], [0,068], [0,040], [N/A], [N/A], [N/A], [N/A],
  [Cali Univ. (PHQ-ADS-16) · Bifactor Sim.†], [0,981], [0,060], [0,031], [0,895], [0,835], [0,943], [0,01 / 0,24],
  table.cell(fill: rgb("#F8F9FA"))[*Cali Univ. (PHQ-ADS-16) · Bifactor (S-1)*], table.cell(fill: rgb("#F8F9FA"))[*0,974*], table.cell(fill: rgb("#F8F9FA"))[*0,067*], table.cell(fill: rgb("#F8F9FA"))[*0,037*], table.cell(fill: rgb("#F8F9FA"))[*0,894*], table.cell(fill: rgb("#F8F9FA"))[0,872], table.cell(fill: rgb("#F8F9FA"))[0,943], table.cell(fill: rgb("#F8F9FA"))[Ref. / 0,24],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [México Med. (PHQ-ADS-16) · 1F], [0,941], [0,099], [0,076], [N/A], [N/A], [N/A], [N/A],
  [México Med. (PHQ-ADS-16) · 2F (r = 0,80)], [0,967], [0,074], [0,059], [N/A], [N/A], [N/A], [N/A],
  [México Med. (PHQ-ADS-16) · Bifactor Sim.†], [0,984], [0,057], [0,041], [0,868], [0,761], [0,925], [0,00 / 0,29],
  table.cell(fill: rgb("#F8F9FA"))[*México Med. (PHQ-ADS-16) · Bifactor (S-1)*], table.cell(fill: rgb("#F8F9FA"))[*0,974*], table.cell(fill: rgb("#F8F9FA"))[*0,068*], table.cell(fill: rgb("#F8F9FA"))[*0,053*], table.cell(fill: rgb("#F8F9FA"))[*0,864*], table.cell(fill: rgb("#F8F9FA"))[0,817], table.cell(fill: rgb("#F8F9FA"))[0,925], table.cell(fill: rgb("#F8F9FA"))[Ref. / 0,29],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [EE. UU. NHIS Esp. (PHQ-ADS-15) · 1F], [0,987], [0,036], [0,035], [N/A], [N/A], [N/A], [N/A],
  [EE. UU. NHIS Esp. (PHQ-ADS-15) · 2F (r = 0,93)], [0,993], [0,026], [0,029], [N/A], [N/A], [N/A], [N/A],
  [EE. UU. NHIS Esp. (PHQ-ADS-15) · Bifactor Sim.†], [0,995], [0,023], [0,023], [0,944], [0,912], [0,970], [0,00 / 0,12],
  table.cell(fill: rgb("#F8F9FA"))[*EE. UU. NHIS Esp. (PHQ-ADS-15) · Bifactor (S-1)*], table.cell(fill: rgb("#F8F9FA"))[*0,994*], table.cell(fill: rgb("#F8F9FA"))[*0,027*], table.cell(fill: rgb("#F8F9FA"))[*0,028*], table.cell(fill: rgb("#F8F9FA"))[*0,944*], table.cell(fill: rgb("#F8F9FA"))[0,935], table.cell(fill: rgb("#F8F9FA"))[0,970], table.cell(fill: rgb("#F8F9FA"))[Ref. / 0,12],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[† Los modelos Bifactor Simétricos marcados con daga presentaron factor específico depresivo bipolar (`bipolar_s_dep = TRUE`, con cargas residuales negativas entre -0,16 y -0,34 en PHQ2, PHQ6 y PHQ9), anomalía descrita por Eid et al. (2017) que el modelo asimétrico *Bifactor (S-1)* corrige por completo (CFI = 0,974–0,994, ω#sub[H] = 0,864–0,944, ECV = 0,817–0,935).]

En tres de los cuatro estratos, el Bifactor simétrico sufre colapso del factor específico depresivo (ω#sub[HS] = 0,002–0,005), mientras que el modelo *Bifactor (S-1)* resuelve la identificación anómala manteniendo ajuste sobresaliente (CFI = 0,974–0,994, RMSEA = 0,027–0,068, SRMR = 0,028–0,053), con un factor general dominante que explica del 81,7 % al 93,5 % de la varianza común (ω#sub[H] = 0,864–0,944) y varianza específica residual coherente en ansiedad (ω#sub[HS] = 0,12–0,29).

*Sensibilidad Multiverso:* En ENDES Perú 2025 (n = 28.438), el PHQ-9 bajo `WLSMV` ponderado obtiene CFI = 0,9813, RMSEA = 0,0391 y SRMR = 0,0483. Sin ponderación, el `CFI` se mantiene en 0,9790 (SRMR = 0,0469), pero el `RMSEA` sube a 0,0726 (reflejando que los pesos muestrales en `lavaan` sin corrección PSU atenúan la escala del `RMSEA`, limitación detallada en §7.5). En contraste, tratar los ítems ordinales como continuos con `MLR` reduce el `CFI` a 0,9278 (RMSEA = 0,0527). En Cali Adultos 2022 (PHQ-ADS-16), `WLSMV` (CFI = 0,9909, RMSEA = 0,0444) también supera al equivalente continuo `MLR` (CFI = 0,9755, RMSEA = 0,0375).

== Invarianza categórica (Svetina et al., 2020), modo puro 1:1, alineación `d_MACS` y DIF ordinal

#in-practice[PHQ-9 y GAD-7 miden de manera equivalente en mujeres y hombres. Sin embargo, al comparar encuestas domiciliarias CAPI con autoinforme digital aparecen diferencias prácticas en ítems específicos, lo que respalda mantener baremos separados por modalidad.]

La equivalencia de medida entre sexos, contextos de encuesta, modos de administración y jurisdicciones se verificó siguiendo la secuencia categórica en parametrización theta (`Configural → Umbrales → Umbrales + Cargas`) @svetina2020invariance @chen2007invariance, incorporando submuestreo balanceado 1:1 ante grupos desiguales @yoon2018unbalanced. Dado que la muestra comunitaria de Cali 2022 se recogió mediante encuesta urbana cara a cara @martinez2024cali, la Tabla 10 separa explícitamente el contraste de *contexto de encuesta* (CAPI nacional frente a encuesta urbana cara a cara) del contraste de *modo puro 1:1* (CAPI nacional frente a autoinforme digital de universitarios de Colombia y México). El impacto práctico por ítem se estimó con alineación factorial @asparouhov2014alignment y `d_MACS` @nye2011dmacs en todos los pares de grupos.

#table-caption("10", [Invarianza categórica WLSMV no ponderada (Svetina et al., 2020), sensibilidad 1:1, modo puro CAPI vs. digital, alineación y d#sub[MACS].])
#table(
  columns: (2.60fr, 0.60fr, 0.60fr, 0.72fr, 0.65fr, 0.62fr, 0.68fr, 0.66fr),
  inset: (x: 3.2pt, y: 3.5pt),
  stroke: none,
  align: (left, center, center, center, center, center, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Contraste de invarianza*], [*CFI Conf.*], [*CFI Esc.*], [*ΔCFI*], [*RMSEA Esc.*], [*R² Int.*], [*Max d#sub[MACS]*], [*ETS (pts)*],
    table.hline(stroke: 0.5pt + ink),
  ),
  table.cell()[PHQ-9 · Sexo (ENDES Perú 2025, CAPI)], table.cell()[0,978], table.cell()[0,979], table.cell()[+0,0008], table.cell()[0,062], table.cell()[0,998], table.cell()[*0,164*], table.cell()[0,00],
  table.cell()[PHQ-9 · Sexo (Cali Adultos 2022, cara a cara)], table.cell()[0,987], table.cell()[0,988], table.cell()[+0,0010], table.cell()[0,052], table.cell()[0,996], table.cell()[*0,165*], table.cell()[+0,12],
  table.cell()[GAD-7 · Sexo (Cali Adultos 2022, cara a cara)], table.cell()[0,988], table.cell()[0,988], table.cell()[+0,0007], table.cell()[0,070], table.cell()[0,998], table.cell()[*0,174*], table.cell()[-0,12],
  table.cell()[GAD-7 · Sexo (EE. UU. NHIS Esp., CAPI)], table.cell()[0,996], table.cell()[0,997], table.cell()[+0,0005], table.cell()[0,031], table.cell()[0,998], table.cell()[*0,075*], table.cell()[-0,03],
  table.cell(fill: rgb("#F8F9FA"), )[PHQ-9 · Contexto (CAPI Perú vs. Cali 2022 cara a cara)], table.cell(fill: rgb("#F8F9FA"), )[0,979], table.cell(fill: rgb("#F8F9FA"), )[0,978], table.cell(fill: rgb("#F8F9FA"), )[-0,0008], table.cell(fill: rgb("#F8F9FA"), )[0,065], table.cell(fill: rgb("#F8F9FA"), )[0,977], table.cell(fill: rgb("#F8F9FA"), )[*0,370*], table.cell(fill: rgb("#F8F9FA"), )[+0,22],
  table.cell(fill: rgb("#F8F9FA"), )[PHQ-9 · Contexto Balanceado 1:1 (n = 1.270 vs. 1.270)], table.cell(fill: rgb("#F8F9FA"), )[0,986], table.cell(fill: rgb("#F8F9FA"), )[0,982], table.cell(fill: rgb("#F8F9FA"), )[-0,0033], table.cell(fill: rgb("#F8F9FA"), )[0,064], table.cell(fill: rgb("#F8F9FA"), )[0,976], table.cell(fill: rgb("#F8F9FA"), )[*0,385*], table.cell(fill: rgb("#F8F9FA"), )[+0,19],
  table.cell(fill: rgb("#F8F9FA"), )[PHQ-9 · Modo Puro 1:1 (CAPI Perú vs. Digital CO/MX)], table.cell(fill: rgb("#F8F9FA"), )[0,975], table.cell(fill: rgb("#F8F9FA"), )[0,974], table.cell(fill: rgb("#F8F9FA"), )[-0,0011], table.cell(fill: rgb("#F8F9FA"), )[0,074], table.cell(fill: rgb("#F8F9FA"), )[0,977], table.cell(fill: rgb("#F8F9FA"), )[*0,480*], table.cell(fill: rgb("#F8F9FA"), )[-0,29],
  table.cell()[GAD-7 · Contexto (CAPI NHIS vs. Cali 2022 cara a cara)], table.cell()[0,993], table.cell()[0,986], table.cell()[-0,0064], table.cell()[0,067], table.cell()[0,991], table.cell()[*0,177*], table.cell()[-0,23],
  table.cell(fill: rgb("#F8F9FA"), )[GAD-7 · Modo Puro 1:1 (CAPI NHIS vs. Digital CO/MX)], table.cell(fill: rgb("#F8F9FA"), )[0,992], table.cell(fill: rgb("#F8F9FA"), )[0,991], table.cell(fill: rgb("#F8F9FA"), )[-0,0013], table.cell(fill: rgb("#F8F9FA"), )[0,054], table.cell(fill: rgb("#F8F9FA"), )[0,998], table.cell(fill: rgb("#F8F9FA"), )[*0,195*], table.cell(fill: rgb("#F8F9FA"), )[+0,17],
  table.cell(fill: rgb("#F8F9FA"), )[PHQ-9 · Cohortes LatAm (3 pares, incl. MX)], table.cell(fill: rgb("#F8F9FA"), )[0,975], table.cell(fill: rgb("#F8F9FA"), )[0,974], table.cell(fill: rgb("#F8F9FA"), )[-0,0005], table.cell(fill: rgb("#F8F9FA"), )[0,071], table.cell(fill: rgb("#F8F9FA"), )[0,995], table.cell(fill: rgb("#F8F9FA"), )[*0,465*], table.cell(fill: rgb("#F8F9FA"), )[-0,22],
  table.cell(fill: rgb("#F8F9FA"), )[GAD-7 · Cohortes LatAm (3 pares, incl. MX)], table.cell(fill: rgb("#F8F9FA"), )[0,991], table.cell(fill: rgb("#F8F9FA"), )[0,987], table.cell(fill: rgb("#F8F9FA"), )[-0,0033], table.cell(fill: rgb("#F8F9FA"), )[0,070], table.cell(fill: rgb("#F8F9FA"), )[0,991], table.cell(fill: rgb("#F8F9FA"), )[*0,441*], table.cell(fill: rgb("#F8F9FA"), )[-0,57],
  table.cell(fill: rgb("#F8F9FA"), )[PHQ-9 · Jurisdicción CAPI (Perú vs. EE. UU.)], table.cell(fill: rgb("#F8F9FA"), )[0,981], table.cell(fill: rgb("#F8F9FA"), )[0,981], table.cell(fill: rgb("#F8F9FA"), )[+0,0008], table.cell(fill: rgb("#F8F9FA"), )[0,061], table.cell(fill: rgb("#F8F9FA"), )[0,979], table.cell(fill: rgb("#F8F9FA"), )[*0,341*], table.cell(fill: rgb("#F8F9FA"), )[+0,23],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Modelos multigrupo WLSMV no ponderados. En contrastes de tres grupos, `Max d_MACS` y `ETS` (sesgo esperado en puntuación total) corresponden al peor par entre los tres pares posibles bajo aproximación lineal `MLR` alineada @nye2011dmacs @asparouhov2014alignment.]

Todos los contrastes por sexo superan holgadamente la invarianza escalar (|ΔCFI| ≤ 0,001, R² interceptos ≥ 0,996, `Max d_MACS ≤ 0,174`), coincidiendo con estudios latinoamericanos recientes @villarrealzegarra2019peru @caldichoury2025latamphq9 @lopez2025latamgad7. En contraste, al balancear 1:1 el tamaño muestral entre CAPI nacional de Perú y encuesta urbana de Cali 2022 (n = 1.270 por grupo), la caída de ajuste pasa de ΔCFI = -0,0008 a -0,0033 con `Max d_MACS = 0,385`. Más aún, en el contraste de *modo puro 1:1* entre entrevista CAPI y autoinforme digital (n = 3.757 por grupo en PHQ-9; n = 2.323 en GAD-7), el PHQ-9 registra ΔCFI = -0,0011 y `Max d_MACS = 0,480` (sesgo esperado -0,29 pts), mientras que el GAD-7 muestra mayor estabilidad (ΔCFI = -0,0013, `Max d_MACS = 0,195`). Entre cohortes latinoamericanas surgen diferencias focalizadas al contrastar medicina de México frente a Colombia (`Max d_MACS = 0,465` en PHQ-9 y 0,441 en GAD-7).

*Auditoría DIF ordinal en ENDES Perú 2025 (n = 28.599):* Mediante regresión logística ordinal de momios proporcionales (`MASS::polr` sobre las cuatro categorías intactas 0–3) condicional al puntaje restante, se evaluó el cambio de R² de #cite(<nagelkerke1991r2>, form: "prose") con los umbrales de #cite(<jodoin2001dif>, form: "prose") (ΔR² \< 0,035 despreciable; 0,035–0,070 moderado; \> 0,070 grande; Tabla 11).

#table-caption("11", "Auditoría DIF ordinal (MASS::polr, categorías 0–3) en ENDES Perú 2025 (n = 28.599): OR uniforme y ΔR² total.")
#table(
  columns: (1.85fr, 1.35fr, 1.20fr, 1.25fr, 0.85fr),
  inset: (x: 3.8pt, y: 3.8pt),
  stroke: none,
  align: (left, center, center, center, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Ítem PHQ-9*], [*Sin nivel/Prim. vs. Sec./Sup.*], [*Rural vs. Urbano*], [*Edad ≥ 60 vs. 18–59*], [*Clase DIF*],
    table.hline(stroke: 0.5pt + ink),
  ),
  table.cell()[*PHQ1 Anhedonia*], table.cell()[0,77 (0,0030)], table.cell()[0,76 (0,0027)], table.cell()[0,88 (0,0020)], table.cell()[Despreciable],
  table.cell()[*PHQ2 Ánimo deprimido*], table.cell()[1,40 (0,0029)], table.cell()[1,14 (0,0006)], table.cell()[1,47 (0,0040)], table.cell()[Despreciable],
  table.cell()[*PHQ3 Sueño*], table.cell()[0,96 (0,0005)], table.cell()[0,90 (0,0003)], table.cell()[1,21 (0,0025)], table.cell()[Despreciable],
  table.cell()[*PHQ4 Fatiga*], table.cell()[1,08 (0,0004)], table.cell()[1,06 (0,0001)], table.cell()[1,08 (0,0008)], table.cell()[Despreciable],
  table.cell()[*PHQ5 Apetito*], table.cell()[0,91 (0,0014)], table.cell()[0,98 (0,0002)], table.cell()[0,73 (0,0043)], table.cell()[Despreciable],
  table.cell()[*PHQ6 Culpa*], table.cell()[1,27 (0,0027)], table.cell()[1,07 (0,0004)], table.cell()[1,15 (0,0023)], table.cell()[Despreciable],
  table.cell()[*PHQ7 Concentración*], table.cell()[1,11 (0,0004)], table.cell()[1,19 (0,0009)], table.cell()[0,90 (0,0018)], table.cell()[Despreciable],
  table.cell(fill: rgb("#F8F9FA"), )[*PHQ8 Psicomotor (38 pal.)*], table.cell(fill: rgb("#F8F9FA"), )[1,27 (0,0017)], table.cell(fill: rgb("#F8F9FA"), )[1,26 (0,0013)], table.cell(fill: rgb("#F8F9FA"), )[1,40 (0,0026)], table.cell(fill: rgb("#F8F9FA"), )[Despreciable],
  table.cell(fill: rgb("#F8F9FA"), )[*PHQ9 Ideación muerte*], table.cell(fill: rgb("#F8F9FA"), )[2,66 (0,0210)], table.cell(fill: rgb("#F8F9FA"), )[1,85 (0,0090)], table.cell(fill: rgb("#F8F9FA"), )[2,80 (0,0213)], table.cell(fill: rgb("#F8F9FA"), )[Despreciable],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Cada celda reporta razón de momios uniforme (`OR`) condicional al puntaje restante y cambio total de pseudo-R² de Nagelkerke (`ΔR²`) entre paréntesis.]

En los 27 contrastes ordinales, el efecto global del DIF es psicométricamente despreciable (ΔR² \< 0,035), incluso en el extenso Ítem 8 psicomotor de 38 palabras (ΔR² = 0,0013 a 0,0026). No obstante, las razones de momios revelan un matiz relevante en el *Ítem 9*: a igual carga en los otros ocho síntomas, los adultos mayores de 60 años (OR = 2,80) y las personas con escolaridad básica o sin nivel (OR = 2,66) endosan el Ítem 9 con más del doble de frecuencia relativa, lo cual suele reflejar ideación pasiva de fin de vida en población geriátrica o rural y amerita entrevista aclaratoria respetuosa sin omitir nunca el reactivo.

= Calibración TRI-MRG, Redes de Comorbilidad, Validez Externa y Seguridad

== Modelo de Respuesta Graduada (Samejima), CSEM y Ajuste de Personas

#in-practice[PHQ-9 y GAD-7 alcanzan su máxima precisión justo en la zona donde se toman decisiones terapéuticas (puntuaciones entre 10 y 20), mientras que cerca de 0 tienen el triple de incertidumbre por efecto suelo.]

La Teoría Clásica de los Tests supone un único error de medida constante en toda la escala, supuesto inexacto en medidas clínicas con fuerte efecto suelo. Mediante el Modelo de Respuesta Graduada @samejima1969grm ajustado con `mirt` dentro de estratos homogéneos, se obtuvieron las curvas de información de Fisher y el Error Estándar Condicional de Medida (CSEM = SE(θ)) para cada puntuación directa (Figura 3).

En el PHQ-9 (ENDES Perú 2025, n calibración = 12.000 de 28.599), la información alcanza su máximo en I = 21,09 en θ = 1,80 (puntuación esperada 14,3), manteniendo fiabilidad ρ ≥ 0,80 en θ ∈ [-0,05; 3,25]. En el GAD-7 (NHIS Español, n = 2.323), el pico se ubica en I = 23,57 en θ = 2,00 (puntuación esperada 12,0). Mientras que en el puntaje 0 el error estándar es de 0,67 a 0,73, en la ventana clínica 10–20 desciende a 0,22, lo que sustenta el seguimiento individualizado `Z_RCI` del Capítulo 7.

*Ajuste de personas (`Zh`) en perfiles no extremos:* Para evitar que el gran volumen de respuestas todo-cero diluya el denominador, el índice `Zh` @drasgow1985lz se reporta estrictamente sobre *patrones no extremos* (0 \< puntaje \< máximo). La proporción de patrones atípicos (Zh \< -2,0) entre perfiles no extremos se sitúa entre 1,79 % y 4,25 % en PHQ-9 (Cali Adultos 2022: 1,79 %; Cali Universitarios: 3,04 %; ENDES Perú: 4,25 %) y entre 2,72 % y 5,70 % en GAD-7 (Cali Adultos: 2,72 %; Cali Universitarios: 4,28 %; NHIS Español: 5,70 %). El percentil 99 de errores de Guttman varía por estrato entre 15 y 17 en PHQ-9 y entre 9 y 12 en GAD-7.

#bivec-figure(
  "/build/figures_v2/fig03_irt_information_csem_eap.png",
  "3",
  "Información de Fisher I(θ) en el Modelo de Respuesta Graduada (Panel A) y Error Estándar Condicional EAP SE(θ) por puntuación directa (Panel B).",
  note: [La banda sombreada señala la ventana de máxima precisión psicométrica (puntuaciones 10 a 20), donde el error condicional es tres veces menor que en el suelo de la escala.]
)

== Redes policóricas `EBICglasso` y síntomas puente de comorbilidad

#in-practice[Cuando depresión y ansiedad coexisten (Cuadrante Q4), seis síntomas actúan como puente estable entre ambos cuadros: ánimo deprimido, culpa, miedo anticipatorio, inquietud motora, agitación psicomotora e irritabilidad.]

Para examinar la interacción síntoma a síntoma más allá del factor general, se estimaron redes de correlación parcial regularizadas `EBICglasso` (γ = 0,50, matrices policóricas) @epskamp2018ggm por separado en cuatro estratos homogéneos, calculando la Influencia Esperada Puente de un paso @jones2021bridge (Figura 4). La matriz de pesos mostró alta replicabilidad transnacional entre muestras (r = 0,746 entre adultos y universitarios de Colombia, r = 0,625 frente a medicina de México y r = 0,579 frente a entrevista CAPI en Estados Unidos). Los nodos puente principales se agrupan en dos vías clínicas estables: la vía afectivo-cognitiva (PHQ2 ánimo deprimido, PHQ6 culpa y GAD7 miedo anticipatorio) y la vía de agitación-irritabilidad (PHQ8 alteración psicomotora, GAD5 inquietud motora y GAD6 irritabilidad).

#bivec-figure(
  "/build/figures_v2/fig02_polychoric_bridge_network.png",
  "4",
  "Red policórica EBICglasso entre PHQ-9 y GAD-7 en adultos urbanos de Cali 2022 (Panel A) y diez síntomas puente principales replicados entre estratos (Panel B).",
  note: [En el Panel A las aristas continuas muestran conexiones puente entre depresión y ansiedad con peso absoluto ≥ 0,045; el tamaño de cada nodo refleja su Influencia Esperada Puente.]
)

== Heterogeneidad sintomática y Algoritmo Dual DSM-5

#in-practice[Dos personas con PHQ-9 = 12 pueden vivir problemas completamente distintos: hasta 1 de cada 4 casos positivos en guardias o turnos nocturnos acumula puntaje solo por sueño y fatiga sin ánimo deprimido ni anhedonia.]

Replicando el análisis de heterogeneidad sintomática de #cite(<fried2015heterogeneity>, form: "prose") sobre 181.822 adultos de ENDES Perú (2018–2025), entre los 12.550 casos con PHQ-9 ≥ 10 aparecieron *506 combinaciones binarias DSM-5 distintas* (de 512 posibles) y *7.886 perfiles únicos* en la escala 0–3; el perfil más común agrupó apenas al 5,0 % de los positivos.

Además, la proporción de protocolos con PHQ-9 ≥ 10 que *no presentan ninguno de los dos síntomas nucleares DSM-5* (`PHQ1 < 2` y `PHQ2 < 2`, sumando el umbral solo mediante sueño, fatiga, apetito o concentración) alcanza el 15,8 % en ENDES Perú, 18,3 % en Cali Adultos 2022, 26,7 % en NHANES hispanos, 28,8 % en universitarios de Colombia y 42,1 % en estudiantes de medicina de México. Por este motivo, el *Algoritmo Dual* del paquete conserva el corte universal ≥ 10 para no perder sensibilidad de cribado, pero activa la bandera `Bit 64` cuando faltan ambos criterios nucleares, invitando a explorar primero causas médicas, posparto o privación de sueño.

== Calibración Bayesiana, discapacidad funcional, Ítem 9 y Trampa Bipolar

#in-practice[En atención primaria con prevalencia del 5 %, más de 3 de cada 4 personas con PHQ-9 ≥ 10 no tienen un trastorno depresivo mayor; en cambio, 6 de cada 10 marcas en el Ítem 9 ocurren por debajo de 10 y un PHQ-9 alto nunca distingue depresión bipolar de unipolar.]

*Calibración Bayesiana según prevalencia del servicio:* Tomando los metaanálisis diagnósticos de referencia frente a entrevista semiestructurada, el corte *PHQ-9 ≥ 10* alcanza sensibilidad de 85 % y especificidad de 85 % (LR+ = 5,67, LR- = 0,18) @levis2019bmj @negeri2021bmj. En el *GAD-7*, el metaanálisis de #cite(<plummer2016gad7>, form: "prose") reporta para el corte clásico *GAD-7 ≥ 10* sensibilidad combinada de *74 %* y especificidad de *83 %* (LR+ = 4,35, LR- = 0,31), mientras que el punto de corte óptimo *GAD-7 ≥ 8* alcanza sensibilidad de *83 %* y especificidad de *84 %* (LR+ = 5,19, LR- = 0,20). Aplicando el teorema de Bayes a la tasa base del entorno, en atención primaria (prevalencia del 5 %), el Valor Predictivo Positivo (VPP) de PHQ-9 ≥ 10 es del *23,0 %* (con VPN del *99,1 %*) y el de GAD-7 ≥ 10 es del *18,6 %* (*21,4 %* en GAD-7 ≥ 8). En consulta externa (15 %), el VPP sube a *50,0 %* en PHQ-9 ≥ 10 y *43,4 %* en GAD-7 ≥ 10; en psiquiatría especializada (40 %), alcanza *79,1 %* y *74,4 %*, respectivamente (Figura 6B). Ambas escalas descartan con altísima seguridad, pero jamás diagnostican sin entrevista clínica.

La validez externa y los riesgos de seguridad se verificaron en tres auditorías empíricas convergentes (Figura 5):

1. *Auditoría del Ítem 9 en español estricto (N = 188.607 protocolos PHQ-9):* Aunque la correlación entre PHQ-8 y PHQ-9 supera r = 0,994 en todas las cohortes, entre los 13.601 adultos que marcaron Ítem 9 ≥ 1 en ENDES Perú (2018–2025), *8.818 casos (64,8 %)* tenían PHQ-8 \< 10, incluidos 3.006 adultos con PHQ-8 ≤ 4. El fenómeno se repite en México Medicina (43,1 %), NHANES Español (36,4 %), Cali Adultos 2022 (34,4 %) y Cali Universitarios (26,7 %).
2. *Discapacidad funcional ponderada (`NHANES DPQ100` y `ENDES QS702`):* Mediante regresión logística con diseño complejo (`svyglm`), en hispanos de Estados Unidos (n = 4.875) el 50 % de probabilidad ponderada de interferencia funcional ocurre en PHQ-9 = 8,0, y la dificultad severa cruza el 25 % en PHQ-9 = 14,9 y el 50 % en PHQ-9 = 18,6. En ENDES Perú 2025 (n = 28.438, tras invertir `QS702`), el 50 % de alguna dificultad se alcanza en PHQ-9 = 4,4 y el 50 % de dificultad marcada en PHQ-9 = 16,1.
3. *Prueba empírica de la Trampa Bipolar (Clínica YACHAY, Lima, Perú, n = 370) @villarrealzegarra2025bipolar:* En pacientes ambulatorios de salud mental en Lima, Perú, la depresión bipolar (n = 24) registra una media de PHQ-9 = 17,75 (87,5 % ≥ 10), estadísticamente indistinguible de la depresión unipolar (n = 124, M = 16,29, 84,7 % ≥ 10; Wilcoxon p = 0,320), mientras que la escala HCL-32 @angst2005hcl32 separa claramente ambos cuadros (M = 19,8 frente a 16,3), complementable con el cuestionario MDQ @hirschfeld2000mdq. Indicar monoterapia antidepresiva solo a partir de un PHQ-9 ≥ 10 sin explorar hipomanía previa expone a viraje maníaco.

#bivec-figure(
  "/build/figures_v2/fig04_safety_item9_disability_bipolar.png",
  "5",
  "Evidencia de seguridad clínica: endosos del Ítem 9 bajo PHQ-8 < 10 en cinco estratos en español estricto (Panel A), discapacidad funcional ponderada NHANES DPQ100 (Panel B) y Trampa Bipolar en clínica ambulatoria YACHAY de Lima, Perú (Panel C).",
  note: [Panel A agrupa exactamente N = 188.607 protocolos administrados en español. Panel C contrasta depresión bipolar (F31, n = 24), depresión unipolar (F32/F33, n = 124) y otros diagnósticos ambulatorios (n = 211), correspondientes a los n = 359 pacientes con diagnóstico CIE-10 y PHQ-9 completos de los 370 totales en Villarreal-Zegarra (2025).]
)

= Seguimiento Longitudinal 3D, Potencia Monte Carlo, Interoperabilidad y Limitaciones

== Seguimiento longitudinal 3D (Z#sub[RCI] TRI-EAP + MCID 20 % + alerta Shrout)

#in-practice[Para concluir que una persona mejoró de verdad en consulta, verifique tres condiciones juntas: que el cambio supere el error individual (|Z#sub[RCI]| ≥ 1,96), que baje al menos un 20 % respecto a su inicio y que hayan pasado más de 7 días entre evaluaciones.]

Determinar si el cambio entre dos sesiones supera el error de medida exige corregir tres limitaciones del índice clásico de cambio fiable @jacobson1991rci: la suposición de error constante en toda la escala, la falta de anclaje a la mejoría percibida por el paciente y el sesgo de elevación inicial en retests muy cercanos.

El protocolo longitudinal 3D combina: (1) precisión psicométrica individualizada mediante $Z_("RCI") = (theta_2 - theta_1) / sqrt("SE"_1^2 + "SE"_2^2)$ en escala TRI-EAP (|Z#sub[RCI]| ≥ 1,96 al 95 %); (2) la Diferencia Mínima Clínicamente Importante (MCID) proporcional del 20 % establecida en atención primaria @kounali2022mcid, junto con respuesta (≥ 50 %) y remisión (T1 ≥ 10 y T2 \< 10); y (3) alerta de elevación inicial @shrout2018elevation si el intervalo T1–T2 es ≤ 7 días. Cuando se requiera referencia rápida sin tabla latente, los umbrales clásicos de Cambio Fiable (RCI 95~%) se ubican en *5 puntos* en PHQ-9 CAPI, *6–7 puntos* en PHQ-9 urbano/digital, *3–4 puntos* en GAD-7 CAPI, *6–7 puntos* en GAD-7 urbano (Cali 2022), *5–6 puntos* en GAD-7 universitario digital y *9–12 puntos* en PHQ-ADS-16.

#bivec-figure(
  "/build/figures_v2/fig06_longitudinal_3d_clinical_cases.png",
  "6",
  [Trayectorias clínicas longitudinales 3D con Z#sub[RCI] TRI-EAP exacto y alerta de Shrout (Panel A) junto a la calibración Bayesiana de VPP y VPN para PHQ-9 ≥ 10 y GAD-7 ≥ 10 y ≥ 8 (Panel B).],
  note: [En el Panel B se incluyen tanto el corte clínico convencional GAD-7 ≥ 10 (S = 74 %, E = 83 %) como el corte óptimo GAD-7 ≥ 8 (S = 83 %, E = 84 %) reportados por Plummer et al. (2016).]
)

La Figura 6A compara tres trayectorias típicas: el *Caso A* (PHQ-9: 18 → 7 en 28 días) cumple los tres ejes (reducción de 61,1 %, Z#sub[RCI] = -2,70 y remisión \< 10); el *Caso B* (16 → 12 en 4 días) cae un 25,0 % nominal pero sin cambio estadísticamente fiable (Z#sub[RCI] = -0,98) y dentro del periodo de elevación inicial @shrout2018elevation; y el *Caso C* (6 → 17 en 28 días) muestra deterioro fiable (Z#sub[RCI] = +2,74) que demanda revisión clínica y verificación inmediata del Ítem 9.

== Potencia estadística Monte Carlo (10.000 simulaciones) bajo inflación de ceros

#in-practice[En encuestas comunitarias con muchos puntajes en cero, las fórmulas normales clásicas como G*Power pueden desajustar el tamaño muestral real. La Tabla 12 entrega el tamaño de muestra por grupo calibrado directamente sobre distribuciones empíricas hispanohablantes.]

Los cálculos convencionales de potencia en G\*Power @faul2007gpower presuponen distribuciones normales con varianzas iguales, supuesto incumplido cuando entre el 20 % y el 65 % de las personas responden 0. La Tabla 12 estima el tamaño muestral por grupo necesario para ≥ 80,0 % de potencia real (α = 0,05 bilateral, prueba de Welch con contraste no paramétrico de Wilcoxon) mediante *10.000 simulaciones bootstrap estocásticas* sobre las distribuciones empíricas de esta edición, incorporando heterogeneidad individual de respuesta y redondeo estocástico de Bernoulli (`lock/montecarlo_power_zero_inflated.csv`).

#table-caption("12", "Tamaño muestral por grupo mediante simulación Monte Carlo estocástica (10.000 iteraciones) frente a G*Power y prueba de Wilcoxon.")
#table(
  columns: (1.70fr, 1.25fr, 0.65fr, 0.78fr, 0.74fr, 0.78fr, 0.74fr, 0.65fr),
  inset: (x: 3.4pt, y: 3.6pt),
  stroke: none,
  align: (left, left, right, right, right, right, right, right),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Estrato empírico*], [*Efecto objetivo*], [*Ceros*], [*N G\*Power*], [*Pot. real*], [*N MC-10k*], [*Wilcoxon*], [*Razón*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [PHQ-9 Adultos CAPI (Perú ENDES 2025)], [Reducción 20 % (MCID Kounali)], [51,0 %], [1.026], [86,2 %], [*861*], [36,6 %], [0,84x],
  [PHQ-9 Adultos CAPI (Perú ENDES 2025)], [Reducción 30 %], [51,0 %], [456], [89,7 %], [*345*], [36,9 %], [0,76x],
  [PHQ-9 Adultos Cali 2022 (cara a cara)], [Reducción 20 % (MCID Kounali)], [20,4 %], [440], [87,8 %], [*361*], [58,2 %], [0,82x],
  [PHQ-9 Adultos Cali 2022 (cara a cara)], [Reducción 30 %], [20,4 %], [196], [91,8 %], [*147*], [56,4 %], [0,75x],
  [PHQ-9 Universitarios (Autoinf. digital)], [Reducción 20 % (MCID Kounali)], [3,8 %], [191], [86,7 %], [*166*], [73,6 %], [0,87x],
  [PHQ-9 Universitarios (Autoinf. digital)], [Efecto d = 0,30], [3,8 %], [175], [80,2 %], [*176*], [86,0 %], [1,01x],
  [GAD-7 Adultos CAPI (EE. UU. Español)], [Reducción 25 %], [64,6 %], [1.170], [90,0 %], [*919*], [40,5 %], [0,79x],
  [GAD-7 Adultos Cali 2022 (cara a cara)], [Reducción 20 %], [23,4 %], [418], [88,3 %], [*335*], [51,9 %], [0,80x],
  [GAD-7 Adultos Cali 2022 (cara a cara)], [Efecto d = 0,30], [23,4 %], [175], [81,0 %], [*176*], [93,0 %], [1,01x],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[N por grupo para alcanzar ≥ 80,0 % de potencia bilateral (α = 0,05) bajo Welch; la columna Wilcoxon reporta la potencia de la prueba de suma de rangos evaluada exactamente en N MC-10k.]

== Interoperabilidad clínica (LOINC / HL7 FHIR R4) y suite multiplataforma

#in-practice[Todos los reactivos y puntuaciones del paquete se mapean a códigos LOINC oficiales y plantillas HL7 FHIR R4 para integrarse sin fricción en historias clínicas electrónicas, R, Python, Jamovi, SPSS y Excel.]

El paquete distribuye los recursos validados `fhir/phq9_fhir_r4_questionnaire.json`, `fhir/gad7_fhir_r4_questionnaire.json`, `fhir/example_questionnaire_response.json` y `fhir/loinc_mapping.json`, integrando los 22 códigos LOINC de paneles, reactivos y totales junto con los 8 códigos LOINC de listas de respuestas (`LA6568-5` a `LA6575-0`; Tabla 13).

#table-caption("13", "Mapeo verificado de códigos LOINC oficiales e interoperabilidad HL7 FHIR R4.")
#table(
  columns: (2.5cm, 2.2cm, 1fr),
  inset: (x: 3.8pt, y: 3.5pt),
  stroke: none,
  align: (left, left, left),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Elemento*], [*Código LOINC*], [*Descripción oficial y mapeo en español*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [*Panel PHQ-9*], [`44249-1`], [Panel oficial de 9 ítems PHQ-9 (Reported.PHQ)],
  [PHQ1], [`44250-9`], [Poco interés o placer en hacer cosas],
  [PHQ2], [`44255-8`], [Se ha sentido decaído(a), deprimido(a) o sin esperanzas],
  [PHQ3], [`44259-0`], [Dificultad para quedarse o permanecer dormido(a), o ha dormido demasiado],
  [PHQ4], [`44254-1`], [Se ha sentido cansado(a) o con poca energía],
  [PHQ5], [`44251-7`], [Poco apetito o comer en exceso],
  [PHQ6], [`44258-2`], [Se ha sentido mal con usted mismo(a), o que es un fracaso o que ha quedado mal con usted mismo(a) o con su familia],
  [PHQ7], [`44252-5`], [Ha tenido dificultad para concentrarse en cosas tales como leer el periódico o ver televisión],
  [PHQ8], [`44253-3`], [¿Se ha estado moviendo o hablando tan lento que otras personas podrían notarlo?, o por el contrario, ha estado tan inquieto(a) o agitado(a) que se ha estado moviendo mucho más de lo normal],
  [PHQ9], [`44260-8`], [Ha pensado que estaría mejor muerto(a) o se le ha ocurrido lastimarse de alguna manera],
  [Dificultad func.], [`69722-7`], [Interferencia funcional (no suma; códigos ordenados: `LA6572-7` Nada, `LA6573-5` Un poco, `LA6575-0` Muy, `LA6574-3` Extremadamente difícil)],
  [*Total PHQ-9*], [`44261-6`], [Puntuación total PHQ-9 (rango 0 a 27)],
  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),
  [*Panel GAD-7*], [`69737-5`], [Panel oficial de 7 ítems GAD-7 (Reported.PHQ)],
  [GAD1], [`69725-0`], [Se ha sentido nervioso(a), ansioso(a) o con los nervios de punta],
  [GAD2], [`68509-9`], [No ha sido capaz de parar o controlar su preocupación],
  [GAD3], [`69733-4`], [Se ha preocupado demasiado por motivos diferentes],
  [GAD4], [`69734-2`], [Ha tenido dificultad para relajarse],
  [GAD5], [`69735-9`], [Se ha sentido tan inquieto(a) que no ha podido quedarse quieto(a)],
  [GAD6], [`69689-8`], [Se ha molestado o irritado fácilmente],
  [GAD7], [`69736-7`], [Ha tenido miedo de que algo terrible fuera a pasar],
  [*Total GAD-7*], [`70274-6`], [Puntuación total GAD-7 (rango 0 a 21)],
  [*Panel PHQ-4*], [`69724-3`], [Referencia ultrabreve PHQ-2 + GAD-2 (respuestas frecuentes: `LA6568-5`, `LA6569-3`, `LA6570-1`, `LA6571-9`)],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Códigos verificados contra el registro oficial LOINC (Regenstrief Institute). Observe el orden exacto de la lista `69722-7`: `LA6572-7` (0), `LA6573-5` (1), `LA6575-0` (2) y `LA6574-3` (3).]

Todos los componentes de software del repositorio implementan la misma especificación formal (`ROUND_HALF_UP`, bloqueo del Ítem 9 omitido, Algoritmo Dual DSM-5, PROsetta Stone y TRI-EAP) bajo licencia MIT: paquetes `bivec-phq` (Python) y `bivecphq` (R), módulo Jamovi, sintaxis SPSS, motor JavaScript y dos libros de Excel sin macros. Para auditar la calidad de respuesta digital, el motor genera una máscara de bits (`Bits 1–64`): `Bit 1` (rapidez extrema \< 14 s en PHQ-9, \< 11 s en GAD-7 o \< 25 s combinados), `Bit 2` (cadena idéntica no-cero en toda la escala; el perfil asintomático todo-cero jamás activa esta marca), `Bit 4` (inconsistencia extrema |PHQ1 - PHQ2| = 3 o |GAD2 - GAD3| = 3), `Bit 8` (puntuación prorrateada), `Bit 16` (alerta clínica del Ítem 9 ≥ 1, nunca suprimible), `Bit 32` (Ítem 9 omitido que bloquea PHQ-9 y activa PHQ-8) y `Bit 64` (PHQ-9 ≥ 10 sin síntoma nuclear DSM-5). De manera complementaria, `lock/bivec_clinical_eval.jsonl` reúne 50 viñetas clínicas y psicométricas verificables para auditar asistentes digitales y sistemas de apoyo a la decisión antes de su uso clínico.

== Trazabilidad COSMIN Reporting Guideline 2.0 y STROBE

#table-caption("14", "Trazabilidad de cumplimiento con COSMIN Reporting Guideline 2.0 (2025) y STROBE.")
#table(
  columns: (3.2cm, 1fr, 2.3cm),
  inset: (x: 4.0pt, y: 3.8pt),
  stroke: none,
  align: (left, left, left),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Dominio COSMIN 2.0*], [*Evidencia ejecutada y documentada en esta edición*], [*Ubicación*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [Constructo y alcance], [Definición clínica de PHQ-9, PHQ-8, GAD-7 y PHQ-ADS, matriz de equivalencia con 8 escalas y contraindicaciones absolutas.], [Parte I, Cap. 1],
  [Administración y campo], [Anclaje de 14 días, reglas `ROUND_HALF_UP`, cinco reglas de papel sucio, caso resuelto, cita de tesis y protocolo Ítem 9.], [Parte I, Cap. 2],
  [Interpretabilidad y normas], [Baremos estratificados por modo y población, equivalencia PROMIS T, puente nacional WHO-5 ↔ PHQ-8 y ciclo vital 18–85+.], [Parte I, Cap. 3],
  [Diseño muestral y STROBE], [Ocho fuentes primarias trazadas con `SHA-256` (N = 275.908), convergencia oficial ≤ 0,04 pp y deriva 2018–2025.], [Pág. 2 y Cap. 4],
  [Consistencia interna], [Alfa (bootstrap 2.000), omega lineal y ordinal por estrato homogéneo con síntesis REML intragrupo.], [Cap. 5 (§5.1)],
  [Validez estructural], [AFC `WLSMV` ordinal (1F, 2F, Bifactor Simétrico y Bifactor S-1 sin casos Heywood), índices Rodriguez y Multiverso `MLR`.], [Cap. 5 (§5.2)],
  [Invarianza y DIF ordinal], [Secuencia Svetina (2020), sensibilidad 1:1, contraste de modo puro CAPI vs. digital, alineación `d_MACS` y DIF ordinal `polr`.], [Cap. 5 (§5.3)],
  [TRI, redes y validez externa], [MRG Samejima (`mirt`), CSEM, ajuste `Zh` no extremo, redes `EBICglasso`, Algoritmo Dual, Bayes VPP/VPN, Ítem 9 y Trampa Bipolar.], [Cap. 6 (§6.1–6.4)],
  [Cambio, potencia y estándares], [Seguimiento 3D (`Z_RCI` + MCID 20 % + Shrout), potencia Monte Carlo 10k, 30 códigos LOINC/FHIR, limitaciones y Apéndices A–D.], [Cap. 7 y Parte III],
  table.hline(stroke: 1.0pt + ink),
)

== Limitaciones metodológicas y agenda de actualización (2026–2031)

En concordancia con COSMIN 2.0 @gagnier2025cosmin2 y los estándares AERA/APA/NCME @aera2014standards, se declaran ocho limitaciones empíricas que delimitan el alcance inferencial de la Versión 1.0:

1. *Ausencia de entrevista diagnóstica estructurada primaria en español:* La calibración Bayesiana de VPP y VPN (§6.4) utiliza los estimadores agrupados de sensibilidad y especificidad de los metaanálisis internacionales de referencia @negeri2021bmj @plummer2016gad7, y no una muestra hispanohablante primaria evaluada simultáneamente con MINI o SCID-5.
2. *Fiabilidad test-retest (`r_tt`) externa:* Los microdatos abiertos nacionales corresponden a encuestas transversales repetidas, por lo que los umbrales clásicos de RCI basados en `r_tt` emplean cotas publicadas en inglés (48 h en PHQ-9 @kroenke2001phq9; 7 días en GAD-7 @spitzer2006gad7; cota operativa conservadora de 0,85 en PHQ-ADS-16). Por esa razón el manual prioriza el índice `Z_RCI` individualizado por TRI-EAP y el MCID proporcional del 20 % @kounali2022mcid.
3. *Diseño complejo en AFC y fiabilidad:* Las prevalencias, curvas de discapacidad (`svyglm`), baremos y tabla puente WHO-5 incorporan pesos y diseño complejo cuando están disponibles; en cambio, la fiabilidad (Tabla 7) y la invarianza multigrupo (Tabla 10) se estimaron sin ponderar, y el `WLSMV` ponderado de `lavaan` (Tabla 8) aplica pesos muestrales sin ajuste por conglomerados PSU (contrastado en §5.2 frente al modelo no ponderado).
4. *Aproximación lineal en `d_MACS`:* Los tamaños del efecto `d_MACS` y la alineación factorial se estimaron mediante aproximación continua `MLR` como complemento interpretable de la invarianza categórica `WLSMV`.
5. *Curvas de ciclo vital transversales:* Las trayectorias 18–85+ de ENDES Perú 2025 (Figura 1B) reflejan diferencias etarias transversales que combinan envejecimiento y efectos de cohorte generacional.
6. *Cobertura geográfica y muestreo no probabilístico:* Las muestras comunitaria (Cali 2022 cara a cara) y universitarias (Colombia y México) son no probabilísticas y no representan prevalencia nacional; asimismo, el Cono Sur, Ecuador y Centroamérica aún carecen de encuestas probabilísticas abiertas en v1.0 y constituyen prioridad explícita para la edición v2.0.
7. *Tamaño de la submuestra clínica bipolar:* La verificación empírica de la Trampa Bipolar en la clínica YACHAY de Lima, Perú dispone de n = 24 pacientes en fase depresiva bipolar dentro de n = 370 ambulatorios (n = 359 con diagnóstico CIE-10 y PHQ-9 completos), suficiente para demostrar el solapamiento en PHQ-9 pero con potencia reducida para diferenciar trastorno bipolar tipo I frente a tipo II.
8. *Calibración TRI-EAP sobre encuestas poblacionales con inflación de ceros:* Las tablas θ EAP y SE(θ) empleadas en el seguimiento `Z_RCI` derivan de muestras domiciliarias CAPI (ENDES y NHIS) con un 51~% a 64,6~% de puntajes en cero. En distribuciones con alta concentración en el suelo las discriminaciones de ítem pueden resultar ligeramente más elevadas que en muestras clínicas puras, haciendo el umbral `Z_RCI` modestamente más liberal en severidad moderada; por ello debe interpretarse siempre en conjunto con el criterio MCID proporcional del 20~%.

// ==============================================================================
// REFERENCIAS BIBLIOGRÁFICAS (APA 7 · 71/71 CITADAS EN PROSA · CSL CORREGIDO)
// ==============================================================================
#pagebreak()
#heading(numbering: none)[Referencias Bibliográficas]

Todas las referencias listadas a continuación están citadas directamente en el texto y cuentan con DOI, ISBN o URL oficial primaria verificada en `spec/references_verified.bib`.

#v(4pt)
#set par(leading: 0.56em, spacing: 0.58em, justify: false)
#set text(font: font-serif, size: 8.3pt, fill: ink)
#bibliography("../../spec/references_verified.bib", title: none, style: "../../templates/apa7_bivec.csl")

// ==============================================================================
// PARTE III · APÉNDICES IMPRIMIBLES DE CAMPO (INTEGRADOS DESDE FUENTE ÚNICA B/N)
// ==============================================================================
#part-opener(
  "PARTE III",
  "Apéndices Imprimibles de Campo",
  "Cuadernillo de aplicación de una página (Apéndice A), tarjeta visual Showcard 18+ pt (Apéndice B), hoja de perfil y seguimiento 3D (Apéndice C) y dossier CEISH / guiones / crisis (Apéndice D)."
)
#v(6pt)
#set par(justify: true)
#set text(font: font-serif, size: 9.8pt, fill: ink)
Los cuatro apéndices incluidos en las páginas siguientes se han maquetado en monocromo de alto contraste para reproducción directa en impresoras y fotocopiadoras hospitalarias blanco y negro. Cada uno se distribuye también como archivo PDF independiente dentro del repositorio oficial (`output/`) para facilitar su entrega en consulta, aulas universitarias y trámites ante comités de ética.

#v(8pt)
#table(
  columns: (2.6cm, 1fr, 2.3cm),
  inset: (x: 4.5pt, y: 4.5pt),
  stroke: none,
  align: (left, left, center),
  table.header(
    table.hline(stroke: 1.0pt + ink),
    [*Apéndice*], [*Contenido listo para impresión y uso clínico*], [*Extensión*],
    table.hline(stroke: 0.5pt + ink),
  ),
  [*Apéndice A*], [Cuadernillo imprimible unificado PHQ-9, dificultad funcional y GAD-7 en español panhispánico (Anexo 1).], [1 página A4],
  [*Apéndice B*], [Tarjeta visual de respuesta (_Showcard_) en tipografía ≥ 18 pt y barras de alto contraste en escala de grises (Anexo 1B).], [1 pág. A4 horiz.],
  [*Apéndice C*], [Hoja de perfil clínico, Algoritmo Dual DSM-5, equivalencias PROMIS T / TRI-EAP y registro longitudinal 3D (Anexo 2).], [2 páginas A4],
  [*Apéndice D*], [Carta de respaldo legal para Comités de Ética (CEISH / IRB), cuatro guiones anti-nocebo y líneas de crisis en 10 países (Anexo 3).], [2 páginas A4],
  table.hline(stroke: 1.0pt + ink),
)


// ==============================================================================
// PARTE III · APÉNDICES IMPRIMIBLES DE CAMPO (FUENTE ÚNICA DE VERDAD B/N)
// ==============================================================================
#pagebreak()
#set page(paper: "a4", flipped: false, margin: (top: 12.5mm, bottom: 11.5mm, left: 14.5mm, right: 14.5mm), header: none, footer: none)

#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.8pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.52em, spacing: 0.55em, justify: false)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.6pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.48em)

#grid(
  columns: (1fr, auto),
  align: (left + horizon, right + horizon),
  [
    #text(size: 7.2pt, weight: "semibold", fill: rgb("#52525B"), tracking: 0.7pt)[BIVEC OPEN LAB · APÉNDICE A · CUADERNILLO IMPRIMIBLE (HOJA ÚNICA A4)]
    #v(2pt)
    #text(font: ("Source Serif 4", "Georgia"), size: 14.2pt, weight: "bold", fill: rgb("#111827"))[Cuestionario PHQ-9 y GAD-7 en Español]
    #v(1pt)
    #text(size: 7.6pt, fill: rgb("#52525B"))[Versión para población adulta (≥ 18 años) · Responder según las últimas 2 semanas]
  ],
  box(stroke: 0.75pt + rgb("#111827"), inset: (x: 7pt, y: 5pt))[
    #text(size: 7.0pt, weight: "semibold", fill: rgb("#374151"))[Corrección digital gratuita y manual:] #linebreak()
    #text(font: ("IBM Plex Mono", "Consolas"), size: 7.4pt, weight: "semibold", fill: rgb("#111827"))[somosbivec.com/phq-gad/]
  ]
)
#v(6pt)
#line(length: 100%, stroke: 0.95pt + rgb("#111827"))
#v(6pt)

#box(width: 100%, stroke: 0.55pt + rgb("#9CA3AF"), fill: rgb("#F8F9FA"), inset: (x: 7pt, y: 6pt))[
  #grid(
    columns: (1.7fr, 0.65fr, 0.75fr, 1.2fr),
    gutter: 6pt,
    [*Nombre / Código:* #box(width: 3.8cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Edad:* #box(width: 0.9cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Sexo:* M / F / Otro],
    [*Fecha:* #box(width: 2.1cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
  )
  #v(4.5pt)
  #text(size: 8.0pt, fill: rgb("#111827"))[*Periodo de referencia (14 días):* Del #box(width: 2.0cm, stroke: (bottom: 0.5pt + rgb("#111827")))[] al #box(width: 2.0cm, stroke: (bottom: 0.5pt + rgb("#111827")))[] (hoy). #h(5pt) *Clave:* 0 = Ningún día · 1 = Varios días (1–6 d) · 2 = Más de la mitad (7–11 d) · 3 = Casi todos los días (12–14 d).]
]
#v(8pt)

#text(size: 8.9pt, weight: "bold", fill: rgb("#111827"))[PARTE A · PHQ-9] #h(4pt) #text(size: 8.3pt, style: "italic", fill: rgb("#374151"))[Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?]
#v(3.5pt)
#table(
  columns: (0.82cm, 1fr, 1.05cm, 1.05cm, 1.05cm, 1.05cm),
  inset: (x: 4.5pt, y: 4.5pt),
  stroke: (x, y) => (
    top: if y == 0 { 1.0pt + rgb("#111827") } else { 0.35pt + rgb("#D1D5DB") },
    bottom: 0.35pt + rgb("#D1D5DB"),
    left: none,
    right: if x >= 1 and x < 5 { 0.35pt + rgb("#E5E7EB") } else { none },
  ),
  align: (center, left, center, center, center, center),
  table.header(
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[*N.°*],
    table.cell(align: left, stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[*Problema (rodee con un círculo un número por fila)*],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Ningún día]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Varios días]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Más mitad]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Casi todos]],
  ),
    [*1*], [Poco interés o placer en hacer cosas], [0], [1], [2], [3],
    [*2*], [Se ha sentido decaído(a), deprimido(a) o sin esperanzas], [0], [1], [2], [3],
    [*3*], [Dificultad para quedarse o permanecer dormido(a), o ha dormido demasiado], [0], [1], [2], [3],
    [*4*], [Se ha sentido cansado(a) o con poca energía], [0], [1], [2], [3],
    [*5*], [Poco apetito o comer en exceso], [0], [1], [2], [3],
    [*6*], [Se ha sentido mal con usted mismo(a), o que es un fracaso o que ha quedado mal con usted mismo(a) o con su familia], [0], [1], [2], [3],
    [*7*], [Ha tenido dificultad para concentrarse en cosas tales como leer el periódico o ver televisión], [0], [1], [2], [3],
    [*8*], [¿Se ha estado moviendo o hablando tan lento que otras personas podrían notarlo?, o por el contrario, ha estado tan inquieto(a) o agitado(a) que se ha estado moviendo mucho más de lo normal], [0], [1], [2], [3],
    [*9*], [Ha pensado que estaría mejor muerto(a) o se le ha ocurrido lastimarse de alguna manera], [0], [1], [2], [3],
  table.hline(stroke: 0.95pt + rgb("#111827")),
)
#v(5.5pt)
#box(width: 100%, stroke: 0.55pt + rgb("#9CA3AF"), inset: (x: 6pt, y: 5pt))[
  #text(size: 8.1pt)[*Pregunta adicional:* Si marcó alguno de los problemas anteriores, ¿qué tanta dificultad le han dado para hacer su trabajo, las tareas del hogar o llevarse bien con otras personas?]
  #v(4pt)
  #text(size: 8.2pt)[#box(width: 7.4pt, height: 7.4pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.2pt)[]#h(3pt) 0 No ha sido difícil #h(12pt) #box(width: 7.4pt, height: 7.4pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.2pt)[]#h(3pt) 1 Un poco difícil #h(12pt) #box(width: 7.4pt, height: 7.4pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.2pt)[]#h(3pt) 2 Muy difícil #h(12pt) #box(width: 7.4pt, height: 7.4pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.2pt)[]#h(3pt) 3 Extremadamente difícil]
]
#v(8pt)

#text(size: 8.9pt, weight: "bold", fill: rgb("#111827"))[PARTE B · GAD-7] #h(4pt) #text(size: 8.3pt, style: "italic", fill: rgb("#374151"))[Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?]
#v(3.5pt)
#table(
  columns: (0.82cm, 1fr, 1.05cm, 1.05cm, 1.05cm, 1.05cm),
  inset: (x: 4.5pt, y: 4.5pt),
  stroke: (x, y) => (
    top: if y == 0 { 1.0pt + rgb("#111827") } else { 0.35pt + rgb("#D1D5DB") },
    bottom: 0.35pt + rgb("#D1D5DB"),
    left: none,
    right: if x >= 1 and x < 5 { 0.35pt + rgb("#E5E7EB") } else { none },
  ),
  align: (center, left, center, center, center, center),
  table.header(
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[*N.°*],
    table.cell(align: left, stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[*Problema (rodee con un círculo un número por fila)*],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Ningún día]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Varios días]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Más mitad]],
    table.cell(stroke: (top: 1.0pt + rgb("#111827"), bottom: 0.65pt + rgb("#111827")))[#text(size: 7.3pt, weight: "bold")[Casi todos]],
  ),
    [*1*], [Se ha sentido nervioso(a), ansioso(a) o con los nervios de punta], [0], [1], [2], [3],
    [*2*], [No ha sido capaz de parar o controlar su preocupación], [0], [1], [2], [3],
    [*3*], [Se ha preocupado demasiado por motivos diferentes], [0], [1], [2], [3],
    [*4*], [Ha tenido dificultad para relajarse], [0], [1], [2], [3],
    [*5*], [Se ha sentido tan inquieto(a) que no ha podido quedarse quieto(a)], [0], [1], [2], [3],
    [*6*], [Se ha molestado o irritado fácilmente], [0], [1], [2], [3],
    [*7*], [Ha tenido miedo de que algo terrible fuera a pasar], [0], [1], [2], [3],
  table.hline(stroke: 0.95pt + rgb("#111827")),
)
#v(8pt)

#box(width: 100%, stroke: 0.55pt + rgb("#9CA3AF"), fill: rgb("#F8F9FA"), inset: (x: 7pt, y: 5.5pt))[
  #text(size: 7.6pt, fill: rgb("#111827"))[*Espacio de uso exclusivo del profesional:* #h(4pt) PHQ-9: `___/27` · PHQ-8: `___/24` · GAD-7: `___/21` · PHQ-ADS: `___/48` · Criterio nuclear (ítems 1–2 ≥ 2): Sí / No · Revisión clínica Ítem 9: Sí / No.]
  #v(2.5pt)
  #text(size: 7.0pt, fill: rgb("#52525B"))[Criterio técnico (ver Apéndices C y D · solo población adulta ≥ 18 años): la pregunta adicional de dificultad no suma al total; cualquier marca ≥ 1 en el Ítem 9 requiere valoración clínica de seguridad, y si queda en blanco se puntúa únicamente PHQ-8.]
]
#v(5pt)
#text(size: 6.7pt, fill: rgb("#52525B"))[Copyright © Pfizer Inc. All rights reserved. Developed by Drs. R. L. Spitzer, J. B. W. Williams, K. Kroenke & colleagues (uso libre sin permiso ni regalías, liberación del 21 de julio de 2010: "No permission required to reproduce, translate, display or distribute"). Edición hispanohablante BIVEC-MT-02: Imbaquingo Castro, J. A. (2026), BIVEC Open Lab (CC BY 4.0).]


#pagebreak()
#set page(paper: "a4", flipped: true, margin: (top: 14mm, bottom: 12mm, left: 16mm, right: 16mm), header: none, footer: none)

#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 18pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.55em, justify: false)

#align(center)[
  #text(size: 11.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[BIVEC OPEN LAB · APÉNDICE B · TARJETA VISUAL DE RESPUESTA (SHOWCARD PARA ENTREVISTA Y ADULTO MAYOR)]
  #v(5pt)
  #text(font: ("Source Serif 4", "Georgia"), size: 22pt, weight: "bold", fill: rgb("#111827"))[Durante las ÚLTIMAS 2 SEMANAS (14 días),]
  #v(2pt)
  #text(size: 18.5pt, fill: rgb("#374151"))[¿con qué frecuencia le ha molestado este problema?]
]
#v(14pt)

#table(
  columns: (2.6cm, 1fr, 5.1cm, 5.5cm),
  inset: (x: 12pt, y: 14pt),
  stroke: (x, y) => (
    top: if y == 0 { 1.8pt + rgb("#111827") } else { 0.8pt + rgb("#374151") },
    bottom: 0.8pt + rgb("#374151"),
    left: none,
    right: none,
  ),
  align: (center + horizon, left + horizon, center + horizon, left + horizon),
  table.header(
    table.cell(stroke: (top: 1.8pt + rgb("#111827"), bottom: 1.2pt + rgb("#111827")))[#text(size: 14.5pt, weight: "bold")[Código]],
    table.cell(align: left, stroke: (top: 1.8pt + rgb("#111827"), bottom: 1.2pt + rgb("#111827")))[#text(size: 14.5pt, weight: "bold")[Respuesta oficial]],
    table.cell(stroke: (top: 1.8pt + rgb("#111827"), bottom: 1.2pt + rgb("#111827")))[#text(size: 14.5pt, weight: "bold")[Días en 2 semanas]],
    table.cell(align: left, stroke: (top: 1.8pt + rgb("#111827"), bottom: 1.2pt + rgb("#111827")))[#text(size: 14.5pt, weight: "bold")[Referencia visual]],
  ),
  table.cell(fill: rgb("#F8F9FA"))[#text(size: 28pt, weight: "bold")[0]],
  table.cell(fill: rgb("#F8F9FA"))[#text(size: 20pt, weight: "bold")[Ningún día]],
  table.cell(fill: rgb("#F8F9FA"))[#text(size: 17.5pt)[0 días]],
  table.cell(fill: rgb("#F8F9FA"))[#box(width: 4.5cm, height: 15pt, stroke: 1.4pt + rgb("#111827"))[]],

  table.cell(fill: white)[#text(size: 28pt, weight: "bold")[1]],
  table.cell(fill: white)[#text(size: 20pt, weight: "bold")[Varios días]],
  table.cell(fill: white)[#text(size: 17.5pt)[1 a 6 días]],
  table.cell(fill: white)[#box(width: 4.5cm, height: 15pt, stroke: 1.4pt + rgb("#111827"))[#box(width: 1.5cm, height: 100%, fill: rgb("#9CA3AF"))[]]],

  table.cell(fill: rgb("#F8F9FA"))[#text(size: 28pt, weight: "bold")[2]],
  table.cell(fill: rgb("#F8F9FA"))[#text(size: 20pt, weight: "bold")[Más de la mitad de los días]],
  table.cell(fill: rgb("#F8F9FA"))[#text(size: 17.5pt)[7 a 11 días]],
  table.cell(fill: rgb("#F8F9FA"))[#box(width: 4.5cm, height: 15pt, stroke: 1.4pt + rgb("#111827"))[#box(width: 3.0cm, height: 100%, fill: rgb("#4B5563"))[]]],

  table.cell(fill: white)[#text(size: 28pt, weight: "bold")[3]],
  table.cell(fill: white)[#text(size: 20pt, weight: "bold")[Casi todos los días]],
  table.cell(fill: white)[#text(size: 17.5pt)[12 a 14 días]],
  table.cell(fill: white)[#box(width: 4.5cm, height: 15pt, stroke: 1.4pt + rgb("#111827"))[#box(width: 4.5cm, height: 100%, fill: rgb("#111827"))[]]],
  table.hline(stroke: 1.8pt + rgb("#111827")),
)

#v(14pt)
#align(center)[
  #text(size: 10.2pt, fill: rgb("#52525B"))[Apéndice B · BIVEC-MT-02 · Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español · Diseñada para plastificar (18+ pt, contraste AAA en blanco y negro) · BIVEC Open Lab (2026) · CC BY 4.0 · Reactivos de uso libre sin permiso ni regalías (copyright retenido por Pfizer Inc., 2010).]
]


#pagebreak()
#set page(
  paper: "a4",
  flipped: false,
  margin: (top: 19mm, bottom: 18mm, left: 20mm, right: 20mm),
  header: context {
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [APÉNDICE C · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  },
  footer: context {
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }
)

#set text(font: ("Source Serif 4", "Georgia"), size: 9.0pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.62em, spacing: 0.65em, justify: false)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 7.9pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.48em)

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[APÉNDICE C · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D]
#v(2pt)
#text(font: ("Source Serif 4", "Georgia"), size: 14.5pt, weight: "bold", fill: rgb("#111827"))[Hoja de Perfil Clínico, Cuadrantes y Seguimiento 3D]
#v(3pt)
#text(size: 8.5pt, style: "italic", fill: rgb("#374151"))[Protocolo estandarizado de síntesis clínica e interpretación estratificada para PHQ-9, PHQ-8, GAD-7 y PHQ-ADS. No sustituye la entrevista diagnóstica estructurada.]
#v(8pt)

#box(width: 100%, stroke: 0.65pt + rgb("#111827"), fill: rgb("#F8F9FA"), inset: 7.5pt)[
  #set text(font: ("IBM Plex Sans", "Inter"), size: 8.0pt)
  #grid(
    columns: (1.55fr, 0.9fr, 1.05fr),
    gutter: 7pt,
    [*Paciente / Código:* #box(width: 3.3cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Edad / Sexo:* #box(width: 1.3cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Fecha:* #box(width: 2.1cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Evaluador(a):* #box(width: 3.8cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
    [*Modo:* CAPI / Web / Papel],
    [*Estrato:* #box(width: 2.0cm, stroke: (bottom: 0.5pt + rgb("#374151")))[]],
  )
]
#v(9pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.2pt, weight: "semibold")[1. Resumen de puntuaciones directas, equivalencias y control de seguridad]
#v(4pt)
#table(
  columns: (2.8cm, 1.85cm, 3.0cm, 1.75cm, 1.85cm, 1fr),
  inset: (x: 4.5pt, y: 4.5pt),
  stroke: none,
  align: (left, center, left, center, center, center),
  table.header(
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*Escala*], [*Puntaje*], [*Banda clínica*], [*Percentil*], [*PROMIS T*], [*TRI-EAP θ (SE)*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [*PHQ-9 (0–27)*], [`___ / 27`], [Mín / Lev / Mod / M.Sev / Sev], [P `___`], [T `____`], [θ `____` (`___`)],
  [*PHQ-8 (0–24)*], [`___ / 24`], [Mín / Lev / Mod / M.Sev / Sev], [P `___`], [No aplica], [Ver tabla PHQ-8],
  [*GAD-7 (0–21)*], [`___ / 21`], [Mín / Lev / Mod / Sev], [P `___`], [T `____`], [θ `____` (`___`)],
  [*PHQ-ADS-16*], [`___ / 48`], [Mín / Lev / Mod / Sev], [P `___`], [Compuesto], [Factor G dominante],
  [*Dificultad func.*], [`0 / 1 / 2 / 3`], [Nada / Poco / Muy / Extr.], [No suma], [Ancla clínica], [Ver Cap. 6],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(8pt)

#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  box(width: 100%, stroke: (left: 1.8pt + rgb("#111827"), top: 0.4pt + rgb("#D1D5DB"), right: 0.4pt + rgb("#D1D5DB"), bottom: 0.4pt + rgb("#D1D5DB")), fill: rgb("#F8F9FA"), inset: 7pt)[
    #text(font: ("IBM Plex Sans", "Inter"), weight: "bold", size: 8.3pt)[2. Algoritmo Dual DSM-5 y Cuadrante Clínico]
    #v(4pt)
    #let cb = box(width: 6.6pt, height: 6.6pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.0pt)[] + h(2.5pt)
    #text(size: 7.9pt)[
      *Cuadrante:* #cb Q1 (\<10/\<10) · #cb Q2 Dep. pura · #cb Q3 Ans. pura · #cb Q4 Mixta (≥10/≥10). #linebreak()
      *Nuclear DSM-5 (PHQ1 ≥ 2 o PHQ2 ≥ 2):* #cb Presente · #cb Ausente (Bit 64: perfil somático; descartar sueño o causa médica). #linebreak()
      *Tamizaje Bipolar si PHQ-9 ≥ 10:* #cb Hipomanía descartada (MDQ/HCL-32) · #cb Pendiente.
    ]
  ],
  box(width: 100%, stroke: (left: 2.6pt + rgb("#111827"), top: 0.4pt + rgb("#9CA3AF"), right: 0.4pt + rgb("#9CA3AF"), bottom: 0.4pt + rgb("#9CA3AF")), fill: rgb("#F3F4F6"), inset: 7pt)[
    #text(font: ("IBM Plex Sans", "Inter"), weight: "bold", size: 8.3pt)[3. Seguridad Clínica Invariante (Ítem 9 y Validez)]
    #v(4pt)
    #let cb = box(width: 6.6pt, height: 6.6pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.0pt)[] + h(2.5pt)
    #text(size: 7.9pt)[
      *Ítem 9:* #cb 0 · #cb 1 · #cb 2 · #cb 3 · #cb Omitido (Bit 32: PHQ-9 bloqueado). #linebreak()
      *Conducta ante Ítem 9 ≥ 1 (aunque PHQ-8 \< 10):* #cb Entrevista C-SSRS · #cb Plan seguridad · #cb Derivación. #linebreak()
      *Validez (Bits 1–64):* #cb Limpio · #cb Bit 1 · #cb Bit 2 · #cb Bit 4 · #cb Bit 8.
    ]
  ]
)
#v(9pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.2pt, weight: "semibold")[4. Conversión rápida de referencia: PHQ-9 y GAD-7 hacia PROMIS T y TRI-EAP (CSEM)]
#v(4pt)
#table(
  columns: (1.20cm, 1.68cm, 1.22cm, 1.20cm, 1.85cm, 1.20cm, 1.68cm, 1.22cm, 1.20cm, 1fr),
  inset: (x: 3.5pt, y: 3.8pt),
  stroke: none,
  align: center,
  table.header(
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*PHQ-9*], [*PROMIS T*], [*θ EAP*], [*SE(θ)*], [*Banda*],
    [*GAD-7*], [*PROMIS T*], [*θ EAP*], [*SE(θ)*], [*Banda*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [*0*], [37,4], [-0,73], [0,67], [Mínima], [*0*], [38,5], [-0,53], [0,73], [Mínima],
  [*5*], [52,5], [0,86], [0,27], [Leve], [*5*], [54,6], [1,23], [0,25], [Leve],
  [*10*], [59,9], [1,37], [0,24], [Moderada], [*10*], [62,3], [1,74], [0,22], [Moderada],
  [*13*], [63,5], [1,61], [0,23], [Moderada], [*13*], [66,4], [2,00], [0,22], [Moderada],
  [*14*], [64,7], [1,69], [0,22], [Moderada], [*15*], [69,0], [2,17], [0,22], [Severa],
  [*15*], [65,8], [1,77], [0,22], [Mod. Sev.], [*18*], [73,5], [2,47], [0,26], [Severa],
  [*20*], [71,5], [2,17], [0,24], [Severa], [*21*], [80,1], [3,02], [0,39], [Severa],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)

#pagebreak()

#text(font: ("Source Serif 4", "Georgia"), size: 13.5pt, weight: "bold")[5. Registro de Seguimiento Longitudinal 3D (Z#sub[RCI] + MCID 20 % + Remisión)]
#v(3pt)
#text(size: 8.4pt, style: "italic", fill: rgb("#374151"))[El cambio clínicamente significativo combina precisión psicométrica individualizada ($Z_("RCI") = (theta_2 - theta_1) / sqrt("SE"_1^2 + "SE"_2^2)$, umbral $|Z| >= 1,96$), cambio percibido mínimo del paciente (MCID ≥ 20 %, Kounali et al., 2022) y cautela ante reevaluaciones ≤ 7 días (efecto de elevación inicial, Shrout et al., 2018).]
#v(8pt)

#table(
  columns: (2.35cm, 1.95cm, 1.25cm, 1.25cm, 1.50cm, 1.25cm, 1.50cm, 1.55cm, 1fr),
  inset: (x: 4pt, y: 5.5pt),
  stroke: (x, y) => (
    top: if y == 0 { 1.0pt + rgb("#111827") } else { 0.35pt + rgb("#D1D5DB") },
    bottom: 0.35pt + rgb("#D1D5DB"),
    left: none,
    right: none,
  ),
  align: center,
  table.header(
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*Sesión*], [*Fecha*], [*PHQ-9*], [*GAD-7*], [*PHQ-ADS*], [*Ítem 9*], [*Δ % T0*], [*Z RCI*], [*Decisión clínica*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [*T0 (Base)*], [], [], [], [], [], [Base], [Base], [],
  [*T1 (Sem. 2–4)*], [], [], [], [], [], [], [], [],
  [*T2 (Sem. 6–8)*], [], [], [], [], [], [], [], [],
  [*T3 (Sem. 12)*], [], [], [], [], [], [], [], [],
  [*T4 (Alta/Seg.)*], [], [], [], [], [], [], [], [],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(10pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.2pt, weight: "semibold")[6. Umbrales clásicos de Cambio Fiable (RCI 95 %) por estrato homogéneo y anclaje WHO-5]
#v(4pt)
#table(
  columns: (1.58fr, 0.50fr, 0.65fr, 0.78fr, 0.78fr, 1.38fr),
  inset: (x: 4.0pt, y: 3.9pt),
  stroke: none,
  align: (left, center, center, center, center, left),
  table.header(
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*Estrato de referencia*], [*DE*], [*ω local*], [*RCI95 (ω)*], [*RCI95 (rtt)*], [*Criterio operativo*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [PHQ-9 Perú Adultos (ENDES 2025, CAPI)], [4,16], [0,878], [5~pts], [5~pts], [Cambio ≥ 5~pts y ≥ 20~%],
  [PHQ-9 Colombia Adultos (Cali 2022, cara a cara)], [6,20], [0,886], [6~pts], [7~pts], [Cambio ≥ 6–7~pts y ≥ 20~%],
  [GAD-7 EE. UU. Español (NHIS, CAPI)], [3,13], [0,894], [3~pts], [4~pts], [Cambio ≥ 3–4~pts y ≥ 20~%],
  [GAD-7 Colombia Adultos (Cali 2022, cara a cara)], [5,62], [0,891], [6~pts], [7~pts], [Cambio ≥ 6–7~pts y ≥ 20~%],
  [GAD-7 Universitarios (Autoinf. digital)], [4,92], [0,870], [5~pts], [6~pts], [Cambio ≥ 5–6~pts y ≥ 20~%],
  [PHQ-ADS-16 Adultos (Cali 2022, cara a cara)], [11,15], [0,933], [9~pts], [12~pts], [Cambio ≥ 9–12~pts y ≥ 20~%],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(8pt)

#box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: 7.5pt)[
  #text(font: ("IBM Plex Sans", "Inter"), weight: "bold", size: 8.3pt)[Anclaje rápido WHO-5 ↔ PHQ-8 (INE España ESdE 2023 + 2025, n = 40.720, AUC = 0,8967)]
  #v(3pt)
  #text(size: 8.2pt)[Si el servicio emplea el Índice de Bienestar WHO-5 (0–100) como cribado inicial positivo, la equivalencia equipercentil del corte *PHQ-8 ≥ 10* se sitúa en *WHO-5 = 48* (52 en ESdE 2023 y 44 en ESdE 2025 por cambio parcial de modo). El umbral clásico *WHO-5 ≤ 50* presenta sensibilidad combinada del *65,2 %* y especificidad del *92,0 %* (LR+ = 8,14); *WHO-5 ≤ 28* alcanza especificidad del *98,1 %*.]
]
#v(10pt)
#text(font: ("IBM Plex Sans", "Inter"), size: 8.4pt, weight: "semibold")[Notas clínicas, plan de seguridad y firma del profesional:]
#v(4pt)
#box(width: 100%, height: 3.1cm, stroke: 0.5pt + rgb("#9CA3AF"))[]


#pagebreak()
#set page(
  paper: "a4",
  flipped: false,
  margin: (top: 20mm, bottom: 19mm, left: 22mm, right: 22mm),
  header: context {
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [APÉNDICE D · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  },
  footer: context {
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }
)

#set text(font: ("Source Serif 4", "Georgia"), size: 9.2pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.68em, spacing: 0.72em, justify: true)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.0pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.50em)

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[APÉNDICE D · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS]
#v(2pt)
#text(font: ("Source Serif 4", "Georgia"), size: 14.5pt, weight: "bold", fill: rgb("#111827"))[Dossier Ético CEISH / IRB, Guiones Clínicos y Directorio de Crisis]
#v(3pt)
#text(size: 8.6pt, style: "italic", fill: rgb("#374151"))[Documentación lista para adjuntar en solicitudes ante Comités de Ética de Investigación en Seres Humanos (CEISH / IRB) y para uso directo en consulta clínica.]
#v(9pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[1. Carta de respaldo legal y psicométrico para Comités de Ética (CEISH / IRB)]
#v(4pt)
#box(width: 100%, stroke: (left: 1.8pt + rgb("#111827"), top: 0.45pt + rgb("#D1D5DB"), right: 0.45pt + rgb("#D1D5DB"), bottom: 0.45pt + rgb("#D1D5DB")), fill: rgb("#F8F9FA"), inset: 9pt)[
  #set par(justify: false, leading: 0.66em)
  #text(size: 8.7pt)[
    *A quien corresponda (Comité de Ética de Investigación en Seres Humanos):* #linebreak()
    Se deja constancia documental de que los instrumentos *PHQ-9* (Kroenke, Spitzer y Williams, 2001), *PHQ-8* (Kroenke et al., 2009), *GAD-7* (Spitzer et al., 2006) y su puntuación combinada *PHQ-ADS* (Kroenke et al., 2016) fueron autorizados por *Pfizer Inc.* el 21 de julio de 2010 para uso libre sin permiso ni regalías (manteniendo Pfizer Inc. la titularidad formal de derechos de autor) bajo el aviso literal: _"Copyright © Pfizer Inc. All rights reserved. No permission required to reproduce, translate, display or distribute."_ En consecuencia, su empleo en tesis, ensayos clínicos, atención primaria y encuestas poblacionales no requiere pago de licencias ni autorizaciones comerciales. #linebreak()
    #v(4pt)
    La presente edición técnica hispanohablante (BIVEC-MT-02, BIVEC Open Lab, v1.0, 2026) cuenta con evidencia verificable sobre *275.908* protocolos oficiales, invarianza escalar categórica `WLSMV` comprobada, códigos *LOINC / HL7 FHIR R4* y protocolo estricto de seguridad para el Ítem 9. Cuando la investigación no disponga de personal clínico de respuesta inmediata en encuestas anónimas masivas, el equipo investigador se compromete a utilizar la versión *PHQ-8* (validada como diagnósticamente equivalente por Wu et al., 2020) o a implementar activación automática de líneas de apoyo locales ante cualquier respuesta positiva en el Ítem 9.
  ]
]
#v(10pt)

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[2. Cuatro guiones clínicos anti-nocebo para devolución verbal]
#v(4pt)
Estos cuatro guiones comunican resultados sin inducir etiquetas diagnósticas prematuras ni efecto nocebo, respetando los límites psicométricos del cribado.

#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion A. Puntuación mínima o leve (0 a 9, sin marca en Ítem 9):* "Estas respuestas muestran que en las últimas dos semanas ha tenido pocas molestias o molestias manejables en su estado de ánimo y tranquilidad. Este cuestionario no es un examen que se aprueba o reprueba, sino una fotografía breve de cómo se ha sentido recientemente para acompañarle mejor."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion B. Cribado positivo (≥ 10) sin convertirlo en diagnóstico:* "Sus respuestas indican que en las últimas dos semanas ha estado cargando con un nivel importante de malestar emocional o cansancio. Esto no significa automáticamente que tenga un trastorno psiquiátrico, porque un cuestionario breve nunca hace un diagnóstico por sí solo; es una señal útil para que ahora conversemos con calma sobre lo que está viviendo, su sueño, su salud física y qué apoyos le servirían más."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.6pt + rgb("#111827")), fill: rgb("#F3F4F6"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion C · Prioridad clínica ante Ítem 9 ≥ 1 (incluso con puntaje total bajo):* "Gracias por responder con honestidad esta última pregunta. Veo que en estos días ha pasado por pensamientos de que estaría mejor muerto o de hacerse daño. Quiero que sepa que no está solo con eso y que me importa su seguridad. Vamos a tomarnos unos minutos tranquilos para entender qué tan frecuentes son esas ideas, si existe algún plan concreto y acordar juntos una red de apoyo y protección."]
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: (left: 9pt, right: 8pt, y: 6.5pt))[
    #set par(justify: false, leading: 0.64em)
    #text(size: 8.7pt)[*Guion D. Devolución de seguimiento longitudinal (cambio real frente a fluctuación):* "Si comparamos sus respuestas de hoy con las de hace cuatro semanas, observamos una reducción real y medible de los síntomas que va más allá de las variaciones normales de un mal día. Cuando los cambios se miden en pocos días pueden oscilar por cansancio puntual, pero la tendencia sostenida nos confirma que las estrategias que está aplicando están dando resultado."]
  ]
]

#pagebreak()

#text(font: ("IBM Plex Sans", "Inter"), size: 9.6pt, weight: "semibold")[3. Directorio verificado de líneas gratuitas de prevención y crisis (10 países, 2026)]
#v(3pt)
#text(size: 8.5pt, style: "italic", fill: rgb("#374151"))[Verificar periódicamente la vigencia local antes de imprimir materiales institucionales. Ante riesgo inminente para la vida, activar siempre el número nacional de emergencias.]
#v(7pt)
#table(
  columns: (2.25cm, 4.15cm, 2.75cm, 1fr, 1.55cm),
  inset: (x: 4.5pt, y: 5.0pt),
  stroke: none,
  align: (left, left, left, left, center),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + rgb("#111827")),
    [*País*], [*Servicio oficial*], [*Teléfono*], [*Horario y cobertura*], [*Urgencias*],
    table.hline(stroke: 0.5pt + rgb("#111827")),
  ),
  [*Ecuador*], [Línea 171 (Opción 6) · MSP / ECU 911], [*171 opc. 6 / 911*], [Gratuita nacional / 24/7 emergencias], [*911*],
  [*México*], [Línea de la Vida (CONASAMA)], [*800 911 2000*], [24/7, gratuita y confidencial], [*911*],
  [*España*], [Línea 024 (Ministerio de Sanidad)], [*024*], [24/7, gratuita y confidencial], [*112*],
  [*Colombia*], [Línea 106 / Línea 192 (Opción 4)], [*106 / 192 opc. 4*], [24/7 gratuita (WhatsApp Bogotá: 300 754 8933)], [*123*],
  [*Argentina*], [Línea 135 / Línea Nacional de Salud Mental], [*135 / 0800-345-1435*], [24/7, gratuita y confidencial], [*911*],
  [*Chile*], [Línea de Prevención del Suicidio (MINSAL)], [*\*4141*], [24/7, gratuita desde celulares y fijos], [*131*],
  [*Perú*], [Línea 113 Salud (Opción 5, MINSA)], [*113 opc. 5*], [24/7 gratuita (WhatsApp: 955 557 000)], [*106*],
  [*Uruguay*], [Línea de Prevención del Suicidio (MSP/ASSE)], [*0800 0767 / \*0767*], [24/7, gratuita y confidencial], [*911*],
  [*Costa Rica*], [Línea Aquí Estoy / Sistema 9-1-1], [*800-273-7869 / 911*], [L-V 14-22h, Sáb 9-16h / 911 24/7], [*911*],
  [*Estados Unidos (Español)*], [Línea 988 de Prevención del Suicidio y Crisis], [*988 (SMS: AYUDA al 988)*], [24/7, gratuita en español], [*911*],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(12pt)
#box(width: 100%, stroke: (left: 2.2pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: 8pt)[
  #set par(justify: false, leading: 0.64em)
  #text(size: 8.4pt)[*Nota ética sobre contraindicaciones absolutas:* BIVEC Open Lab prohíbe el uso del PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en procesos de selección de personal, evaluaciones laborales punitivas o peritajes forenses de alto riesgo. Su transparencia facial permite simulación y disimulación deliberada, por lo que su validez se restringe a cribado clínico, investigación científica y monitoreo terapéutico colaborativo.]
]


