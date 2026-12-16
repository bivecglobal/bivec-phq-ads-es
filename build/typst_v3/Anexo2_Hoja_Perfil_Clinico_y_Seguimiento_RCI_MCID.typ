
#set document(title: "Apéndice C: Hoja de Perfil Clínico y Seguimiento Longitudinal 3D (PHQ-9 y GAD-7)", author: "Jaime Alexander Imbaquingo Castro")
#set page(
  paper: "a4",
  margin: (top: 19mm, bottom: 18mm, left: 20mm, right: 20mm),
  header: context {
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [ANEXO 2 (APÉNDICE C) · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D], [BIVEC-MT-02 · PHQ-GAD-ES])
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

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[ANEXO 2 (APÉNDICE C) · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D]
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

