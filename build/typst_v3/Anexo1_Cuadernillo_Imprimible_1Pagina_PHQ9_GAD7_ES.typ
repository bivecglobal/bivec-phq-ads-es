
#set document(title: "Apéndice A: Cuadernillo Imprimible PHQ-9 y GAD-7 en Español (1 Página)", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", margin: (top: 12.5mm, bottom: 11.5mm, left: 14.5mm, right: 14.5mm))

#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.8pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.52em, spacing: 0.55em, justify: false)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.6pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.48em)

#grid(
  columns: (1fr, auto),
  align: (left + horizon, right + horizon),
  [
    #text(size: 7.2pt, weight: "semibold", fill: rgb("#52525B"), tracking: 0.7pt)[BIVEC OPEN LAB · ANEXO 1 (APÉNDICE A) · CUADERNILLO IMPRIMIBLE (HOJA ÚNICA A4)]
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

