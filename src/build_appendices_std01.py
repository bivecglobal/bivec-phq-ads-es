"""
src/build_appendices_std01.py
Single-Source-of-Truth BIVEC-STD-01 Monochrome B&W Printable Appendices Module.
Generates high-craft Oxford/APA/TEA printable field appendices (100% monochrome B&W,
hospital photocopy AAA contrast, Source Serif 4 + IBM Plex Sans + IBM Plex Mono,
exact Pfizer Inc. 2010 retained-copyright free-use legal wording, exact Cali 2022
face-to-face labels, live stats from lock/psychometric_results.lock.json):
  - get_integrated_appendices_typst(lock, spec): embeds Apendices A-D as Parte III
    inside output/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf.
  - compile_all_standalone_appendices(): compiles the 4 standalone PDFs in output/:
      1. Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES.pdf  (EXACTLY 1 page A4)
      2. Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto.pdf        (EXACTLY 1 page A4 landscape)
      3. Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID.pdf  (EXACTLY 2 pages A4)
      4. Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis.pdf       (EXACTLY 2 pages A4)
"""
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import typst

ROOT = Path(__file__).resolve().parents[1]
FONTS_DIR = ROOT / "assets" / "fonts"
BUILD = ROOT / "build" / "typst_v3"
OUT = ROOT / "output"
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def fd(x, d: int = 2) -> str:
    q = Decimal(10) ** (-d)
    val = Decimal(str(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    if val == 0:
        val = Decimal(0).quantize(q)
    return f"{val:f}".replace(".", ",")


def fi(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def esc(s: str) -> str:
    return (
        str(s)
        .replace("\\", "\\\\")
        .replace("#", "\\#")
        .replace("$", "\\$")
        .replace("@", "\\@")
        .replace("<", "\\<")
        .replace(">", "\\>")
        .replace("*", "\\*")
        .replace("_", "\\_")
        .replace("—", ", ")
    )


FONT_DEFS = """
#let ink        = rgb("#111827")
#let ink-sec    = rgb("#374151")
#let ink-muted  = rgb("#52525B")
#let rule-light = rgb("#D1D5DB")
#let paper-tint = rgb("#F8F9FA")
#let tint-mid   = rgb("#F3F4F6")
#let font-serif = ("Source Serif 4", "Libertinus Serif", "Georgia")
#let font-sans  = ("IBM Plex Sans", "Inter", "Segoe UI")
#let font-mono  = ("IBM Plex Mono", "Consolas")
"""


def _apendice_a_body(spec: dict, integrated: bool = False) -> str:
    kicker = (
        "BIVEC OPEN LAB · APÉNDICE A · CUADERNILLO IMPRIMIBLE (HOJA ÚNICA A4)"
        if integrated
        else "BIVEC OPEN LAB · ANEXO 1 (APÉNDICE A) · CUADERNILLO IMPRIMIBLE (HOJA ÚNICA A4)"
    )
    phq_rows = []
    for it in spec["phq9"]["items"]:
        # Patient-facing booklet: keep all 9 items visually identical to avoid fear/demand bias on Item 9!
        phq_rows.append(
            f'    [*{it["num"]}*], [{esc(it["text_es"])}], [0], [1], [2], [3],'
        )

    gad_rows = []
    for it in spec["gad7"]["items"]:
        gad_rows.append(
            f'    [*{it["num"]}*], [{esc(it["text_es"])}], [0], [1], [2], [3],'
        )

    cb = '#box(width: 7.4pt, height: 7.4pt, stroke: 0.65pt + rgb("#111827"), baseline: 1.2pt)[]#h(3pt)'
    return f"""
#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.8pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.52em, spacing: 0.55em, justify: false)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.6pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.48em)

#grid(
  columns: (1fr, auto),
  align: (left + horizon, right + horizon),
  [
    #text(size: 7.2pt, weight: "semibold", fill: rgb("#52525B"), tracking: 0.7pt)[{kicker}]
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
    top: if y == 0 {{ 1.0pt + rgb("#111827") }} else {{ 0.35pt + rgb("#D1D5DB") }},
    bottom: 0.35pt + rgb("#D1D5DB"),
    left: none,
    right: if x >= 1 and x < 5 {{ 0.35pt + rgb("#E5E7EB") }} else {{ none }},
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
{chr(10).join(phq_rows)}
  table.hline(stroke: 0.95pt + rgb("#111827")),
)
#v(5.5pt)
#box(width: 100%, stroke: 0.55pt + rgb("#9CA3AF"), inset: (x: 6pt, y: 5pt))[
  #text(size: 8.1pt)[*Pregunta adicional:* Si marcó alguno de los problemas anteriores, ¿qué tanta dificultad le han dado para hacer su trabajo, las tareas del hogar o llevarse bien con otras personas?]
  #v(4pt)
  #text(size: 8.2pt)[{cb} 0 No ha sido difícil #h(12pt) {cb} 1 Un poco difícil #h(12pt) {cb} 2 Muy difícil #h(12pt) {cb} 3 Extremadamente difícil]
]
#v(8pt)

#text(size: 8.9pt, weight: "bold", fill: rgb("#111827"))[PARTE B · GAD-7] #h(4pt) #text(size: 8.3pt, style: "italic", fill: rgb("#374151"))[Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?]
#v(3.5pt)
#table(
  columns: (0.82cm, 1fr, 1.05cm, 1.05cm, 1.05cm, 1.05cm),
  inset: (x: 4.5pt, y: 4.5pt),
  stroke: (x, y) => (
    top: if y == 0 {{ 1.0pt + rgb("#111827") }} else {{ 0.35pt + rgb("#D1D5DB") }},
    bottom: 0.35pt + rgb("#D1D5DB"),
    left: none,
    right: if x >= 1 and x < 5 {{ 0.35pt + rgb("#E5E7EB") }} else {{ none }},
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
{chr(10).join(gad_rows)}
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
"""


def _apendice_b_body(integrated: bool = False) -> str:
    kicker = (
        "BIVEC OPEN LAB · APÉNDICE B · TARJETA VISUAL DE RESPUESTA (SHOWCARD PARA ENTREVISTA Y ADULTO MAYOR)"
        if integrated
        else "BIVEC OPEN LAB · ANEXO 1B (APÉNDICE B) · TARJETA VISUAL DE RESPUESTA (SHOWCARD 18+ PT)"
    )
    return f"""
#set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 18pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.55em, justify: false)

#align(center)[
  #text(size: 11.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[{kicker}]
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
    top: if y == 0 {{ 1.8pt + rgb("#111827") }} else {{ 0.8pt + rgb("#374151") }},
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
"""


def _apendice_c_body(lock: dict, spec: dict, integrated: bool = False) -> str:
    rci = lock["bayesian_rci_mcid_montecarlo_multiverse"]["rci_stratified"]
    cw_all = lock["norms_lifespan_who5_drift"]["crosswalk_phq8_who5_spain"]
    cw, cw23, cw25 = cw_all["2023_2025_combined"], cw_all["2023"], cw_all["2025"]
    eap_p = {r["raw"]: r for r in lock["irt_grm_eap_personfit"]["phq9_ENDES_PE_2025"]["eap_sum_table"]}
    eap_g = {r["raw"]: r for r in lock["irt_grm_eap_personfit"]["gad7_NHIS_US_ES"]["eap_sum_table"]}
    pro_p = {r["raw"]: r["promis_t"] for r in spec["phq9"]["prosetta_promis_crosswalk"]}
    pro_g = {r["raw"]: r["promis_t"] for r in spec["gad7"]["prosetta_promis_crosswalk"]}

    ref_pairs = [
        (0, "Mínima", 0, "Mínima"),
        (5, "Leve", 5, "Leve"),
        (10, "Moderada", 10, "Moderada"),
        (13, "Moderada", 13, "Moderada"),
        (14, "Moderada", 15, "Severa"),
        (15, "Mod. Sev.", 18, "Severa"),
        (20, "Severa", 21, "Severa"),
    ]
    ref_rows = []
    for ps, pb, gs, gb in ref_pairs:
        ep, eg = eap_p[ps], eap_g[gs]
        ref_rows.append(
            f'  [*{ps}*], [{fd(pro_p[ps], 1)}], [{fd(ep["theta_eap"], 2)}], [{fd(ep["se_theta"], 2)}], [{pb}], '
            f'[*{gs}*], [{fd(pro_g[gs], 1)}], [{fd(eg["theta_eap"], 2)}], [{fd(eg["se_theta"], 2)}], [{gb}],'
        )

    n_cw_str = fi(cw["n_valid_both"])
    auc_str = fd(cw["weighted_auc_who5_for_phq8_ge10"], 4)
    sens50 = fd(cw["cutoff_le50"]["sensitivity"], 1)
    spec50 = fd(cw["cutoff_le50"]["specificity"], 1)
    lr50 = fd(cw["cutoff_le50"]["lr_pos"], 2)
    spec28 = fd(cw["cutoff_le28"]["specificity"], 1)
    eq23 = int(cw23["equipercentile_anchors"]["who5_equiv_phq8_10"])
    eq25 = int(cw25["equipercentile_anchors"]["who5_equiv_phq8_10"])
    eqc = int(cw["equipercentile_anchors"]["who5_equiv_phq8_10"])

    kicker = "APÉNDICE C · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D" if integrated else "ANEXO 2 (APÉNDICE C) · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D"

    return f"""
#set text(font: ("Source Serif 4", "Georgia"), size: 9.0pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.62em, spacing: 0.65em, justify: false)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 7.9pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.48em)

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[{kicker}]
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
      *Cuadrante:* #cb Q1 (\\<10/\\<10) · #cb Q2 Dep. pura · #cb Q3 Ans. pura · #cb Q4 Mixta (≥10/≥10). #linebreak()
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
      *Conducta ante Ítem 9 ≥ 1 (aunque PHQ-8 \\< 10):* #cb Entrevista C-SSRS · #cb Plan seguridad · #cb Derivación. #linebreak()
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
{chr(10).join(ref_rows)}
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
    top: if y == 0 {{ 1.0pt + rgb("#111827") }} else {{ 0.35pt + rgb("#D1D5DB") }},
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
  [PHQ-9 Perú Adultos (ENDES 2025, CAPI)], [{fd(rci["phq9_ENDES_PE_2025"]["sd"], 2)}], [{fd(rci["phq9_ENDES_PE_2025"]["omega_local"], 3)}], [{rci["phq9_ENDES_PE_2025"]["rci95_omega_pts"]}~pts], [{rci["phq9_ENDES_PE_2025"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 5~pts y ≥ 20~%],
  [PHQ-9 Colombia Adultos (Cali 2022, cara a cara)], [{fd(rci["phq9_CALI_ADULT"]["sd"], 2)}], [{fd(rci["phq9_CALI_ADULT"]["omega_local"], 3)}], [{rci["phq9_CALI_ADULT"]["rci95_omega_pts"]}~pts], [{rci["phq9_CALI_ADULT"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 6–7~pts y ≥ 20~%],
  [GAD-7 EE. UU. Español (NHIS, CAPI)], [{fd(rci["gad7_NHIS_US_ES"]["sd"], 2)}], [{fd(rci["gad7_NHIS_US_ES"]["omega_local"], 3)}], [{rci["gad7_NHIS_US_ES"]["rci95_omega_pts"]}~pts], [{rci["gad7_NHIS_US_ES"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 3–4~pts y ≥ 20~%],
  [GAD-7 Colombia Adultos (Cali 2022, cara a cara)], [{fd(rci["gad7_CALI_ADULT"]["sd"], 2)}], [{fd(rci["gad7_CALI_ADULT"]["omega_local"], 3)}], [{rci["gad7_CALI_ADULT"]["rci95_omega_pts"]}~pts], [{rci["gad7_CALI_ADULT"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 6–7~pts y ≥ 20~%],
  [GAD-7 Universitarios (Autoinf. digital)], [{fd(rci["gad7_CALI_UNIV"]["sd"], 2)}], [{fd(rci["gad7_CALI_UNIV"]["omega_local"], 3)}], [{rci["gad7_CALI_UNIV"]["rci95_omega_pts"]}~pts], [{rci["gad7_CALI_UNIV"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 5–6~pts y ≥ 20~%],
  [PHQ-ADS-16 Adultos (Cali 2022, cara a cara)], [{fd(rci["ads16_CALI_ADULT"]["sd"], 2)}], [{fd(rci["ads16_CALI_ADULT"]["omega_local"], 3)}], [{rci["ads16_CALI_ADULT"]["rci95_omega_pts"]}~pts], [{rci["ads16_CALI_ADULT"]["rci95_rtt_pts"]}~pts], [Cambio ≥ 9–12~pts y ≥ 20~%],
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(8pt)

#box(width: 100%, stroke: (left: 1.8pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: 7.5pt)[
  #text(font: ("IBM Plex Sans", "Inter"), weight: "bold", size: 8.3pt)[Anclaje rápido WHO-5 ↔ PHQ-8 (INE España ESdE 2023 + 2025, n = {n_cw_str}, AUC = {auc_str})]
  #v(3pt)
  #text(size: 8.2pt)[Si el servicio emplea el Índice de Bienestar WHO-5 (0–100) como cribado inicial positivo, la equivalencia equipercentil del corte *PHQ-8 ≥ 10* se sitúa en *WHO-5 = {eqc}* ({eq23} en ESdE 2023 y {eq25} en ESdE 2025 por cambio parcial de modo). El umbral clásico *WHO-5 ≤ 50* presenta sensibilidad combinada del *{sens50} %* y especificidad del *{spec50} %* (LR+ = {lr50}); *WHO-5 ≤ 28* alcanza especificidad del *{spec28} %*.]
]
#v(10pt)
#text(font: ("IBM Plex Sans", "Inter"), size: 8.4pt, weight: "semibold")[Notas clínicas, plan de seguridad y firma del profesional:]
#v(4pt)
#box(width: 100%, height: 3.1cm, stroke: 0.5pt + rgb("#9CA3AF"))[]
"""


def _apendice_d_body(lock: dict, spec: dict, integrated: bool = False) -> str:
    n_tot = fi(lock["inventory_summary"]["total_hispanic_protocols_analyzed"])
    helplines = []
    for h in spec["crisis_helplines_2026"]:
        helplines.append(
            f'  [*{esc(h["country"])}*], [{esc(h["name"])}], [*{esc(h["phone"])}*], [{esc(h["schedule"])}], [*{esc(h["emergency"])}*],'
        )
    kicker = "APÉNDICE D · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS" if integrated else "ANEXO 3 (APÉNDICE D) · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS"

    return f"""
#set text(font: ("Source Serif 4", "Georgia"), size: 9.2pt, fill: rgb("#111827"), lang: "es")
#set par(leading: 0.68em, spacing: 0.72em, justify: true)
#show table: set text(font: ("IBM Plex Sans", "Inter", "Segoe UI"), size: 8.0pt, number-width: "tabular", hyphenate: false)
#show table.cell: set par(justify: false, leading: 0.50em)

#text(font: ("IBM Plex Sans", "Inter"), size: 7.5pt, weight: "semibold", fill: rgb("#52525B"), tracking: 1.0pt)[{kicker}]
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
    La presente edición técnica hispanohablante (BIVEC-MT-02, BIVEC Open Lab, v1.0, 2026) cuenta con evidencia verificable sobre *{n_tot}* protocolos oficiales, invarianza escalar categórica `WLSMV` comprobada, códigos *LOINC / HL7 FHIR R4* y protocolo estricto de seguridad para el Ítem 9. Cuando la investigación no disponga de personal clínico de respuesta inmediata en encuestas anónimas masivas, el equipo investigador se compromete a utilizar la versión *PHQ-8* (validada como diagnósticamente equivalente por Wu et al., 2020) o a implementar activación automática de líneas de apoyo locales ante cualquier respuesta positiva en el Ítem 9.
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
{chr(10).join(helplines)}
  table.hline(stroke: 1.0pt + rgb("#111827")),
)
#v(12pt)
#box(width: 100%, stroke: (left: 2.2pt + rgb("#111827")), fill: rgb("#F8F9FA"), inset: 8pt)[
  #set par(justify: false, leading: 0.64em)
  #text(size: 8.4pt)[*Nota ética sobre contraindicaciones absolutas:* BIVEC Open Lab prohíbe el uso del PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en procesos de selección de personal, evaluaciones laborales punitivas o peritajes forenses de alto riesgo. Su transparencia facial permite simulación y disimulación deliberada, por lo que su validez se restringe a cribado clínico, investigación científica y monitoreo terapéutico colaborativo.]
]
"""


def get_integrated_appendices_typst(lock: dict, spec: dict) -> str:
    """Returns Parte III Typst fragment embedding Apendices A, B, C, D seamlessly inside the Master PDF."""
    return f"""
// ==============================================================================
// PARTE III · APÉNDICES IMPRIMIBLES DE CAMPO (FUENTE ÚNICA DE VERDAD B/N)
// ==============================================================================
#pagebreak()
#set page(paper: "a4", flipped: false, margin: (top: 12.5mm, bottom: 11.5mm, left: 14.5mm, right: 14.5mm), header: none, footer: none)
{_apendice_a_body(spec, integrated=True)}

#pagebreak()
#set page(paper: "a4", flipped: true, margin: (top: 14mm, bottom: 12mm, left: 16mm, right: 16mm), header: none, footer: none)
{_apendice_b_body(integrated=True)}

#pagebreak()
#set page(
  paper: "a4",
  flipped: false,
  margin: (top: 19mm, bottom: 18mm, left: 20mm, right: 20mm),
  header: context {{
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [APÉNDICE C · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  }},
  footer: context {{
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }}
)
{_apendice_c_body(lock, spec, integrated=True)}

#pagebreak()
#set page(
  paper: "a4",
  flipped: false,
  margin: (top: 20mm, bottom: 19mm, left: 22mm, right: 22mm),
  header: context {{
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [APÉNDICE D · DOSSIER CEISH / IRB, GUIONES CLÍNICOS Y LÍNEAS DE CRISIS], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  }},
  footer: context {{
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }}
)
{_apendice_d_body(lock, spec, integrated=True)}
"""


def _compile_standalone(name: str, src: str) -> Path:
    tp = BUILD / f"{name}.typ"
    op = OUT / f"{name}.pdf"
    tp.write_text(src, encoding="utf-8")
    typst.compile(str(tp), output=str(op), root=str(ROOT), font_paths=[str(FONTS_DIR)])
    print(f"  >>> Compiled standalone {op.name} ({op.stat().st_size / 1024:.1f} KB)")
    return op


def compile_all_standalone_appendices():
    lock = json.loads((ROOT / "lock" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
    spec = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))

    # 1. Anexo 1 (Apendice A — 1 page A4)
    src_a = f"""
#set document(title: "Apéndice A: Cuadernillo Imprimible PHQ-9 y GAD-7 en Español (1 Página)", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", margin: (top: 12.5mm, bottom: 11.5mm, left: 14.5mm, right: 14.5mm))
{_apendice_a_body(spec, integrated=False)}
"""
    _compile_standalone("Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES", src_a)

    # 2. Anexo 1B (Apendice B — 1 page A4 landscape Showcard)
    src_b = f"""
#set document(title: "Apéndice B: Tarjeta Visual de Respuesta Showcard 18+ pt (PHQ-9 y GAD-7)", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", flipped: true, margin: (top: 14mm, bottom: 12mm, left: 16mm, right: 16mm))
{_apendice_b_body(integrated=False)}
"""
    _compile_standalone("Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto", src_b)

    # 3. Anexo 2 (Apendice C — 2 pages A4)
    src_c = f"""
#set document(title: "Apéndice C: Hoja de Perfil Clínico y Seguimiento Longitudinal 3D (PHQ-9 y GAD-7)", author: "Jaime Alexander Imbaquingo Castro")
#set page(
  paper: "a4",
  margin: (top: 19mm, bottom: 18mm, left: 20mm, right: 20mm),
  header: context {{
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [ANEXO 2 (APÉNDICE C) · HOJA DE PERFIL CLÍNICO Y SEGUIMIENTO 3D], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  }},
  footer: context {{
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }}
)
{_apendice_c_body(lock, spec, integrated=False)}
"""
    _compile_standalone("Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID", src_c)

    # 4. Anexo 3 (Apendice D — 2 pages A4)
    src_d = f"""
#set document(title: "Apéndice D: Dossier Ético CEISH / IRB, Guiones Clínicos y Líneas de Crisis", author: "Jaime Alexander Imbaquingo Castro")
#set page(
  paper: "a4",
  margin: (top: 20mm, bottom: 19mm, left: 22mm, right: 22mm),
  header: context {{
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.3pt, fill: rgb("#52525B"), tracking: 0.45pt)
    grid(columns: (1fr, auto), [ANEXO 3 (APÉNDICE D) · DOSSIER CEISH / IRB, GUIONES Y CRISIS], [BIVEC-MT-02 · PHQ-GAD-ES])
    v(3pt)
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
  }},
  footer: context {{
    line(length: 100%, stroke: 0.35pt + rgb("#D1D5DB"))
    v(3pt)
    set text(font: ("IBM Plex Sans", "Inter"), size: 7.4pt, fill: rgb("#52525B"))
    grid(
      columns: (1fr, auto),
      [BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
      text(fill: rgb("#111827"), weight: "semibold")[Página #counter(page).display() de #counter(page).final().first()]
    )
  }}
)
{_apendice_d_body(lock, spec, integrated=False)}
"""
    _compile_standalone("Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis", src_d)


if __name__ == "__main__":
    print("=== Compiling 4 Standalone BIVEC-STD-01 Monochrome Field Appendices ===")
    compile_all_standalone_appendices()
    print(">>> ALL 4 STANDALONE B&W APPENDICES COMPILED!")
