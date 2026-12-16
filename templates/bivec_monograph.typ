// ==============================================================================
// templates/bivec_monograph.typ
// Plantilla Editorial Monográfica Única — BIVEC Open Lab (Estándar BIVEC-STD-01)
// Monocromática atemporal · A4 (25/24/26/26 mm) · Source Serif 4 + IBM Plex Sans
// Tablas Booktabs APA 7 · Cero barras bajo H1 · Cero colores decorativos de IA
// ==============================================================================

#let ink        = rgb("#111827")
#let ink-sec    = rgb("#374151")
#let ink-muted  = rgb("#52525B")
#let rule-light = rgb("#D1D5DB")
#let paper-tint = rgb("#F8F9FA")
#let tint-mid   = rgb("#F3F4F6")

#let font-serif = ("Source Serif 4", "Libertinus Serif", "Georgia")
#let font-sans  = ("IBM Plex Sans", "Inter", "Segoe UI")
#let font-mono  = ("IBM Plex Mono", "Consolas")

#let bivec-manual(
  code: "BIVEC-MT-02 · PHQ-GAD-ES",
  short-title: "ESCALAS DE DEPRESIÓN Y ANSIEDAD PHQ-9 Y GAD-7 EN ESPAÑOL",
  version: "1.0",
  year: "2026",
  doi-footer: "BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional",
  lang: "es",
  body
) = {
  set page(
    paper: "a4",
    margin: (top: 25mm, bottom: 24mm, left: 26mm, right: 26mm),
    header: context {
      if counter(page).get().first() > 1 {
        set text(font: font-sans, size: 7.3pt, fill: ink-muted, tracking: 0.45pt)
        grid(
          columns: (1fr, auto),
          [#short-title],
          [#code]
        )
        v(3pt)
        line(length: 100%, stroke: 0.35pt + rule-light)
      }
    },
    footer: context {
      if counter(page).get().first() > 1 {
        line(length: 100%, stroke: 0.35pt + rule-light)
        v(3pt)
        set text(font: font-sans, size: 7.4pt, fill: ink-muted)
        grid(
          columns: (1fr, auto),
          [#doi-footer],
          text(fill: ink, weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
        )
      }
    }
  )

  set text(font: font-serif, size: 10pt, fill: ink, lang: lang)
  set par(leading: 0.78em, spacing: 1.02em, justify: true)
  set heading(numbering: "1.1")

  show raw: set text(font: font-mono, size: 8.1pt)
  show table: set text(font: font-sans, size: 8.1pt, number-width: "tabular", hyphenate: false)
  show table.cell: set par(justify: false, leading: 0.56em)

  // H1: Capítulo editorial limpio — SIN barra horizontal debajo
  show heading.where(level: 1): it => {
    v(20pt, weak: true)
    block(sticky: true, below: 11pt)[
      #if it.numbering != none [
        #text(font: font-sans, size: 7.6pt, weight: "semibold", fill: ink-muted, tracking: 1.2pt)[
          CAPÍTULO #counter(heading).display()
        ]
        #v(2pt)
      ]
      #text(font: font-serif, size: 15.2pt, weight: "bold", fill: ink)[#it.body]
    ]
  }

  // H2: Sección limpia en IBM Plex Sans SemiBold con aire claro sobre el primer párrafo
  show heading.where(level: 2): it => {
    v(17pt, weak: true)
    block(sticky: true, below: 8.5pt)[
      #text(font: font-sans, size: 10.8pt, weight: "semibold", fill: ink)[#it]
    ]
  }

  // H3: Subsección en Source Serif 4 Bold Italic
  show heading.where(level: 3): it => {
    v(10pt, weak: true)
    block(sticky: true, below: 4pt)[
      #text(font: font-serif, size: 9.9pt, weight: "bold", style: "italic", fill: ink-sec)[#it]
    ]
  }

  body
}

// Separador discreto de Parte (Parte I, Parte II, Parte III — limpio sin línea corta flotante)
#let part-opener(label, title, subtitle) = {
  pagebreak(weak: true)
  v(14pt)
  block(sticky: true, below: 14pt)[
    #text(font: font-sans, size: 8.0pt, weight: "semibold", fill: ink-muted, tracking: 1.4pt)[#upper(label)]
    #v(4pt)
    #text(font: font-serif, size: 17.5pt, weight: "bold", fill: ink)[#title]
    #v(4pt)
    #text(font: font-serif, size: 10.2pt, style: "italic", fill: ink-sec)[#subtitle]
  ]
}

// Encabezado APA 7 para tablas (siempre encima, sticky, nunca bloquea el flujo de página)
#let table-caption(num, title) = block(sticky: true, above: 11pt, below: 4pt)[
  #text(font: font-sans, size: 8.8pt, weight: "bold", fill: ink)[Tabla #num]
  #v(1.5pt)
  #set par(justify: false, leading: 0.60em)
  #text(font: font-serif, size: 9.0pt, style: "italic", fill: ink-sec)[#title]
]

// Nota al pie de tabla
#let table-note(body) = block(above: 4pt, below: 11pt)[
  #set text(font: font-serif, size: 7.9pt, fill: ink-muted)
  #set par(justify: false, leading: 0.62em)
  _Nota._ #body
]

// Figura científica APA 7 limpia (sin recuadro externo, leyenda correlativa sobria)
#let bivec-figure(img-path, num, title, note: none, width: 100%) = block(
  breakable: false,
  above: 11pt,
  below: 13pt,
)[
  #align(center)[#image(img-path, width: width)]
  #v(4pt)
  #set text(font: font-serif, size: 8.2pt, fill: ink-sec)
  #set par(justify: false, leading: 0.64em)
  #text(font: font-sans, weight: "bold", fill: ink)[Figura #num.] #title
  #if note != none [
    #h(4pt) _Nota._ #note
  ]
]

// Recuadro editorial monocromático (nunca colores chillones)
#let note-box(title, body, clinical-alert: false) = block(
  breakable: false,
  width: 100%,
  above: 9pt,
  below: 11pt,
  inset: (left: 10pt, right: 9pt, top: 8pt, bottom: 8pt),
  fill: paper-tint,
  stroke: (left: (if clinical-alert { 2.6pt } else { 1.6pt }) + ink),
)[
  #text(font: font-sans, size: 8.6pt, weight: "bold", fill: ink)[#title]
  #v(3pt)
  #set text(font: font-serif, size: 9.1pt, fill: ink)
  #set par(leading: 0.72em, spacing: 0.68em, justify: false)
  #body
]

// Cápsula de traducción práctica ("En la práctica:") al inicio de cada bloque de la Parte II (sin barra vertical bajo títulos)
#let in-practice(body) = block(
  breakable: false,
  width: 100%,
  above: 5pt,
  below: 12pt,
  inset: (x: 8pt, y: 6.5pt),
  fill: paper-tint,
  stroke: (y: 0.45pt + rule-light),
)[
  #set text(font: font-serif, size: 9.1pt, fill: ink-sec)
  #set par(leading: 0.72em, justify: false)
  #text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink)[En la práctica: ] #body
]
