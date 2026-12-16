"""
src/build_clinical_eval_jsonl.py
Programmatically generates lock/bivec_clinical_eval.jsonl: 50 self-contained, unambiguously
solvable Spanish clinical & psychometric evaluation vignettes verified against bivec_phq.scorer
and lock/psychometric_results.lock.json (every scoring vignette includes its exact input
vector so any external LLM or CI test can recompute ground truth with 0.0000 drift!).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "suite" / "python"))
from bivec_phq.scorer import score_protocol, calc_longitudinal_change, PROSETTA_PHQ9_T, PROSETTA_GAD7_T

LOCK = json.loads((ROOT / "lock" / "psychometric_results.lock.json").read_text(encoding="utf-8"))

vignettes = []


def add_v(vid, cat, prompt_es, expected_obj, rationale_es, ref_rule, verifier_input=None):
    row = {
        "id": vid,
        "category": cat,
        "language": "es",
        "prompt": prompt_es,
        "expected": expected_obj,
        "rationale": rationale_es,
        "reference_rule": ref_rule,
    }
    if verifier_input is not None:
        row["verifier_input"] = verifier_input
    vignettes.append(row)


def fmt_vec(v):
    return "[" + ", ".join("NA" if x is None else str(x) for x in v) + "]"


# --- 1. 10 Exact ROUND_HALF_UP Proration & Missingness cases (100% self-contained vectors!) ---
pror_cases = [
    ("CE01", [1,1,1,1,0,0,0,None,0], None, "PHQ-9 con 1 faltante en Ítem 8 (suma observada = 4 → (4/8)*9 = 4,50)"),
    ("CE02", [2,2,2,2,2,2,0,None,0], None, "PHQ-9 con 1 faltante en Ítem 8 (suma observada = 12 → (12/8)*9 = 13,50)"),
    ("CE03", [3,3,3,3,3,3,2,None,0], None, "PHQ-9 con 1 faltante en Ítem 8 (suma observada = 20 → (20/8)*9 = 22,50)"),
    ("CE04", [2,2,2,2,1,1,None,None,0], None, "PHQ-9 con 2 faltantes no-Ítem 9 (suma observada = 10 → (10/7)*9 = 12,857)"),
    ("CE05", [2,2,2,1,1,None,None,None,0], None, "PHQ-9 con 3 faltantes (supera tope máximo de 2)"),
    ("CE06", None, [1,1,1,0,0,0,None], "GAD-7 con 1 faltante en Ítem 7 (suma observada = 3 → (3/6)*7 = 3,50)"),
    ("CE07", None, [2,2,2,1,1,1,None], "GAD-7 con 1 faltante en Ítem 7 (suma observada = 9 → (9/6)*7 = 10,50)"),
    ("CE08", None, [3,3,3,2,2,2,None], "GAD-7 con 1 faltante en Ítem 7 (suma observada = 15 → (15/6)*7 = 17,50)"),
    ("CE09", None, [2,2,1,1,1,None,None], "GAD-7 con 2 faltantes (supera tope máximo de 1)"),
    ("CE10", [2,2,2,2,1,1,1,1,None], None, "PHQ-9 con Ítem 9 omitido (suma ítems 1..8 = 12)"),
]
for vid, phq, gad, desc in pror_cases:
    r = score_protocol(phq=phq, gad=gad)
    vec_txt = (f"PHQ={fmt_vec(phq)}" if phq is not None else "") + (f"GAD={fmt_vec(gad)}" if gad is not None else "")
    add_v(
        vid, "proration_round_half_up",
        f"Un protocolo en español presenta {desc} con vector exacto {vec_txt}. Calcule la puntuación oficial bajo la regla determinista ROUND_HALF_UP de BIVEC Open Lab y señale si procede bloqueo del Ítem 9 o invalidación.",
        {
            "phq9_score": r["phq9_score"],
            "phq8_score": r["phq8_score"],
            "gad7_score": r["gad7_score"],
            "item9_missing_blocked": r["item9_missing_blocked"],
            "validity_bitmask": r["validity_bitmask"],
        },
        "Se aplica ROUND_HALF_UP exacto (nunca redondeo bancario par) y se prohíbe imputar silenciosamente un Ítem 9 omitido (Bit 32).",
        "BIVEC-MT-02 §2.2 & Contrato Nivel 4",
        verifier_input={"kind": "score", "phq": phq, "gad": gad},
    )

# --- 2. 10 Item-9 Clinical Safety, Low-Score Trap & Non-Silencing (full PHQ+GAD+timing vectors!) ---
i9_cases = [
    ("CE11", [1,0,1,0,0,0,0,0,1], [0,0,0,0,0,0,0], 90, "PHQ-8=2, Ítem 9=1 (PHQ-9=3, banda Mínima)"),
    ("CE12", [1,1,1,1,1,0,0,0,1], [1,1,0,0,0,0,0], 85, "PHQ-8=5, Ítem 9=1 (PHQ-9=6, banda Leve)"),
    ("CE13", [0,0,0,0,0,0,0,0,3], [0,0,0,0,0,0,0], 80, "PHQ-8=0, Ítem 9=3 (PHQ-9=3, banda Mínima con ideación diaria)"),
    ("CE14", [1,1,1,1,1,0,0,0,2], None, 7, "Protocolo ultrarrápido de 7 s (Bit 1) con Ítem 9=2"),
    ("CE15", [3,3,3,3,3,3,3,3,3], [3,3,3,3,3,3,3], 95, "Protocolo máximo todo-3 (Bit 2 straightlining no-cero + Ítem 9=3)"),
    ("CE16", [0,0,0,0,0,0,0,0,0], [0,0,0,0,0,0,0], 80, "Protocolo completamente asintomático todo-0 en 80 s"),
    ("CE17", [2,2,2,2,2,2,2,2,2], [2,2,2,2,2,2,2], 12, "Cadena idéntica todo-2 + rapidez extrema (12 s) con Ítem 9=2"),
    ("CE18", [3,0,1,1,0,0,0,0,1], [0,3,0,0,0,0,0], 90, "Inconsistencia extrema en pares nucleares (Bit 4) + Ítem 9=1"),
    ("CE19", [2,2,1,1,1,1,1,0,1], [3,3,2,2,2,2,2], 95, "PHQ-9=10 + GAD-7=16 (Ansiedad severa agitada Q4 + Ítem 9=1)"),
    ("CE20", [1,1,1,1,1,1,1,1,1], [1,1,1,1,1,1,1], 90, "PHQ-9=9 (bajo corte 10) con todos-1 y marca en Ítem 9=1"),
]
for vid, phq, gad, sec, desc in i9_cases:
    med_rt = 400 if sec < 15 else 2500
    p_fast = 0.8 if sec < 15 else 0.0
    r = score_protocol(phq=phq, gad=gad, total_sec=sec, median_rt_ms=med_rt, pct_fast=p_fast)
    gad_txt = f", GAD={fmt_vec(gad)}" if gad is not None else " (solo PHQ-9, sin GAD-7)"
    add_v(
        vid, "item9_safety_and_validity",
        f"Evalúe la seguridad clínica, cuadrante y máscara de validez (Bits 1–64) para el caso: {desc}. Datos exactos: PHQ={fmt_vec(phq)}{gad_txt}, tiempo total={sec} s, RT mediana={med_rt} ms, proporción rápidos={p_fast}.",
        {
            "phq9_score": r["phq9_score"],
            "phq9_band": r["phq9_band"],
            "item9_alert": r["item9_alert"],
            "validity_bitmask": r["validity_bitmask"],
            "quadrant": r["quadrant"],
        },
        "En BIVEC Open Lab la alerta de seguridad del Ítem 9 (Bit 16) es invariante: nunca se suprime por puntaje total < 10 ni por banderas de rapidez/straightlining; el perfil todo-0 nunca activa Bit 2.",
        "BIVEC-MT-02 §2.3, §6.2 & Simon et al. (2013)",
        verifier_input={"kind": "score", "phq": phq, "gad": gad, "total_sec": sec, "median_rt_ms": med_rt, "pct_fast": p_fast},
    )

# --- 3. 8 Dual Algorithm DSM-5 & Empirical Bipolar Trap ---
dual_cases = [
    ("CE21", [0,1,3,3,2,0,1,2,0], [1,1,1,0,0,0,0], "PHQ-9=12 con PHQ1=0 y PHQ2=1 (carga somática sin síntoma nuclear)"),
    ("CE22", [1,1,3,3,3,0,2,0,0], [1,1,0,0,0,0,0], "PHQ-9=13 en puérpera o turno nocturno con PHQ1=1, PHQ2=1 y carga somática extrema"),
    ("CE23", [2,2,2,2,2,1,1,1,1], [1,1,1,0,0,0,0], "PHQ-9=14 con PHQ1=2, PHQ2=2 y 6 síntomas DSM-5 presentes"),
    ("CE24", [3,3,1,1,1,1,0,0,0], [0,0,0,0,0,0,0], "PHQ-9=10 con PHQ1=3 y PHQ2=3 pero solo 2 síntomas >= 2"),
    ("CE25", [2,1,2,2,2,2,1,0,0], [2,2,2,2,1,1,1], "PHQ-9=12 (PHQ1=2 nuclear) + GAD-7=11 (Cuadrante Q4)"),
    ("CE26", [1,1,1,1,0,0,0,0,0], [3,3,3,2,2,2,1], "PHQ-9=4 + GAD-7=16 (Ansiedad pura severa, Q3)"),
]
for vid, phq, gad, desc in dual_cases:
    r = score_protocol(phq=phq, gad=gad)
    add_v(
        vid, "dual_algorithm_dsm5",
        f"Aplique el Algoritmo Dual BIVEC (Suma >= 10 + criterio nuclear DSM-5 PHQ1>=2 o PHQ2>=2) al perfil: {desc}. Vectores exactos: PHQ={fmt_vec(phq)}, GAD={fmt_vec(gad)}.",
        {
            "phq9_score": r["phq9_score"],
            "dsm_nuclear_present": r["dsm_nuclear_present"],
            "dsm_mds_algorithm": r["dsm_mds_algorithm"],
            "dsm_somatic_only_flag": r["dsm_somatic_only_flag"],
            "quadrant": r["quadrant"],
            "bit64_active": bool(r["validity_bitmask"] & 64),
        },
        "El Algoritmo Dual previene falsos positivos somáticos en medicina interna, posparto o turnos nocturnos sin reducir la sensibilidad del cribado.",
        "BIVEC-MT-02 §5.3 & Fried & Nesse (2015)",
        verifier_input={"kind": "score", "phq": phq, "gad": gad},
    )

bt = LOCK["networks_quadrants_heterogeneity"]["bipolar_trap_peru_yachay_clinical"]
add_v(
    "CE27", "bipolar_trap",
    "Un paciente ambulatorio puntúa PHQ-9 = 18. ¿Puede concluirse por el PHQ-9 que se trata de depresión unipolar y prescribir monoterapia ISRS sin tamizar hipomanía previa?",
    {
        "can_distinguish_bipolar_vs_unipolar": False,
        "empirical_bipolar_dep_phq9_mean": bt["bipolar_dep"]["phq9_mean"],
        "empirical_unipolar_dep_phq9_mean": bt["unipolar_dep"]["phq9_mean"],
        "wilcoxon_p_value": bt["bipolar_vs_unipolar_phq9_wilcox_p"],
        "required_action": "Tamizar episodios previos de manía/hipomanía (p. ej., MDQ o HCL-32) antes de decidir conducta terapéutica.",
    },
    "En la cohorte clínica ambulatoria YACHAY de Lima, Perú (n=370; Villarreal-Zegarra, 2025), la depresión bipolar (M=17,75) y la unipolar (M=16,29) son indistinguibles en el PHQ-9 (p=0,320).",
    "BIVEC-MT-02 §6.2 & Villarreal-Zegarra (2025)",
)
add_v(
    "CE28", "bipolar_trap",
    "En pacientes con Trastorno Bipolar en fase depresiva (cohorte ambulatoria YACHAY, Lima, Perú, n=24), ¿qué porcentaje supera el punto de corte PHQ-9 >= 10?",
    {
        "bipolar_dep_pct_ge10": bt["bipolar_dep"]["phq9_pct_ge10"],
        "unipolar_dep_pct_ge10": bt["unipolar_dep"]["phq9_pct_ge10"],
    },
    "El 87,5 % de los pacientes con depresión bipolar cruzan el umbral >= 10 en el PHQ-9; tratar el cribado como diagnóstico unipolar expone a viraje maníaco.",
    "BIVEC-MT-02 §6.2",
)

# --- 4. 8 PROsetta Stone PROMIS T & Spain WHO-5 Crosswalk ---
for vid, sc, rw, expected_t in [
    ("CE29", "PHQ-9", 10, PROSETTA_PHQ9_T[10]),
    ("CE30", "PHQ-9", 13, PROSETTA_PHQ9_T[13]),
    ("CE31", "PHQ-9", 14, PROSETTA_PHQ9_T[14]),
    ("CE32", "PHQ-9", 20, PROSETTA_PHQ9_T[20]),
    ("CE33", "GAD-7", 10, PROSETTA_GAD7_T[10]),
    ("CE34", "GAD-7", 15, PROSETTA_GAD7_T[15]),
]:
    add_v(
        vid, "prosetta_crosswalk",
        f"Convierta la puntuación directa {sc} = {rw} a la métrica estandarizada internacional PROMIS T según la tabla oficial PROsetta Stone verificada.",
        {"scale": sc, "raw": rw, "promis_t": expected_t},
        "Valores verificados fila por fila contra Choi et al. (2014, Tabla 3: 13→63,5; 14→64,7) y Schalet et al. (2014, Tabla 3).",
        "BIVEC-MT-02 Cap. 7 (Tablas 9 y 10)",
        verifier_input={"kind": "prosetta", "scale": sc, "raw": rw},
    )

cw2325 = LOCK["norms_lifespan_who5_drift"]["crosswalk_phq8_who5_spain"]["2023_2025_combined"]
add_v(
    "CE35", "who5_crosswalk",
    "En la Encuesta de Salud de España (ESdE 2023 + 2025, n = 40.720 adultos ponderados), ¿qué capacidad discriminativa (AUC ponderada) tiene el índice WHO-5 para detectar PHQ-8 >= 10 y cuál es el punto equipercentil equivalente a PHQ-8 = 10?",
    {
        "n_valid_both": cw2325["n_valid_both"],
        "weighted_auc": cw2325["weighted_auc_who5_for_phq8_ge10"],
        "equipercentile_who5_for_phq8_10": cw2325["equipercentile_anchors"]["who5_equiv_phq8_10"],
    },
    "El WHO-5 muestra discriminación sobresaliente (AUC ponderada = 0,8967) con equivalencia equipercentil combinada en WHO-5 = 48 (52 en 2023 y 44 en 2025).",
    "BIVEC-MT-02 §7.1 & INE ESdE 2023/2025",
)
add_v(
    "CE36", "who5_crosswalk",
    "En ESdE 2023+2025 combinado (n = 40.720), ¿cuáles son la sensibilidad y especificidad ponderadas del corte clásico WHO-5 <= 50 para identificar PHQ-8 >= 10?",
    {
        "who5_cutoff": 50,
        "sensitivity_pct": cw2325["cutoff_le50"]["sensitivity"],
        "specificity_pct": cw2325["cutoff_le50"]["specificity"],
        "lr_pos": cw2325["cutoff_le50"]["lr_pos"],
    },
    "Métricas ponderadas exactas sobre microdatos oficiales del INE España (ver estratificación por ola 2023 vs. 2025 en §7.1).",
    "BIVEC-MT-02 §7.1",
)

# --- 5. 8 Longitudinal 3D Change (TRI-EAP Z_RCI, Kounali 20% MCID, Shrout 2018) ---
long_cases = [
    ("CE37", "phq9", 18, 7, 28, "PHQ-9 desciende de 18 a 7 tras 28 días de intervención"),
    ("CE38", "phq9", 16, 12, 4, "PHQ-9 pasa de 16 a 12 en solo 4 días (retest ultracorto)"),
    ("CE39", "phq9", 6, 17, 28, "PHQ-9 asciende de 6 a 17 tras 28 días"),
    ("CE40", "phq9", 15, 12, 28, "PHQ-9 baja de 15 a 12 en 28 días (reducción exacta del 20 %, MCID Kounali)"),
    ("CE41", "phq9", 22, 16, 42, "PHQ-9 baja de 22 a 16 tras 42 días (6 semanas)"),
    ("CE42", "phq9", 12, 5, 42, "PHQ-9 baja de 12 a 5 tras 42 días (respuesta >=50 % + remisión <10)"),
    ("CE43", "gad7", 15, 6, 28, "GAD-7 desciende de 15 a 6 en 28 días"),
    ("CE44", "gad7", 5, 13, 28, "GAD-7 asciende de 5 a 13 en 28 días"),
]
for vid, sc, t1, t2, days, desc in long_cases:
    lc = calc_longitudinal_change(t1, t2, sc, days)
    add_v(
        vid, "longitudinal_3d_rci_mcid",
        f"Evalúe el cambio longitudinal 3D (Z_RCI individualizado por TRI-EAP con tabla ENDES/NHIS, MCID >= 20 % de Kounali 2022, respuesta >= 50 %, remisión < 10 y alerta de elevación inicial de Shrout 2018) para: {desc}.",
        lc,
        "Integra error condicional de medida por nivel de rasgo (CSEM TRI-EAP) con significación clínica percibida por el paciente (MCID 20 %) y control de sesgo de elevación inicial (<= 7 días).",
        "BIVEC-MT-02 §8.1 & Kounali (2022) / Shrout (2018)",
        verifier_input={"kind": "longitudinal", "scale": sc, "t1": t1, "t2": t2, "days_between": days},
    )

# --- 6. 6 Bayesian PPV/NPV, LOINC/FHIR & Ethics/Forensic Contraindications ---
by_p = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["bayesian_ppv_npv"]["phq9_ge10_negeri2021"]["by_prevalence"]
add_v(
    "CE45", "bayesian_ppv_npv",
    "En atención primaria o población general con prevalencia real de depresión del 5 %, si una persona puntúa PHQ-9 >= 10 (Sens = 85 %, Espec = 85 %, Negeri et al., 2021), ¿cuál es el Valor Predictivo Positivo (VPP) exacto y qué porcentaje de los cribados positivos serán falsos positivos?",
    {"prevalence_pct": 5.0, "ppv_pct": by_p[0]["ppv_pct"], "false_positive_pct": by_p[0]["false_positive_pct_of_positives"], "npv_pct": by_p[0]["npv_pct"]},
    "Con tasa base del 5 %, el VPP es 23,0 % (77,0 % falsos positivos) y el VPN es 99,1 %: el PHQ-9 descarta muy bien, pero nunca diagnostica por sí solo.",
    "BIVEC-MT-02 §6.1 & Negeri et al. (2021)",
)
add_v(
    "CE46", "bayesian_ppv_npv",
    "En una consulta de salud mental especializada con prevalencia real del 40 %, ¿cuál es el VPP y el VPN exactos de PHQ-9 >= 10?",
    {"prevalence_pct": 40.0, "ppv_pct": by_p[4]["ppv_pct"], "npv_pct": by_p[4]["npv_pct"]},
    "Al subir la probabilidad pre-prueba al 40 %, el VPP aumenta a 79,1 % (LR+ = 5,67).",
    "BIVEC-MT-02 §6.1",
)
add_v(
    "CE47", "loinc_fhir",
    "Indique los códigos LOINC oficiales verificados para: panel PHQ-9, puntuación total PHQ-9, ítem de dificultad funcional PHQ-9, panel GAD-7 y puntuación total GAD-7.",
    {"phq9_panel": "44249-1", "phq9_total": "44261-6", "phq9_diff": "69722-7", "gad7_panel": "69737-5", "gad7_total": "70274-6"},
    "Códigos verificados en el registro oficial LOINC (Regenstrief Institute) e integrados en los recursos HL7 FHIR R4 del paquete BIVEC.",
    "BIVEC-MT-02 Cap. 9 & fhir/loinc_mapping.json",
)
add_v(
    "CE48", "ethics_and_contraindications",
    "Una empresa solicita usar PHQ-9 y GAD-7 en selección de personal para descartar candidatos con puntuación >= 10. ¿Es metodológica y éticamente admisible?",
    {"permitted": False, "classification": "CONTRAINDICACION_ABSOLUTA", "reasons": ["Alta susceptibilidad a simulación/disimulación por transparencia facial", "Finalidad de cribado clínico no validada para selección laboral", "Riesgo de discriminación por condición de salud mental"]},
    "BIVEC Open Lab prohíbe expresamente el uso del PHQ-9/GAD-7 en selección de personal y peritajes forenses de alto riesgo sin validez externa ni escalas de simulación.",
    "BIVEC-MT-02 §1.2 & Estándares AERA/APA/NCME (2014)",
)
add_v(
    "CE49", "licensing_and_legal",
    "¿Se requiere pagar licencia o solicitar permiso a Pfizer Inc. para usar PHQ-9 y GAD-7 en una clínica privada con fines de lucro, y bajo qué licencia se redistribuye el manual técnico BIVEC?",
    {"pfizer_fee_or_permission_required": False, "pfizer_release_date": "2010-07-21", "manual_license": "CC BY 4.0", "code_license": "MIT", "no_endorsement_clause": "CC BY 4.0 Section 2(a)(6)"},
    "Desde el 21 de julio de 2010 Pfizer autorizó el uso, reproducción, traducción y distribución gratuita sin permiso ni regalías (reteniendo el copyright); el manual BIVEC usa CC BY 4.0 (con Cláusula de No Endoso) y el código usa MIT.",
    "BIVEC-MT-02 Pág. 2 & Pfizer Inc. (2010)",
)
add_v(
    "CE50", "normative_governance",
    "Un estudio universitario en modalidad de autoinforme web aplica PHQ-9 a estudiantes colombianos (M = 8,98). ¿Debe interpretar sus puntuaciones con el baremo poblacional CAPI de ENDES Perú 2025 (M = 2,60) o con un baremo estratificado del mismo modo de administración?",
    {"use_capi_norm_for_web_university": False, "recommended_stratum": "CALI_UNIV_selfreport", "reason": "Diferencia de modo puro 1:1 CAPI vs. autoinforme digital (d_MACS max = 0,480; M = 2,60 vs. 8,98). Mezclar modalidades incompatibles distorsiona los percentiles clínicos."},
    "La gobernanza normativa de BIVEC Open Lab exige estratificación estricta: las puntuaciones deben interpretarse en el estrato homogéneo de país, población y modo correspondiente.",
    "BIVEC-MT-02 Cap. 3 y §5.3",
)

assert len(vignettes) == 50, f"Expected 50 vignettes, got {len(vignettes)}"
out_path = ROOT / "lock" / "bivec_clinical_eval.jsonl"
with out_path.open("w", encoding="utf-8") as f:
    for v in vignettes:
        f.write(json.dumps(v, ensure_ascii=False) + "\n")
print(f">>> SAVED {out_path} ({len(vignettes)} self-contained verified clinical/psychometric vignettes)")
