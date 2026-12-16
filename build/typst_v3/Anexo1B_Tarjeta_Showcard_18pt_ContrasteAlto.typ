
#set document(title: "Apéndice B: Tarjeta Visual de Respuesta Showcard 18+ pt (PHQ-9 y GAD-7)", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", flipped: true, margin: (top: 14mm, bottom: 12mm, left: 16mm, right: 16mm))

#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 18pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.55em, justify: false)

#align(center)[
  #text(size: 11.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[BIVEC OPEN LAB · ANEXO 1B (APÉNDICE B) · TARJETA VISUAL DE RESPUESTA (SHOWCARD 18+ PT)]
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

