"""
Generador de los 3 Anexos Imprimibles Oficiales en PDF nativo via Typst — Manual Técnico #2 BIVEC Open Lab
1. output/Anexo1_Cuadernillo_PHQ9_GAD7_Imprimible.pdf
2. output/Anexo2_Hoja_Perfil_Baremos_y_RCI.pdf
3. output/Anexo3_Consentimiento_CEISH_y_Protocolo_Crisis.pdf

Fuente única de verdad: spec/instrument_spec.json + build/psychometric_results.lock.json.
Cero guiones largos, cero emojis, atribución literal oficial de Pfizer (2010).
"""
from __future__ import annotations

import json
from pathlib import Path
import typst

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK = json.loads((ROOT / "build" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
BUILD_DIR = ROOT / "build" / "typst_src"
OUT_DIR = ROOT / "output"
BUILD_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def esc(s: str) -> str:
    return (
        str(s)
        .replace("\\", "\\\\")
        .replace("#", "\\#")
        .replace("$", "\\$")
        .replace("@", "\\@")
        .replace("*", "\\*")
        .replace("_", "\\_")
        .replace("<", "\\<")
        .replace(">", "\\>")
    )


def fmt_es(v: float, dec: int = 1) -> str:
    return f"{v:.{dec}f}".replace(".", ",")


COMMON_PREAMBLE = """
#let navy = rgb("#1E3A5F")
#let teal = rgb("#0F766E")
#let ink = rgb("#111827")
#let muted = rgb("#475569")
#let border = rgb("#CBD5E1")
#let softbg = rgb("#F8FAFC")
#let alertbg = rgb("#FEF2F2")
#let alertfg = rgb("#991B1B")

#set text(font: ("Inter", "Segoe UI", "Arial"), size: 9pt, fill: ink, lang: "es", number-width: "tabular")
#set par(leading: 0.6em, justify: false)
"""


def compile_typst(name: str, source: str) -> Path:
    typ_path = BUILD_DIR / f"{name}.typ"
    pdf_path = OUT_DIR / f"{name}.pdf"
    typ_path.write_text(source, encoding="utf-8")
    typst.compile(str(typ_path), output=str(pdf_path))
    print(f"  [OK] Compiled {pdf_path.name:52s} ({pdf_path.stat().st_size / 1024:.1f} KB)")
    return pdf_path


def build_anexo1() -> Path:
    phq_rows = []
    for it in SPEC["phq9"]["items"]:
        n = it["num"]
        tag = " #text(size: 7pt, fill: alertfg, weight: \"bold\")[(Módulo clínico)]" if n == 9 else ""
        phq_rows.append(
            f'  [*{n}.*], [{esc(it["text_es"])}{tag}], [\\[0\\]], [\\[1\\]], [\\[2\\]], [\\[3\\]],'
        )
    gad_rows = []
    for it in SPEC["gad7"]["items"]:
        n = it["num"]
        gad_rows.append(
            f'  [*{n}.*], [{esc(it["text_es"])}], [\\[0\\]], [\\[1\\]], [\\[2\\]], [\\[3\\]],'
        )

    src = COMMON_PREAMBLE + f'''
#set document(title: "Anexo 1 · Cuadernillo Imprimible PHQ-9 y GAD-7", author: "Jaime Alexander Imbaquingo Castro")
#set page(
  paper: "a4",
  margin: (top: 15mm, bottom: 19mm, left: 16mm, right: 16mm),
  footer: [
    #line(length: 100%, stroke: 0.4pt + border)
    #v(2pt)
    #text(size: 6.8pt, fill: muted)[
      {esc(SPEC["legal"]["verbatim_pfizer_notice"])} \\
      Edición abierta BIVEC Open Lab (somosbivec.com/phq-gad/) · Uso clínico y de investigación. No sustituye diagnóstico profesional.
    ]
  ]
)

// ==================== PÁGINA 1: PHQ-9 ====================
#rect(width: 100%, fill: navy, inset: (x: 12pt, y: 9pt), radius: 2pt)[
  #text(size: 7.5pt, fill: rgb("#CBD5E1"), tracking: 1pt)[BIVEC OPEN LAB · ANEXO 1A · CUADERNILLO IMPRIMIBLE] \\
  #text(size: 13pt, weight: "bold", fill: white)[Cuestionario sobre la Salud del Paciente (PHQ-9)]
]
#v(6pt)
#table(
  columns: (1.6fr, 0.7fr, 0.9fr, 1.1fr),
  stroke: 0.5pt + border,
  inset: 5pt,
  [*Nombre o Código:* \\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_], [*Edad:* \\_\\_\\_\\_], [*Sexo:* \\[ \\] M  \\[ \\] H  \\[ \\] Otro], [*Fecha:* \\_\\_ / \\_\\_ / \\_\\_\\_\\_],
)
#v(6pt)
#text(size: 8.8pt)[*Instrucciones:* {esc(SPEC["response_scale"]["recall_window_es"])} Marque un solo número por fila.]
#v(4pt)
#set text(size: 8.4pt)
#table(
  columns: (auto, 1fr, 34pt, 34pt, 34pt, 34pt),
  stroke: (x: none, y: 0.45pt + border),
  inset: 5.5pt,
  fill: (_, row) => if row == 0 {{ softbg }} else if row == 9 {{ alertbg }} else {{ white }},
  align: (center, left, center, center, center, center),
  [*N.º*], [*Problema durante las últimas 2 semanas*], [*Ningún día (0)*], [*Varios días (1)*], [*Más de la mitad (2)*], [*Casi todos los días (3)*],
{chr(10).join(phq_rows)}
)
#v(6pt)
#block(width: 100%, fill: softbg, stroke: 0.5pt + border, inset: 7pt, radius: 2pt)[
  #text(size: 8.2pt, weight: "bold", fill: navy)[Pregunta 10 (Impacto funcional; no se suma al puntaje total):] \\
  #text(size: 8.2pt)[{esc(SPEC["functional_impairment_item"]["prompt_panhispanic"])}] \\
  #v(3pt)
  #text(size: 8pt)[\\[ \\] No ha sido difícil (0) #h(10pt) \\[ \\] Un poco difícil (1) #h(10pt) \\[ \\] Muy difícil (2) #h(10pt) \\[ \\] Extremadamente difícil (3)]
]
#v(6pt)
#block(width: 100%, fill: alertbg, stroke: (left: 2.5pt + alertfg, rest: 0.4pt + border), inset: 7pt, radius: 2pt)[
  #text(size: 7.8pt, weight: "bold", fill: alertfg)[Nota para el evaluador (Ítem 9 y modalidad PHQ-8):] #text(size: 7.8pt)[Cualquier respuesta mayor o igual a 1 en el ítem 9 exige activar valoración inmediata de riesgo y entregar las líneas de crisis del Anexo 3, con independencia del puntaje total. Para encuestas masivas sin supervisión clínica directa, omita el ítem 9 y sume los ítems 1 a 8 (PHQ-8, rango 0 a 24, corte positivo igual o mayor a 10).]
]
#v(5pt)
#table(
  columns: (1fr, 1fr, 1fr),
  stroke: 0.5pt + border,
  inset: 5pt,
  fill: softbg,
  [*Suma PHQ-9 (0–27):* \\_\\_\\_\\_], [*Suma PHQ-8 (0–24):* \\_\\_\\_\\_], [*Ítem 9:* \\[ \\] 0  \\[ \\] ≥ 1 (Alerta)],
)

#pagebreak()

// ==================== PÁGINA 2: GAD-7 ====================
#rect(width: 100%, fill: teal, inset: (x: 12pt, y: 9pt), radius: 2pt)[
  #text(size: 7.5pt, fill: rgb("#CCFBF1"), tracking: 1pt)[BIVEC OPEN LAB · ANEXO 1B · CUADERNILLO IMPRIMIBLE] \\
  #text(size: 13pt, weight: "bold", fill: white)[Escala del Trastorno de Ansiedad Generalizada (GAD-7)]
]
#v(6pt)
#table(
  columns: (1.6fr, 0.7fr, 0.9fr, 1.1fr),
  stroke: 0.5pt + border,
  inset: 5pt,
  [*Nombre o Código:* \\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_], [*Edad:* \\_\\_\\_\\_], [*Sexo:* \\[ \\] M  \\[ \\] H  \\[ \\] Otro], [*Fecha:* \\_\\_ / \\_\\_ / \\_\\_\\_\\_],
)
#v(6pt)
#text(size: 8.8pt)[*Instrucciones:* {esc(SPEC["response_scale"]["recall_window_es"])} Marque un solo número por fila.]
#v(4pt)
#set text(size: 8.4pt)
#table(
  columns: (auto, 1fr, 34pt, 34pt, 34pt, 34pt),
  stroke: (x: none, y: 0.45pt + border),
  inset: 6pt,
  fill: (_, row) => if row == 0 {{ softbg }} else {{ white }},
  align: (center, left, center, center, center, center),
  [*N.º*], [*Problema durante las últimas 2 semanas*], [*Ningún día (0)*], [*Varios días (1)*], [*Más de la mitad (2)*], [*Casi todos los días (3)*],
{chr(10).join(gad_rows)}
)
#v(6pt)
#block(width: 100%, fill: softbg, stroke: 0.5pt + border, inset: 7pt, radius: 2pt)[
  #text(size: 8.2pt, weight: "bold", fill: teal)[Pregunta de impacto funcional (no se suma al puntaje total):] \\
  #text(size: 8.2pt)[{esc(SPEC["functional_impairment_item"]["prompt_panhispanic"])}] \\
  #v(3pt)
  #text(size: 8pt)[\\[ \\] No ha sido difícil (0) #h(10pt) \\[ \\] Un poco difícil (1) #h(10pt) \\[ \\] Muy difícil (2) #h(10pt) \\[ \\] Extremadamente difícil (3)]
]
#v(8pt)
#table(
  columns: (1fr, 1fr, 1fr),
  stroke: 0.5pt + border,
  inset: 6pt,
  fill: softbg,
  [*Suma GAD-7 (0–21):* \\_\\_\\_\\_], [*PHQ-ADS-16 (PHQ-9 + GAD-7):* \\_\\_\\_\\_], [*PHQ-ADS-15 (PHQ-8 + GAD-7):* \\_\\_\\_\\_],
)
#v(8pt)
#text(size: 8.2pt, weight: "bold", fill: navy)[Resumen rápido de puntos de corte clínicos:]
#v(3pt)
#table(
  columns: (1fr, 1fr, 1fr),
  stroke: 0.45pt + border,
  inset: 5pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*PHQ-9 / PHQ-8 (Depresión)*], [*GAD-7 (Ansiedad)*], [*PHQ-ADS-16 (Combinado)*],
  [0–4: Mínima · 5–9: Leve \\ 10–14: Moderada (corte ≥ 10) \\ 15–19: Mod. severa · 20–27: Severa],
  [0–4: Mínima · 5–9: Leve \\ 10–14: Moderada (corte ≥ 10) \\ 15–21: Severa],
  [0–9: Mínimo · 10–19: Leve \\ 20–29: Moderado (corte ≥ 20) \\ 30–48: Severo],
)
'''
    return compile_typst("Anexo1_Cuadernillo_PHQ9_GAD7_Imprimible", src)


def build_anexo2() -> Path:
    rci = LOCK["rci_and_precision"]
    phq_rows = []
    for row in LOCK["crosswalk_tables"]["phq9_double_metric"]:
        if row["raw"] in (0, 2, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 20, 22, 24, 27):
            bdi = str(row["bdi2_anchor"]) if row["bdi2_anchor"] is not None else "."
            phq_rows.append(
                f'  [*{row["raw"]}*], [{fmt_es(row["pct_adults_gen_es"])}], [{fmt_es(row["pct_university_es"])}], [{fmt_es(row["promis_t"])} (±{fmt_es(row["promis_se"])})], [{bdi}],'
            )
    gad_rows = []
    for row in LOCK["crosswalk_tables"]["gad7_double_metric"]:
        if row["raw"] in (0, 2, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 21):
            gad_rows.append(
                f'  [*{row["raw"]}*], [{fmt_es(row["pct_adults_gen_es"])}], [{fmt_es(row["pct_university_es"])}], [{fmt_es(row["promis_t"])} (±{fmt_es(row["promis_se"])})],'
            )

    src = COMMON_PREAMBLE + f'''
#set document(title: "Anexo 2 · Hoja de Perfil, Baremos Hispanos y Cambio Confiable (RCI)", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", margin: (top: 15mm, bottom: 15mm, left: 16mm, right: 16mm))

#rect(width: 100%, fill: navy, inset: (x: 12pt, y: 9pt), radius: 2pt)[
  #text(size: 7.5pt, fill: rgb("#CBD5E1"), tracking: 1pt)[BIVEC OPEN LAB · ANEXO 2 · REFERENCIA CLÍNICA RÁPIDA] \\
  #text(size: 13pt, weight: "bold", fill: white)[Hoja de Baremos Hispanos, Equivalencia Internacional y Seguimiento RCI]
]
#v(6pt)
#text(size: 8.5pt)[Referencia rápida derivada de BIVEC Manual #2 (v1.0). *Adultos general* (Colombia + NHANES/NHIS español) y *Universitarios* (Colombia + México). PROMIS T-score (media 50, DE 10) y anclas orientativas BDI-II según PROsetta Stone (Choi et al., 2014; Schalet et al., 2014).]
#v(6pt)
#grid(
  columns: (1.15fr, 1fr),
  gutter: 10pt,
  [
    #text(size: 8.5pt, weight: "bold", fill: navy)[Tabla A. Conversión PHQ-9 (puntos clave)]
    #v(3pt)
    #set text(size: 7.6pt)
    #table(
      columns: (auto, 1fr, 1fr, 1.3fr, auto),
      stroke: (x: none, y: 0.4pt + border),
      inset: 3.5pt,
      fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
      align: (center, right, right, center, center),
      [*PD*], [*Pct Ad.*], [*Pct Univ.*], [*PROMIS T*], [*BDI-II*],
{chr(10).join(phq_rows)}
    )
  ],
  [
    #text(size: 8.5pt, weight: "bold", fill: teal)[Tabla B. Conversión GAD-7 (puntos clave)]
    #v(3pt)
    #set text(size: 7.6pt)
    #table(
      columns: (auto, 1fr, 1fr, 1.35fr),
      stroke: (x: none, y: 0.4pt + border),
      inset: 3.5pt,
      fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
      align: (center, right, right, center),
      [*PD*], [*Pct Ad.*], [*Pct Univ.*], [*PROMIS T*],
{chr(10).join(gad_rows)}
    )
  ]
)

#v(8pt)
#text(size: 9pt, weight: "bold", fill: navy)[Parámetros de Cambio Confiable (RCI Jacobson-Truax) y Recuperación Confiable]
#v(3pt)
#set text(size: 8pt)
#table(
  columns: (1.4fr, auto, auto, auto, auto, 1.5fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.5pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, left),
  [*Escala (Referencia)*], [*DE*], [*ETM (r_tt)*], [*RCI 90%*], [*RCI 95% (ent.)*], [*Criterio de Recuperación Confiable*],
  [PHQ-9 Adultos], [{fmt_es(rci["phq9_adults_gen"]["sd_ref"], 2)}], [{fmt_es(rci["phq9_adults_gen"]["sem_rtt"], 2)}], [{fmt_es(rci["phq9_adults_gen"]["rci90_rtt"], 2)}], [*{rci["phq9_adults_gen"]["rci95_rtt_int"]} pts*], [Descenso ≥ {rci["phq9_adults_gen"]["rci95_rtt_int"]} pts y bajar de ≥ 10 a \\< 10],
  [GAD-7 Adultos], [{fmt_es(rci["gad7_adults_gen"]["sd_ref"], 2)}], [{fmt_es(rci["gad7_adults_gen"]["sem_rtt"], 2)}], [{fmt_es(rci["gad7_adults_gen"]["rci90_rtt"], 2)}], [*{rci["gad7_adults_gen"]["rci95_rtt_int"]} pts*], [Descenso ≥ {rci["gad7_adults_gen"]["rci95_rtt_int"]} pts y bajar de ≥ 10 a \\< 10],
  [PHQ-ADS-16 Combinado], [{fmt_es(rci["phq_ads16_paired"]["sd_ref"], 2)}], [{fmt_es(rci["phq_ads16_paired"]["sem_rtt"], 2)}], [{fmt_es(rci["phq_ads16_paired"]["rci90_rtt"], 2)}], [*{rci["phq_ads16_paired"]["rci95_rtt_int"]} pts*], [Descenso ≥ {rci["phq_ads16_paired"]["rci95_rtt_int"]} pts y bajar de ≥ 20 a \\< 20],
)

#v(10pt)
#text(size: 9pt, weight: "bold", fill: navy)[Registro Longitudinal de Seguimiento Clínico (Sesiones T1 a T6)]
#v(4pt)
#table(
  columns: (0.7fr, 0.9fr, 0.7fr, 0.7fr, 0.7fr, 0.7fr, 1.5fr),
  stroke: 0.45pt + border,
  inset: 6pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (center, center, center, center, center, center, left),
  [*Sesión*], [*Fecha*], [*PHQ-9*], [*Ítem 9*], [*GAD-7*], [*PHQ-ADS*], [*Cambio (Delta vs. T1) / Observación*],
  [T1 (Basal)], [], [], [], [], [], [],
  [T2], [], [], [], [], [], [],
  [T3], [], [], [], [], [], [],
  [T4], [], [], [], [], [], [],
  [T5], [], [], [], [], [], [],
  [T6], [], [], [], [], [], [],
)
'''
    return compile_typst("Anexo2_Hoja_Perfil_Baremos_y_RCI", src)


def build_anexo3() -> Path:
    helpline_rows = []
    for h in SPEC["crisis_helplines_2026"]:
        helpline_rows.append(
            f'  [*{esc(h["country"])}*], [{esc(h["name"])}], [*{esc(h["phone"])}*], [{esc(h["schedule"])}], [*{esc(h["emergency"])}*],'
        )

    src = COMMON_PREAMBLE + f'''
#set document(title: "Anexo 3 · Consentimiento Informado CEISH/IRB y Protocolo de Crisis Ítem 9", author: "Jaime Alexander Imbaquingo Castro")
#set page(paper: "a4", margin: (top: 15mm, bottom: 15mm, left: 16mm, right: 16mm))

// ==================== PÁGINA 1: CONSENTIMIENTO CEISH/IRB ====================
#rect(width: 100%, fill: navy, inset: (x: 12pt, y: 9pt), radius: 2pt)[
  #text(size: 7.5pt, fill: rgb("#CBD5E1"), tracking: 1pt)[BIVEC OPEN LAB · ANEXO 3A · MODELO ÉTICO EDITABLE] \\
  #text(size: 13pt, weight: "bold", fill: white)[Consentimiento Informado para Evaluación Emocional (PHQ-9 / PHQ-8 y GAD-7)]
]
#v(6pt)
#set text(size: 8.6pt)
*Institución o Investigador Responsable:* \\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_ \\
*Contacto de ética / responsable clínico:* \\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_

#v(5pt)
*1. Propósito y duración.* Le invitamos a responder dos escalas breves estandarizadas de cribado emocional sobre síntomas de estado de ánimo y ansiedad en las últimas dos semanas (PHQ-9 o PHQ-8 y GAD-7). Completar el cuestionario toma entre 2 y 3 minutos.

*2. Alcance y límites.* Este procedimiento es una herramienta de orientación, investigación o seguimiento clínico. *No constituye un diagnóstico médico ni psicológico por sí mismo.*

*3. Voluntariedad y retiro.* Su participación es completamente voluntaria. Puede omitir preguntas o detener la evaluación en cualquier momento sin penalización académica, laboral ni asistencial.

*4. Confidencialidad y protección de datos.* Los datos se recopilan bajo principios de minimización y seudonimización (conformidad con LOPDP Ecuador, RGPD Unión Europea, LFPDPPP México y Ley 1581 Colombia). Los resultados de investigación se analizan únicamente de forma agregada sin identificar personas.

*5. Protocolo de seguridad emocional.* Si el estudio incluye la pregunta 9 del PHQ-9 (pensamientos de muerte o autolesión) y usted reporta malestar agudo, el equipo responsable activará orientación inmediata hacia líneas gratuitas de apoyo o derivación profesional, prevaleciendo el deber ético de protección de la vida sobre la confidencialidad ordinaria en caso de riesgo inminente.

#v(6pt)
#block(width: 100%, fill: softbg, stroke: 0.5pt + border, inset: 8pt, radius: 2pt)[
  *Declaración de consentimiento:* Declaro haber leído y comprendido la información anterior, haber tenido oportunidad de resolver dudas y aceptar voluntariamente participar. \\[ \\] *Sí, acepto* #h(16pt) \\[ \\] *No acepto* \\
  #v(10pt)
  *Firma / Código participante:* \\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_\\_ #h(14pt) *Fecha:* \\_\\_ / \\_\\_ / \\_\\_\\_\\_
]

#pagebreak()

// ==================== PÁGINA 2: PROTOCOLO DE CRISIS ÍTEM 9 ====================
#rect(width: 100%, fill: alertfg, inset: (x: 12pt, y: 9pt), radius: 2pt)[
  #text(size: 7.5pt, fill: rgb("#FECACA"), tracking: 1pt)[BIVEC OPEN LAB · ANEXO 3B · SEGURIDAD CLÍNICA Y CEISH/IRB] \\
  #text(size: 13pt, weight: "bold", fill: white)[Protocolo de Actuación ante Ítem 9 ≥ 1 y Líneas Nacionales de Crisis (2026)]
]
#v(6pt)
#set text(size: 8.5pt)
*Regla de activación:* El ítem 9 del PHQ-9 es un *disparador de triaje*, no una escala completa de riesgo suicida. Toda puntuación igual o mayor a 1 activa 4 pasos inmediatos:
1. *Acoger sin juicio y validar el malestar* en un entorno privado; evitar minimizar o sermonear.
2. *Explorar estructuradamente* frecuencia, intención, plan específico, acceso a medios letales y factores protectores (se recomienda aplicar escala C-SSRS de cribado).
3. *Activar red de apoyo y plan de seguridad* con contacto de confianza y derivación clínica prioritaria (si existe plan activo o intención inminente, activar urgencias locales sin dejar sola a la persona).
4. *Registrar y asegurar seguimiento* en 24 a 72 horas. En encuestas masivas online sin capacidad de respuesta inmediata, utilizar *PHQ-8* (sin ítem 9) y mantener visibles estas líneas de ayuda.

#v(6pt)
#text(size: 9pt, weight: "bold", fill: navy)[Directorio Verificado de Líneas Gratuitas de Atención en Crisis (10 Países, 2026)]
#v(4pt)
#set text(size: 7.7pt)
#table(
  columns: (0.85fr, 1.55fr, 1.1fr, 1.35fr, 0.55fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.5pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, left, left, left, center),
  [*País*], [*Servicio Oficial*], [*Teléfono / Canal*], [*Horario y Costo*], [*Urg.*],
{chr(10).join(helpline_rows)}
)
#v(6pt)
#text(size: 7.5pt, fill: muted)[*Nota de mantenimiento:* Verifique periódicamente los números locales vigentes antes de imprimir cuadernillos para campañas institucionales masivas. Fuente verificada por BIVEC Open Lab en sitios ministeriales oficiales (2026).]
'''
    return compile_typst("Anexo3_Consentimiento_CEISH_y_Protocolo_Crisis", src)


def main() -> None:
    print("Compiling 3 standalone printable PDF annexes via Typst...")
    build_anexo1()
    build_anexo2()
    build_anexo3()


if __name__ == "__main__":
    main()
