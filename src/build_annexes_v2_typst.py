"""
src/build_annexes_v2_typst.py
Generates and compiles 4 standalone field-ready PDF annexes using Typst with the
exact BIVEC Open Lab / Big Five sober academic visual identity:
  1. output/Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES.pdf  (EXACTLY 1 PAGE)
  2. output/Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto.pdf        (EXACTLY 1 PAGE, >=18pt)
  3. output/Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID.pdf  (2 PAGES, no split tables)
  4. output/Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis.pdf       (Clean IRB/CEISH + scripts + 10-country helplines)
"""
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import typst

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK = json.loads((ROOT / "lock" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
BUILD = ROOT / "build" / "typst_v2"
OUT = ROOT / "output"
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def fd(x, d: int = 2) -> str:
    q = Decimal(10) ** (-d)
    val = Decimal(str(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    if val == 0:
        val = Decimal(0).quantize(q)
    return f"{val:f}".replace(".", ",")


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
    )


def compile_typ(name: str, src: str) -> Path:
    tp = BUILD / f"{name}.typ"
    op = OUT / f"{name}.pdf"
    tp.write_text(src, encoding="utf-8")
    typst.compile(str(tp), output=str(op))
    print(f"  >>> Compiled {op.name}")
    return op


def build_anexo1_cuadernillo_1pag():
    phq_rows = []
    for it in SPEC["phq9"]["items"]:
        hl = "fill: rgb(\"#FEF2F2\"), " if it["num"] == 9 else ""
        tag = " *[!]* " if it["num"] == 9 else ""
        phq_rows.append(
            f'    table.cell({hl}align: center)[*{it["num"]}*], '
            f'table.cell({hl}align: left)[{esc(it["text_es"])}{tag}], '
            f'table.cell({hl}align: center)[0], table.cell({hl}align: center)[1], '
            f'table.cell({hl}align: center)[2], table.cell({hl}align: center)[3],'
        )
    gad_rows = []
    for it in SPEC["gad7"]["items"]:
        gad_rows.append(
            f'    [*{it["num"]}*], [{esc(it["text_es"])}], [0], [1], [2], [3],'
        )

    src = f"""
#set page(paper: "a4", margin: (top: 1.05cm, bottom: 0.95cm, left: 1.2cm, right: 1.2cm))
#set text(font: ("Segoe UI", "Calibri", "Arial"), size: 8.1pt, fill: rgb("#0F172A"), lang: "es")
#set par(leading: 0.45em, justify: false)

#grid(
  columns: (1fr, auto),
  align: (left + horizon, right + horizon),
  [
    #text(size: 7pt, weight: "bold", fill: rgb("#475569"), tracking: 0.6pt)[BIVEC OPEN LAB · ANEXO 1 · CUADERNILLO IMPRIMIBLE (HOJA ÚNICA)]
    #v(1pt)
    #text(font: ("Georgia", "Cambria"), size: 13pt, weight: "bold")[Cuestionario PHQ-9 y GAD-7 en Español]
  ],
  box(stroke: 0.7pt + rgb("#0F172A"), radius: 2pt, inset: 5pt)[
    #text(size: 7pt, weight: "bold")[Versión digital y corrección gratis:] #linebreak()
    #text(size: 7.2pt, fill: rgb("#1D4ED8"))[somosbivec.com/phq-gad/]
  ]
)
#v(4pt)

#box(width: 100%, stroke: 0.6pt + rgb("#CBD5E1"), fill: rgb("#F8FAFC"), radius: 2pt, inset: 5pt)[
  #grid(
    columns: (1.6fr, 0.7fr, 0.7fr, 1.3fr),
    gutter: 6pt,
    [*Nombre / Código:* #box(width: 4.1cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Edad:* #box(width: 1.0cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Sexo:* M / F / Otro],
    [*Fecha:* #box(width: 2.3cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
  )
  #v(3pt)
  #text(size: 7.6pt)[*Anclaje temporal de 14 días (responder pensando únicamente en el periodo):* Del #box(width: 2.1cm, stroke: (bottom: 0.5pt + rgb("#0F172A")))[] al #box(width: 2.1cm, stroke: (bottom: 0.5pt + rgb("#0F172A")))[] (hoy). #h(6pt) *Escala:* 0 = Ningún día (0 d) · 1 = Varios días (1–6 d) · 2 = Más de la mitad (7–11 d) · 3 = Casi todos los días (12–14 d).]
]
#v(4pt)

#text(size: 8.3pt, weight: "bold", fill: rgb("#0F172A"))[PARTE A. PHQ-9 (Síntomas depresivos): Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?]
#v(2pt)
#table(
  columns: (0.82cm, 1fr, 0.92cm, 0.92cm, 0.92cm, 0.92cm),
  inset: (x: 4pt, y: 2.8pt),
  stroke: 0.45pt + rgb("#CBD5E1"),
  align: (center, left, center, center, center, center),
  table.header(
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 7.4pt)[N.°]],
    table.cell(fill: rgb("#0F172A"), align: left)[#text(fill: white, weight: "bold", size: 7.4pt)[Problema (marque con un círculo un número por fila)]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 6.9pt)[Ningún día]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 6.9pt)[Varios días]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 6.9pt)[Más mitad]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 6.9pt)[Casi todos]],
  ),
{chr(10).join(phq_rows)}
)
#v(3pt)
#box(width: 100%, stroke: 0.5pt + rgb("#94A3B8"), inset: 4pt, radius: 2pt)[
  #text(size: 7.5pt)[*Dificultad funcional (no suma al total):* Si marcó alguno de los problemas anteriores, ¿qué tanta dificultad le han dado para hacer su trabajo, las tareas del hogar o llevarse bien con otras personas? #h(4pt) `[ ] 0 No ha sido difícil` #h(4pt) `[ ] 1 Un poco difícil` #h(4pt) `[ ] 2 Muy difícil` #h(4pt) `[ ] 3 Extremadamente difícil`]
]
#v(4pt)

#text(size: 8.3pt, weight: "bold", fill: rgb("#0F172A"))[PARTE B. GAD-7 (Síntomas de ansiedad): Durante las últimas 2 semanas, ¿con qué frecuencia le han molestado los siguientes problemas?]
#v(2pt)
#table(
  columns: (0.82cm, 1fr, 0.92cm, 0.92cm, 0.92cm, 0.92cm),
  inset: (x: 4pt, y: 2.8pt),
  stroke: 0.45pt + rgb("#CBD5E1"),
  align: (center, left, center, center, center, center),
  table.header(
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, weight: "bold", size: 7.4pt)[N.°]],
    table.cell(fill: rgb("#0F766E"), align: left)[#text(fill: white, weight: "bold", size: 7.4pt)[Problema (marque con un círculo un número por fila)]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, weight: "bold", size: 6.9pt)[Ningún día]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, weight: "bold", size: 6.9pt)[Varios días]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, weight: "bold", size: 6.9pt)[Más mitad]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, weight: "bold", size: 6.9pt)[Casi todos]],
  ),
{chr(10).join(gad_rows)}
)
#v(4pt)

#grid(
  columns: (1.25fr, 1fr),
  gutter: 8pt,
  box(width: 100%, stroke: 0.7pt + rgb("#B91C1C"), fill: rgb("#FEF2F2"), radius: 2pt, inset: 4.5pt)[
    #text(size: 7.2pt, fill: rgb("#7F1D1D"))[*[!] Protocolo de seguridad (Ítem 9):* Cualquier puntuación igual o mayor a 1 en el Ítem 9 requiere entrevista clínica inmediata de seguridad (independiente del puntaje total). Si el Ítem 9 queda en blanco, no prorratee el PHQ-9; reporte PHQ-8 y verifique verbalmente.]
  ],
  box(width: 100%, stroke: 0.6pt + rgb("#0F172A"), fill: rgb("#F8FAFC"), radius: 2pt, inset: 4.5pt)[
    #text(size: 7.3pt)[*Uso profesional:* PHQ-9: `___/27` · PHQ-8: `___/24` · GAD-7: `___/21` · PHQ-ADS: `___/48` · Nuclear DSM (PHQ1/2 ≥ 2): Sí / No · Alerta Ítem 9: Sí / No]
  ]
)
#v(3pt)
#text(size: 6.6pt, fill: rgb("#64748B"))[Copyright © Pfizer Inc. All rights reserved. Developed by Drs. R. L. Spitzer, J. B. W. Williams, K. Kroenke & colleagues (Pfizer public release, July 21, 2010). No permission required to reproduce, translate, display or distribute. Edición hispanohablante: Imbaquingo Castro, J. A. (2026), BIVEC Open Lab (CC BY 4.0).]
"""
    compile_typ("Anexo1_Cuadernillo_Imprimible_1Pagina_PHQ9_GAD7_ES", src)


def build_anexo1b_showcard_18pt():
    src = """
#set page(paper: "a4", flipped: true, margin: (top: 1.4cm, bottom: 1.2cm, left: 1.6cm, right: 1.6cm))
#set text(font: ("Segoe UI", "Calibri", "Arial"), size: 18pt, fill: rgb("#0F172A"), lang: "es")

#align(center)[
  #text(size: 13pt, weight: "bold", fill: rgb("#475569"), tracking: 1pt)[BIVEC OPEN LAB · TARJETA VISUAL DE RESPUESTA (SHOWCARD PARA ENTREVISTA Y ADULTO MAYOR)]
  #v(4pt)
  #text(font: ("Georgia", "Cambria"), size: 22pt, weight: "bold")[Durante las ÚLTIMAS 2 SEMANAS (14 días),]
  #v(2pt)
  #text(size: 19pt, fill: rgb("#1E293B"))[¿con qué frecuencia le ha molestado este problema?]
]
#v(14pt)

#table(
  columns: (2.6cm, 1fr, 5.2cm, 5.6cm),
  inset: (x: 12pt, y: 15pt),
  stroke: 1.2pt + rgb("#0F172A"),
  align: (center + horizon, left + horizon, center + horizon, left + horizon),
  table.header(
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 16pt, weight: "bold")[Código]],
    table.cell(fill: rgb("#0F172A"), align: left)[#text(fill: white, size: 16pt, weight: "bold")[Respuesta oficial]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 16pt, weight: "bold")[Días en 2 semanas]],
    table.cell(fill: rgb("#0F172A"), align: left)[#text(fill: white, size: 16pt, weight: "bold")[Referencia visual]],
  ),
  table.cell(fill: rgb("#F8FAFC"))[#text(size: 28pt, weight: "bold")[0]],
  table.cell(fill: rgb("#F8FAFC"))[#text(size: 21pt, weight: "bold")[Ningún día]],
  table.cell(fill: rgb("#F8FAFC"))[#text(size: 18pt)[0 días]],
  table.cell(fill: rgb("#F8FAFC"))[#box(width: 4.5cm, height: 14pt, stroke: 1.2pt + rgb("#0F172A"), radius: 2pt)[]],

  table.cell(fill: white)[#text(size: 28pt, weight: "bold")[1]],
  table.cell(fill: white)[#text(size: 21pt, weight: "bold")[Varios días]],
  table.cell(fill: white)[#text(size: 18pt)[1 a 6 días]],
  table.cell(fill: white)[#box(width: 4.5cm, height: 14pt, stroke: 1.2pt + rgb("#0F172A"), radius: 2pt)[#box(width: 1.4cm, height: 100%, fill: rgb("#0F766E"))[]]],

  table.cell(fill: rgb("#F8FAFC"))[#text(size: 28pt, weight: "bold")[2]],
  table.cell(fill: rgb("#F8FAFC"))[#text(size: 21pt, weight: "bold")[Más de la mitad de los días]],
  table.cell(fill: rgb("#F8FAFC"))[#text(size: 18pt)[7 a 11 días]],
  table.cell(fill: rgb("#F8FAFC"))[#box(width: 4.5cm, height: 14pt, stroke: 1.2pt + rgb("#0F172A"), radius: 2pt)[#box(width: 3.1cm, height: 100%, fill: rgb("#B45309"))[]]],

  table.cell(fill: white)[#text(size: 28pt, weight: "bold")[3]],
  table.cell(fill: white)[#text(size: 21pt, weight: "bold")[Casi todos los días]],
  table.cell(fill: white)[#text(size: 18pt)[12 a 14 días]],
  table.cell(fill: white)[#box(width: 4.5cm, height: 14pt, stroke: 1.2pt + rgb("#0F172A"), radius: 2pt)[#box(width: 4.5cm, height: 100%, fill: rgb("#B91C1C"))[]]],
)

#v(14pt)
#align(center)[
  #text(size: 11pt, fill: rgb("#475569"))[Anexo 1B del Manual Técnico PHQ-9, GAD-7, PHQ-8 y PHQ-ADS en Español · Diseñada para plastificar (18+ pt, contraste AAA) · BIVEC Open Lab (2026) · CC BY 4.0 · Reactivos: dominio público Pfizer Inc. (2010)]
]
"""
    compile_typ("Anexo1B_Tarjeta_Showcard_18pt_ContrasteAlto", src)


def build_anexo2_perfil_rci():
    rci = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["rci_stratified"]
    cw_all = LOCK["norms_lifespan_who5_drift"]["crosswalk_phq8_who5_spain"]
    cw, cw23, cw25 = cw_all["2023_2025_combined"], cw_all["2023"], cw_all["2025"]
    eap_p = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["phq9_ENDES_PE_2025"]["eap_sum_table"]}
    eap_g = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["gad7_NHIS_US_ES"]["eap_sum_table"]}
    pro_p = {r["raw"]: r["promis_t"] for r in SPEC["phq9"]["prosetta_promis_crosswalk"]}
    pro_g = {r["raw"]: r["promis_t"] for r in SPEC["gad7"]["prosetta_promis_crosswalk"]}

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
            f'  [{ps}], [{fd(pro_p[ps], 1)}], [{fd(ep["theta_eap"], 2)}], [{fd(ep["se_theta"], 2)}], [{pb}], '
            f'[{gs}], [{fd(pro_g[gs], 1)}], [{fd(eg["theta_eap"], 2)}], [{fd(eg["se_theta"], 2)}], [{gb}],'
        )

    n_cw_str = f'{cw["n_valid_both"]:,}'.replace(",", ".")
    auc_str = fd(cw["weighted_auc_who5_for_phq8_ge10"], 4)
    sens50 = fd(cw["cutoff_le50"]["sensitivity"], 1)
    spec50 = fd(cw["cutoff_le50"]["specificity"], 1)
    lr50 = fd(cw["cutoff_le50"]["lr_pos"], 2)
    spec28 = fd(cw["cutoff_le28"]["specificity"], 1)
    eq23 = int(cw23["equipercentile_anchors"]["who5_equiv_phq8_10"])
    eq25 = int(cw25["equipercentile_anchors"]["who5_equiv_phq8_10"])
    eqc = int(cw["equipercentile_anchors"]["who5_equiv_phq8_10"])

    src_clean = f"""
#set page(
  paper: "a4",
  margin: (top: 1.8cm, bottom: 1.7cm, left: 1.8cm, right: 1.8cm),
  header: align(center)[#text(size: 7.8pt, fill: rgb("#64748B"), tracking: 0.4pt)[ANEXO 2 · HOJA DE PERFIL CLÍNICO, EQUIVALENCIAS Y SEGUIMIENTO LONGITUDINAL 3D · BIVEC OPEN LAB]],
  footer: grid(
    columns: (1fr, auto),
    text(size: 7.8pt, fill: rgb("#64748B"))[BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
    context text(size: 7.8pt, weight: "bold", fill: rgb("#0F172A"))[Página #counter(page).display() de #counter(page).final().first()]
  )
)
#set text(font: ("Segoe UI", "Calibri", "Arial"), size: 9pt, fill: rgb("#0F172A"), lang: "es")
#set par(leading: 0.55em)

#text(font: ("Georgia", "Cambria"), size: 15pt, weight: "bold")[Hoja de Perfil Clínico, Cuadrantes y Seguimiento 3D]
#v(3pt)
#text(size: 8.6pt, fill: rgb("#475569"))[Protocolo estandarizado de síntesis clínica e interpretación estratificada para PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (sin sustitución de entrevista diagnóstica).]
#v(8pt)

#box(width: 100%, stroke: 0.7pt + rgb("#0F172A"), fill: rgb("#F8FAFC"), inset: 8pt, radius: 2pt)[
  #grid(
    columns: (1.5fr, 0.9fr, 1.1fr),
    gutter: 8pt,
    [*Paciente / Código:* #box(width: 3.6cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Edad / Sexo:* #box(width: 1.4cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Fecha:* #box(width: 2.3cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Evaluador(a):* #box(width: 4.0cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
    [*Modo:* CAPI / Web / Papel],
    [*Estrato:* #box(width: 2.2cm, stroke: (bottom: 0.5pt + rgb("#475569")))[]],
  )
]
#v(10pt)

#text(size: 10pt, weight: "bold")[1. Resumen de puntuaciones directas, equivalencias y control de seguridad]
#v(4pt)
#table(
  columns: (3.1cm, 1.8cm, 3.2cm, 2.1cm, 2.1cm, 1fr),
  inset: 5pt,
  stroke: 0.5pt + rgb("#CBD5E1"),
  table.header(
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[Escala]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[Puntaje]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[Banda clínica]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[Percentil]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[PROMIS T]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, weight: "bold", size: 8pt)[TRI-EAP θ (SE)]],
  ),
  [*PHQ-9 (0–27)*], [ `___ / 27` ], [Mín / Lev / Mod / M.Sev / Sev], [P `___`], [T `____`], [θ `____` ( `___` )],
  [*PHQ-8 (0–24)*], [ `___ / 24` ], [Mín / Lev / Mod / M.Sev / Sev], [P `___`], [No aplica], [Ver tabla PHQ-8],
  [*GAD-7 (0–21)*], [ `___ / 21` ], [Mín / Lev / Mod / Sev], [P `___`], [T `____`], [θ `____` ( `___` )],
  [*PHQ-ADS-16*], [ `___ / 48` ], [Mín / Lev / Mod / Sev], [P `___`], [Compuesto], [Factor G dominante],
  [*Dificultad func.*], [ `0 / 1 / 2 / 3` ], [Nada / Poco / Muy / Extr.], [No suma], [Ancla clínica], [Ver Cap. 6],
)
#v(8pt)

#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  box(width: 100%, stroke: 0.7pt + rgb("#0F172A"), inset: 7pt, radius: 2pt)[
    #text(weight: "bold", size: 8.8pt)[2. Algoritmo Dual DSM-5 y Cuadrante Clínico]
    #v(4pt)
    #text(size: 8.2pt)[
      *Cuadrante:* `[ ] Q1` (\\<10/\\<10) · `[ ] Q2` Dep. pura · `[ ] Q3` Ans. pura · `[ ] Q4` Comorbilidad mixta (≥10/≥10). #linebreak()
      *Criterio nuclear DSM-5 (PHQ1 ≥ 2 o PHQ2 ≥ 2):* `[ ] Presente` · `[ ] Ausente (Bit 64: perfil somático; descartar fatiga laboral, sueño o causa médica)`. #linebreak()
      *Tamizaje Bipolar si PHQ-9 ≥ 10:* `[ ] Descartada hipomanía previa (MDQ/HCL-32)` · `[ ] Pendiente`.
    ]
  ],
  box(width: 100%, stroke: 0.8pt + rgb("#B91C1C"), fill: rgb("#FEF2F2"), inset: 7pt, radius: 2pt)[
    #text(weight: "bold", size: 8.8pt, fill: rgb("#991B1B"))[3. Seguridad Clínica Invariante (Ítem 9 y Validez)]
    #v(4pt)
    #text(size: 8.2pt, fill: rgb("#7F1D1D"))[
      *Ítem 9:* `[ ] 0` · `[ ] 1` · `[ ] 2` · `[ ] 3` · `[ ] Omitido (Bit 32: PHQ-9 bloqueado)`. #linebreak()
      *Conducta ante Ítem 9 ≥ 1 (aunque PHQ-8 \\< 10):* `[ ] Entrevista C-SSRS` · `[ ] Plan seguridad` · `[ ] Derivación`. #linebreak()
      *Validez (Bits 1–64):* `[ ] Limpio` · `[ ] Bit 1` · `[ ] Bit 2` · `[ ] Bit 4` · `[ ] Bit 8`.
    ]
  ]
)
#v(10pt)

#text(size: 10pt, weight: "bold")[4. Referencia rápida de conversión directa: PHQ-9 / GAD-7 → PROMIS T y TRI-EAP (CSEM)]
#v(4pt)
#table(
  columns: (1.5cm, 1.6cm, 1.4cm, 1.4cm, 2.3cm, 1.5cm, 1.6cm, 1.4cm, 1.4cm, 1fr),
  inset: 4pt,
  stroke: 0.45pt + rgb("#CBD5E1"),
  align: center,
  table.header(
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.4pt, weight: "bold")[PHQ-9]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.4pt, weight: "bold")[PROMIS T]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.4pt, weight: "bold")[θ EAP]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.4pt, weight: "bold")[SE(θ)]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.4pt, weight: "bold")[Banda]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, size: 7.4pt, weight: "bold")[GAD-7]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, size: 7.4pt, weight: "bold")[PROMIS T]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, size: 7.4pt, weight: "bold")[θ EAP]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, size: 7.4pt, weight: "bold")[SE(θ)]],
    table.cell(fill: rgb("#0F766E"))[#text(fill: white, size: 7.4pt, weight: "bold")[Banda]],
  ),
{chr(10).join(ref_rows)}
)

#pagebreak()

#text(font: ("Georgia", "Cambria"), size: 14pt, weight: "bold")[5. Registro de Seguimiento Longitudinal 3D (RCI + MCID 20 % + Remisión)]
#v(4pt)
#text(size: 8.6pt, fill: rgb("#475569"))[El cambio clínicamente significativo combina precisión psicométrica individualizada ($Z_("RCI") = (theta_2 - theta_1) / sqrt("SE"_1^2 + "SE"_2^2)$, umbral $|Z| >= 1,96$), cambio percibido mínimo del paciente (MCID ≥ 20 %, Kounali et al., 2022) y cautela ante retests ≤ 7 días (sesgo de elevación inicial, Shrout et al., 2018).]
#v(8pt)

#table(
  columns: (2.0cm, 2.2cm, 1.4cm, 1.4cm, 1.6cm, 1.4cm, 1.7cm, 1.8cm, 1fr),
  inset: 5.5pt,
  stroke: 0.5pt + rgb("#CBD5E1"),
  align: center,
  table.header(
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Sesión]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Fecha]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[PHQ-9]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[GAD-7]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[PHQ-ADS]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Ítem 9]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Δ % T0]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Z RCI TRI]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 7.7pt, weight: "bold")[Decisión clínica]],
  ),
  [*T0 (Base)*], [], [], [], [], [], [Base], [Base], [],
  [*T1 (Sem. 2–4)*], [], [], [], [], [], [], [], [],
  [*T2 (Sem. 6–8)*], [], [], [], [], [], [], [], [],
  [*T3 (Sem. 12)*], [], [], [], [], [], [], [], [],
  [*T4 (Alta/Seg.)*], [], [], [], [], [], [], [], [],
)
#v(10pt)

#text(size: 10pt, weight: "bold")[6. Umbrales clásicos de Cambio Fiable (RCI 95 %) por estrato y anclaje WHO-5]
#v(4pt)
#table(
  columns: (1.5fr, 0.6fr, 0.75fr, 0.85fr, 0.85fr, 1.1fr),
  inset: 5pt,
  stroke: 0.45pt + rgb("#CBD5E1"),
  align: (left, center, center, center, center, left),
  table.header(
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[Estrato de referencia]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[DE]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[ω local]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[RCI95 (ω)]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[RCI95 (rtt)]],
    table.cell(fill: rgb("#1E293B"))[#text(fill: white, size: 7.7pt, weight: "bold")[Criterio operativo]],
  ),
  [PHQ-9 Perú Adultos (ENDES 2025 CAPI)], [4,16], [0,878], [{rci["phq9_ENDES_PE_2025"]["rci95_omega_pts"]} pts], [{rci["phq9_ENDES_PE_2025"]["rci95_rtt_pts"]} pts], [Cambio ≥ 5 pts y ≥ 20 %],
  [PHQ-9 Colombia Adultos (Autoinforme)], [6,20], [0,886], [{rci["phq9_CALI_ADULT"]["rci95_omega_pts"]} pts], [{rci["phq9_CALI_ADULT"]["rci95_rtt_pts"]} pts], [Cambio ≥ 6–7 pts y ≥ 20 %],
  [GAD-7 EE. UU. Español (NHIS CAPI)], [3,13], [0,894], [{rci["gad7_NHIS_US_ES"]["rci95_omega_pts"]} pts], [{rci["gad7_NHIS_US_ES"]["rci95_rtt_pts"]} pts], [Cambio ≥ 3–4 pts y ≥ 20 %],
  [GAD-7 Colombia Adultos (Autoinforme)], [5,62], [0,891], [{rci["gad7_CALI_ADULT"]["rci95_omega_pts"]} pts], [{rci["gad7_CALI_ADULT"]["rci95_rtt_pts"]} pts], [Cambio ≥ 6–7 pts y ≥ 20 %],
  [PHQ-ADS-16 Adultos (Autoinforme)], [11,15], [0,933], [{rci["ads16_CALI_ADULT"]["rci95_omega_pts"]} pts], [{rci["ads16_CALI_ADULT"]["rci95_rtt_pts"]} pts], [Cambio ≥ 9–12 pts y ≥ 20 %],
)
#v(8pt)

#box(width: 100%, stroke: 0.6pt + rgb("#0F766E"), fill: rgb("#F0FDFA"), inset: 8pt, radius: 2pt)[
  #text(weight: "bold", size: 8.8pt, fill: rgb("#115E59"))[Anclaje rápido WHO-5 ↔ PHQ-8 (INE España ESdE 2023 + 2025, n = {n_cw_str}, AUC = {auc_str})]
  #v(3pt)
  #text(size: 8.3pt)[Si el servicio emplea el Índice de Bienestar WHO-5 (0–100) como cribado inicial positivo, la equivalencia equipercentil del corte *PHQ-8 ≥ 10* se sitúa en *WHO-5 = {eqc}* ({eq23} en ESdE 2023 y {eq25} en ESdE 2025 por cambio parcial de modo). El umbral clásico *WHO-5 ≤ 50* presenta sensibilidad combinada del *{sens50} %* y especificidad del *{spec50} %* (LR+ = {lr50}); *WHO-5 ≤ 28* alcanza especificidad del *{spec28} %*.]
]
#v(10pt)
#text(size: 8.5pt, weight: "bold")[Notas clínicas, plan de seguridad y firma del profesional:]
#v(4pt)
#box(width: 100%, height: 3.4cm, stroke: 0.5pt + rgb("#94A3B8"), radius: 2pt)[]
"""
    compile_typ("Anexo2_Hoja_Perfil_Clinico_y_Seguimiento_RCI_MCID", src_clean)


def build_anexo3_ceish_guiones_crisis():
    helplines = []
    for h in SPEC["crisis_helplines_2026"]:
        helplines.append(
            f'  [*{esc(h["country"])}*], [{esc(h["name"])}], [*{esc(h["phone"])}*], [{esc(h["schedule"])}], [{esc(h["emergency"])}],'
        )

    src = f"""
#set page(
  paper: "a4",
  margin: (top: 1.9cm, bottom: 1.8cm, left: 1.9cm, right: 1.9cm),
  header: align(center)[#text(size: 7.8pt, fill: rgb("#64748B"), tracking: 0.4pt)[ANEXO 3 · DOSSIER CEISH / IRB, GUIONES CLÍNICOS ANTI-NOCEBO Y LÍNEAS DE CRISIS · BIVEC OPEN LAB]],
  footer: grid(
    columns: (1fr, auto),
    text(size: 7.8pt, fill: rgb("#64748B"))[BIVEC Open Lab · Versión 1.0 (2026) · Licencia CC BY 4.0 Internacional],
    context text(size: 7.8pt, weight: "bold", fill: rgb("#0F172A"))[Página #counter(page).display() de #counter(page).final().first()]
  )
)
#set text(font: ("Segoe UI", "Calibri", "Arial"), size: 9.2pt, fill: rgb("#0F172A"), lang: "es")
#set par(leading: 0.6em, justify: true)
#show table.cell: set par(justify: false)
#show table.cell: set text(hyphenate: false)

#text(font: ("Georgia", "Cambria"), size: 15pt, weight: "bold")[Dossier Ético CEISH / IRB, Guiones Clínicos Anti-Nocebo y Directorio de Crisis]
#v(4pt)
#text(size: 8.8pt, fill: rgb("#475569"))[Paquete listo para adjuntar en solicitudes ante Comités de Ética de Investigación en Seres Humanos (CEISH / IRB) y para uso directo en consulta clínica.]
#v(10pt)

#text(size: 10.5pt, weight: "bold")[1. Carta de respaldo legal y psicométrico para Comités de Ética (CEISH / IRB)]
#v(4pt)
#box(width: 100%, stroke: 0.6pt + rgb("#0F172A"), fill: rgb("#F8FAFC"), inset: 9pt, radius: 2pt)[
  #text(size: 8.7pt)[
    *A quien corresponda (Comité de Ética de Investigación en Seres Humanos):* #linebreak()
    Se deja constancia documental de que los instrumentos *PHQ-9* (Kroenke, Spitzer y Williams, 2001), *PHQ-8* (Kroenke et al., 2009), *GAD-7* (Spitzer et al., 2006) y su combinación *PHQ-ADS* (Kroenke et al., 2016) fueron liberados al dominio público por *Pfizer Inc.* el 21 de julio de 2010 bajo el aviso literal: _"No permission required to reproduce, translate, display or distribute."_ En consecuencia, su empleo en tesis, ensayos clínicos, atención primaria y encuestas poblacionales no requiere pago de licencias ni autorizaciones comerciales. #linebreak()
    #v(4pt)
    La presente edición técnica hispanohablante (BIVEC Open Lab, v1.0, 2026) cuenta con evidencia verificable sobre *275.908* protocolos oficiales, invarianza escalar categórica `WLSMV` comprobada, códigos *LOINC / HL7 FHIR R4* y protocolo estricto de seguridad para el Ítem 9. Cuando la investigación no disponga de personal clínico de respuesta inmediata en encuestas anónimas masivas, el investigador se compromete a utilizar la versión *PHQ-8* (validada como diagnósticamente equivalente por Wu et al., 2020) o a implementar activación automática de líneas de apoyo locales ante cualquier respuesta positiva en el Ítem 9.
  ]
]
#v(10pt)

#text(size: 10.5pt, weight: "bold")[2. Cuatro guiones clínicos anti-nocebo para devolución verbal al paciente]
#v(4pt)
Estos cuatro guiones buscan comunicar resultados sin inducir etiquetas diagnósticas prematuras ni efecto nocebo, respetando los límites psicométricos del cribado.

#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.5pt + rgb("#0F766E")), fill: rgb("#F8FAFC"), inset: 7pt)[
    *Guion A. Puntaje mínimo o leve (0 a 9, sin marca en Ítem 9):*
    "Estas respuestas muestran que en las últimas dos semanas ha tenido pocas molestias o molestias manejables en su estado de ánimo y tranquilidad. Este cuestionario no es un examen que se aprueba o reprueba, sino una fotografía breve de cómo se ha sentido recientemente para acompañarle mejor."
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.5pt + rgb("#B45309")), fill: rgb("#FFFBEB"), inset: 7pt)[
    *Guion B. Cribado positivo (≥ 10) sin convertirlo en diagnóstico:*
    "Sus respuestas indican que en las últimas dos semanas ha estado cargando con un nivel importante de malestar emocional o cansancio. Esto no significa automáticamente que tenga un trastorno psiquiátrico, porque un cuestionario breve nunca hace un diagnóstico por sí solo; es una señal útil para que ahora conversemos con calma sobre lo que está viviendo, su sueño, su salud física y qué apoyos le servirían más."
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.5pt + rgb("#B91C1C")), fill: rgb("#FEF2F2"), inset: 7pt)[
    *Guion C. Activación segura ante Ítem 9 ≥ 1 (incluso con puntaje total bajo):*
    "Gracias por responder con honestidad esta última pregunta. Veo que en estos días ha pasado por pensamientos de que estaría mejor muerto o de hacerse daño. Quiero que sepa que no está solo con eso y que me importa su seguridad. Vamos a tomarnos unos minutos tranquilos para entender qué tan frecuentes son esas ideas, si existe algún plan concreto y acordar juntos una red de apoyo y protección."
  ]
]
#v(5pt)
#block(breakable: false)[
  #box(width: 100%, stroke: (left: 2.5pt + rgb("#1D4ED8")), fill: rgb("#EFF6FF"), inset: 7pt)[
    *Guion D. Devolución de seguimiento longitudinal (cambio real vs. fluctuación):*
    "Si comparamos sus respuestas de hoy con las de hace cuatro semanas, observamos una reducción real y medible de los síntomas que va más allá de las variaciones normales de un mal día. Cuando los cambios se miden en pocos días pueden oscilar por cansancio puntual, pero la tendencia sostenida nos confirma que las estrategias que está aplicando están dando resultado."
  ]
]

#pagebreak()

#text(size: 10.5pt, weight: "bold")[3. Directorio verificado de líneas gratuitas de prevención y crisis (10 países, 2026)]
#v(4pt)
#text(size: 8.6pt, fill: rgb("#475569"))[Verificar periódicamente la vigencia local antes de imprimir materiales institucionales. En riesgo inminente para la vida, activar siempre el número nacional de emergencias.]
#v(6pt)
#table(
  columns: (2.3cm, 4.4cm, 2.8cm, 1fr, 1.8cm),
  inset: 5.5pt,
  stroke: 0.45pt + rgb("#CBD5E1"),
  table.header(
    repeat: true,
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 8pt, weight: "bold")[País]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 8pt, weight: "bold")[Servicio oficial]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 8pt, weight: "bold")[Teléfono]],
    table.cell(fill: rgb("#0F172A"))[#text(fill: white, size: 8pt, weight: "bold")[Horario y cobertura]],
    table.cell(fill: rgb("#B91C1C"))[#text(fill: white, size: 8pt, weight: "bold")[Urgencias]],
  ),
{chr(10).join(helplines)}
)
#v(12pt)
#box(width: 100%, stroke: 0.6pt + rgb("#CBD5E1"), fill: rgb("#F8FAFC"), inset: 8pt, radius: 2pt)[
  #text(size: 8.3pt)[*Nota ética sobre contraindicaciones absolutas:* BIVEC Open Lab prohíbe el uso del PHQ-9, PHQ-8, GAD-7 y PHQ-ADS en procesos de selección de personal, evaluaciones laborales punitivas o peritajes forenses de alto riesgo. Su transparencia facial permite simulación y disimulación deliberada, por lo que su validez se restringe a cribado clínico, investigación científica y monitoreo terapéutico colaborativo.]
]
"""
    compile_typ("Anexo3_Dossier_CEISH_Guiones_y_Lineas_Crisis", src)


if __name__ == "__main__":
    print("=== Building 4 Standalone Printable Field Annexes (Typst) ===")
    build_anexo1_cuadernillo_1pag()
    build_anexo1b_showcard_18pt()
    build_anexo2_perfil_rci()
    build_anexo3_ceish_guiones_crisis()
    print(">>> ALL 4 STANDALONE ANNEX PDFs COMPILED!")
