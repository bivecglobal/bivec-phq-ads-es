"""
src/build_manual_v3_std01.py
Compiles the Definitive v1.0 Monograph under BIVEC-STD-01 (Oxford/APA/TEA Monochrome B&W):
  output/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf
Architecture:
  - Fixed Swiss Editorial B&W Cover (BIVEC-MT-02 · PHQ-GAD-ES)
  - Sober Legal Page, Pfizer 2010 Exact Notice, APA 7 Citation, Passive Open Peer Review &
    Norms Consortium v2.0 Invitation, Official INE/INEI Convergence Table
  - Clean TOC + Open Package Map
  - PARTE I: Guía Práctica de Uso Clínico y Académico (Caps. 1-3, Worked Clinical Case,
    Copy-Ready APA 7 Thesis Paragraph, Stratified Norms, PROMIS T, WHO-5 & Lifespan)
  - PARTE II: Evidencia Psicométrica y Metodológica (Caps. 4-7, plain-Spanish #in-practice
    capsules before Q1 Booktabs tables, WLSMV, Bifactor S-1, Svetina + 1:1 pure digital mode,
    ordinal polr DIF, GRM + non-extreme Zh, EBICglasso, Dual Algorithm, Bayesian PPV/NPV with
    Plummer >=10 & >=8, strict-Spanish Item-9 N=188.607, Lima YACHAY Bipolar Trap, 3D RCI,
    Monte Carlo 10k, 30 LOINC/FHIR R4, COSMIN 2.0/STROBE & Limitations)
  - Referencias Bibliográficas (71/71 live citations via templates/apa7_bivec.csl, zero et al. bug)
  - PARTE III: Apéndices Imprimibles de Campo (Apéndices A, B, C, D — shared single source B&W)
"""
from decimal import Decimal, ROUND_HALF_UP
import json
import math
import re
from pathlib import Path
import typst

from build_appendices_std01 import get_integrated_appendices_typst

ROOT = Path(__file__).resolve().parents[1]
FONTS_DIR = ROOT / "assets" / "fonts"
LOCK = json.loads((ROOT / "lock" / "psychometric_results.lock.json").read_text(encoding="utf-8"))
LOCK_SHA = (ROOT / "lock" / "psychometric_results.lock.sha256").read_text(encoding="utf-8").split()[0].strip()
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOINC = json.loads((ROOT / "fhir" / "loinc_mapping.json").read_text(encoding="utf-8"))
BUILD = ROOT / "build" / "typst_v3"
OUT = ROOT / "output"
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def fi(n) -> str:
    if n in (None, "NA"):
        return "N/A"
    return f"{int(n):,}".replace(",", ".")


def fd(x, d: int = 2, signed: bool = False) -> str:
    if x in (None, "NA"):
        return "N/A"
    q = Decimal(10) ** (-d)
    val = Decimal(str(float(x))).quantize(q, rounding=ROUND_HALF_UP)
    if val == 0:
        val = Decimal(0).quantize(q)
    s = f"{val:f}"
    if signed and val > 0:
        s = "+" + s
    return s.replace(".", ",")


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


def build_benchmark_rows() -> str:
    rows = []
    for c in LOCK["benchmark_audit"]["checks"]:
        if c["official_pct"] in (None, "NA"):
            continue
        lbl_map = {
            "EESE_ES_2020_cuadro_activo": "España INE EESE 2020 (cuadro activo, ≥ 15 años)",
            "ESDE_ES_2023_cuadro_activo": "España INE ESdE 2023 (cuadro activo, ≥ 15 años)",
            "ESDE_ES_2025_cuadro_activo": "España INE ESdE 2025 (cuadro activo, ≥ 15 años)",
            "ENDES_PE_2018_PHQ9_ge10":    "Perú INEI ENDES 2018 (PHQ-9 ≥ 10, ≥ 15 años)",
        }
        lbl = lbl_map.get(c["check_id"], esc(c["check_id"]))
        rows.append(
            f'  [{lbl}], [{fi(c["n_valid"])}], [{fd(c["official_pct"], 2)} %], '
            f'[{fd(c["computed_pct"], 2)} %], [{fd(c["diff_pp"], 2, True)} pp],'
        )
    return "\n".join(rows)


def build_phq9_norm_table_rows() -> str:
    ns = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["phq9"]
    eap_p = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["phq9_ENDES_PE_2025"]["eap_sum_table"]}
    pro = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["phq9"]["prosetta_promis_crosswalk"]}
    m_pe  = {r["raw"]: r["pct"] for r in ns["ENDES_PE_2025_general"]["midrank_table"]}
    m_pem = {r["raw"]: r["pct"] for r in ns["ENDES_PE_2025_men"]["midrank_table"]}
    m_pef = {r["raw"]: r["pct"] for r in ns["ENDES_PE_2025_women"]["midrank_table"]}
    m_nh  = {r["raw"]: r["pct"] for r in ns["NHANES_US_ES_weighted"]["midrank_table"]}
    m_ca  = {r["raw"]: r["pct"] for r in ns["CALI_ADULT_selfreport"]["midrank_table"]}
    m_cu  = {r["raw"]: r["pct"] for r in ns["CALI_UNIV_selfreport"]["midrank_table"]}

    rows = []
    for s in range(28):
        band = "Mínima" if s <= 4 else ("Leve" if s <= 9 else ("Moderada" if s <= 14 else ("Mod. sev." if s <= 19 else "Severa")))
        hl = 'fill: rgb("#F8F9FA"), ' if s in (5, 10, 15, 20) else ""
        pt, pse = pro[s]
        ep = eap_p[s]
        rows.append(
            f'  table.cell({hl})[*{s}*], table.cell({hl})[{band}], '
            f'table.cell({hl})[{fd(m_pe[s], 1)}], table.cell({hl})[{fd(m_pem[s], 1)}], '
            f'table.cell({hl})[{fd(m_pef[s], 1)}], table.cell({hl})[{fd(m_nh[s], 1)}], '
            f'table.cell({hl})[{fd(m_ca[s], 1)}], table.cell({hl})[{fd(m_cu[s], 1)}], '
            f'table.cell({hl})[*{fd(pt, 1)}* ({fd(pse, 1)})], '
            f'table.cell({hl})[{fd(ep["theta_eap"], 2)} ({fd(ep["se_theta"], 2)})],'
        )
    return "\n".join(rows)


def build_gad7_norm_table_rows() -> str:
    ns = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["gad7"]
    eap_g = {r["raw"]: r for r in LOCK["irt_grm_eap_personfit"]["gad7_NHIS_US_ES"]["eap_sum_table"]}
    pro = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["gad7"]["prosetta_promis_crosswalk"]}
    m_nh  = {r["raw"]: r["pct"] for r in ns["NHIS_US_ES_weighted"]["midrank_table"]}
    m_nhm = {r["raw"]: r["pct"] for r in ns["NHIS_US_ES_men"]["midrank_table"]}
    m_nhf = {r["raw"]: r["pct"] for r in ns["NHIS_US_ES_women"]["midrank_table"]}
    m_ca  = {r["raw"]: r["pct"] for r in ns["CALI_ADULT_selfreport"]["midrank_table"]}
    m_cu  = {r["raw"]: r["pct"] for r in ns["CALI_UNIV_selfreport"]["midrank_table"]}
    m_mx  = {r["raw"]: r["pct"] for r in ns["MX_MED_selfreport"]["midrank_table"]}

    rows = []
    for s in range(22):
        band = "Mínima" if s <= 4 else ("Leve" if s <= 9 else ("Moderada" if s <= 14 else "Severa"))
        hl = 'fill: rgb("#F8F9FA"), ' if s in (5, 10, 15) else ""
        pt, pse = pro[s]
        eg = eap_g[s]
        rows.append(
            f'  table.cell({hl})[*{s}*], table.cell({hl})[{band}], '
            f'table.cell({hl})[{fd(m_nh[s], 1)}], table.cell({hl})[{fd(m_nhm[s], 1)}], '
            f'table.cell({hl})[{fd(m_nhf[s], 1)}], table.cell({hl})[{fd(m_ca[s], 1)}], '
            f'table.cell({hl})[{fd(m_cu[s], 1)}], table.cell({hl})[{fd(m_mx[s], 1)}], '
            f'table.cell({hl})[*{fd(pt, 1)}* ({fd(pse, 1)})], '
            f'table.cell({hl})[{fd(eg["theta_eap"], 2)} ({fd(eg["se_theta"], 2)})],'
        )
    return "\n".join(rows)


def build_who5_rows() -> str:
    cw_all = LOCK["norms_lifespan_who5_drift"]["crosswalk_phq8_who5_spain"]
    cw = cw_all["2023_2025_combined"]
    c23 = cw_all["2023"]
    c25 = cw_all["2025"]
    rows = []
    for b in range(1, 6):
        r = cw["by_phq8_band"][str(b)]
        r23 = c23["by_phq8_band"][str(b)]
        r25 = c25["by_phq8_band"][str(b)]
        rows.append(
            f'  [*{esc(r["label"])}*], [{fi(r["n"])}], [{fd(r23["who5_mean_weighted"], 1)} / {fd(r25["who5_mean_weighted"], 1)}], '
            f'[{int(r["who5_median"])} ({int(r["who5_p25"])}–{int(r["who5_p75"])})], '
            f'[{fd(r["pct_who5_le50"], 1)} %], [{fd(r["pct_who5_le28"], 1)} %],'
        )
    return "\n".join(rows)


def build_reliability_rows() -> str:
    rel = LOCK["reliability_stratified"]
    rows = []
    blocks = [
        ("PHQ-9", rel["phq9"]["by_stratum"], ["ENDES_PE_2025", "ENDES_PE_2024", "NHANES_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED"], rel["phq9"]["within_group_meta_alpha"], rel["phq9"]["within_group_meta_omega_ord"]),
        ("PHQ-8", rel["phq8"]["by_stratum"], ["ENDES_PE_2025", "NHIS_US_ES", "NHANES_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED"], rel["phq8"]["within_group_meta_alpha"], rel["phq8"]["within_group_meta_omega_ord"]),
        ("GAD-7", rel["gad7"]["by_stratum"], ["NHIS_US_ES", "NHIS_US_HISP", "CALI_ADULT", "CALI_UNIV", "MX_MED"], rel["gad7"]["within_group_meta_alpha"], rel["gad7"]["within_group_meta_omega_ord"]),
        ("PHQ-ADS-16", rel["phq_ads16"]["by_stratum"], ["CALI_ADULT", "CALI_UNIV", "MX_MED"], rel["phq_ads16"]["within_group_meta_alpha"], rel["phq_ads16"]["within_group_meta_omega_ord"]),
        ("PHQ-ADS-15", rel["phq_ads15"]["by_stratum"], ["NHIS_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED"], rel["phq_ads15"]["within_group_meta_alpha"], rel["phq_ads15"]["within_group_meta_omega_ord"]),
    ]
    short_lbl = {
        "ENDES_PE_2025": "Perú Nacional (ENDES 2025, CAPI)",
        "ENDES_PE_2024": "Perú Nacional (ENDES 2024, CAPI)†",
        "NHIS_US_ES":    "EE. UU. Español estricto (NHIS, CAPI)",
        "NHIS_US_HISP":  "EE. UU. Hispanos extendido (NHIS)†",
        "NHANES_US_ES":  "EE. UU. Español estricto (NHANES, CAPI)",
        "CALI_ADULT":    "Colombia Adultos (Cali 2022, cara a cara)",
        "CALI_UNIV":     "Colombia Universitarios (Autoinf. digital)",
        "MX_MED":        "México Medicina (Autoinf. digital)",
    }
    for idx_b, (sc, mp, keys, ma, mo) in enumerate(blocks):
        if idx_b > 0:
            rows.append('  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),')
        for k in keys:
            r = mp[k]
            rows.append(
                f'  [*{sc}*], [{short_lbl[k]}], [{fi(r["n"])}], '
                f'[{fd(r["alpha"], 3)} ({fd(r["alpha_ci_low"], 3)}–{fd(r["alpha_ci_high"], 3)})], '
                f'[{fd(r["omega"], 3)}], [{fd(r["alpha_ordinal"], 3)}], [{fd(r["omega_ordinal"], 3)}],'
            )
        rows.append(
            f'  table.cell(fill: rgb("#F8F9FA"))[*{sc}*], '
            f'table.cell(fill: rgb("#F8F9FA"))[*Síntesis REML intragrupo (k = {ma["k_strata"]}, rango {fd(ma["range_min"], 3)}–{fd(ma["range_max"], 3)})*], '
            f'table.cell(fill: rgb("#F8F9FA"))[I² = {fd(ma["I2_pct"], 0)}~%], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(ma["meta_reml"], 3)}* ({fd(ma["ci_low"], 3)}–{fd(ma["ci_high"], 3)})], '
            f'table.cell(fill: rgb("#F8F9FA"))[N/A], '
            f'table.cell(fill: rgb("#F8F9FA"))[N/A], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(mo["meta_reml"], 3)}*],'
        )
    return "\n".join(rows)


def build_cfa_rows() -> str:
    cfa = LOCK["cfa_bifactor_wlsmv"]
    rows = []
    for lbl, obj in [
        ("PHQ-9 (1F) Perú ENDES 2025 (pond.)", cfa["phq9_1f_by_stratum"]["ENDES_PE_2025"]),
        ("PHQ-9 (1F) EE. UU. NHANES Esp. (pond.)", cfa["phq9_1f_by_stratum"]["NHANES_US_ES"]),
        ("PHQ-9 (1F) Cali Adultos 2022 (cara a cara)", cfa["phq9_1f_by_stratum"]["CALI_ADULT"]),
        ("PHQ-9 (1F) Colombia Universitarios (digital)", cfa["phq9_1f_by_stratum"]["CALI_UNIV"]),
        ("PHQ-9 (1F) México Medicina (digital)", cfa["phq9_1f_by_stratum"]["MX_MED"]),
        ("GAD-7 (1F) EE. UU. NHIS Esp. (pond.)", cfa["gad7_1f_by_stratum"]["NHIS_US_ES"]),
        ("GAD-7 (1F) Cali Adultos 2022 (cara a cara)", cfa["gad7_1f_by_stratum"]["CALI_ADULT"]),
        ("GAD-7 (1F) Colombia Universitarios (digital)", cfa["gad7_1f_by_stratum"]["CALI_UNIV"]),
        ("GAD-7 (1F) México Medicina (digital)", cfa["gad7_1f_by_stratum"]["MX_MED"]),
    ]:
        rows.append(
            f'  [{lbl}], [{fi(obj["n"])}], [{fd(obj["CFI"], 3)}], [{fd(obj["TLI"], 3)}], '
            f'[{fd(obj["RMSEA"], 3)} ({fd(obj["RMSEA_ci_low"], 3)}–{fd(obj["RMSEA_ci_high"], 3)})], '
            f'[{fd(obj["SRMR"], 3)}], [No],'
        )
    return "\n".join(rows)


def build_bifactor_rows() -> str:
    ads = LOCK["cfa_bifactor_wlsmv"]["phq_ads_rival_models"]
    rows = []
    for idx_b, (tag, key) in enumerate([
        ("Cali Adultos 2022 (PHQ-ADS-16)", "CALI_ADULT_16"),
        ("Cali Univ. (PHQ-ADS-16)", "CALI_UNIV_16"),
        ("México Med. (PHQ-ADS-16)", "MX_MED_16"),
        ("EE. UU. NHIS Esp. (PHQ-ADS-15)", "NHIS_ES_15"),
    ]):
        if idx_b > 0:
            rows.append('  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),')
        b = ads[key]
        m1, m2, mbi, ms1 = b["model_1f"], b["model_2f"], b["model_bifactor"], b["model_bifactor_s1"]
        rb, rs1 = mbi["rodriguez"], ms1["rodriguez"]
        bip_flag = "†" if rb.get("bipolar_s_dep") else ""
        rows.append(
            f'  [{tag} · 1F], [{fd(m1["CFI"], 3)}], [{fd(m1["RMSEA"], 3)}], [{fd(m1["SRMR"], 3)}], [N/A], [N/A], [N/A], [N/A],'
        )
        rows.append(
            f'  [{tag} · 2F (r = {fd(m2["r_latent_dep_anx"], 2)})], [{fd(m2["CFI"], 3)}], [{fd(m2["RMSEA"], 3)}], [{fd(m2["SRMR"], 3)}], [N/A], [N/A], [N/A], [N/A],'
        )
        rows.append(
            f'  [{tag} · Bifactor Sim.{bip_flag}], [{fd(mbi["CFI"], 3)}], [{fd(mbi["RMSEA"], 3)}], [{fd(mbi["SRMR"], 3)}], '
            f'[{fd(rb["omega_H"], 3)}], [{fd(rb["ECV"], 3)}], [{fd(rb["H_general"], 3)}], [{fd(rb["omega_HS_dep"], 2)} / {fd(rb["omega_HS_anx"], 2)}],'
        )
        rows.append(
            f'  table.cell(fill: rgb("#F8F9FA"))[*{tag} · Bifactor (S-1)*], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(ms1["CFI"], 3)}*], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(ms1["RMSEA"], 3)}*], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(ms1["SRMR"], 3)}*], '
            f'table.cell(fill: rgb("#F8F9FA"))[*{fd(rs1["omega_H"], 3)}*], '
            f'table.cell(fill: rgb("#F8F9FA"))[{fd(rs1["ECV"], 3)}], '
            f'table.cell(fill: rgb("#F8F9FA"))[{fd(rs1["H_general"], 3)}], '
            f'table.cell(fill: rgb("#F8F9FA"))[Ref. / {fd(rs1["omega_HS_anx"], 2)}],'
        )
    return "\n".join(rows)


def build_invariance_rows() -> str:
    inv = LOCK["invariance_dmacs_dif"]["invariance_svetina_wlsmv"]
    order = [
        ("phq9_sex_pe25", "PHQ-9 · Sexo (ENDES Perú 2025, CAPI)"),
        ("phq9_sex_cali", "PHQ-9 · Sexo (Cali Adultos 2022, cara a cara)"),
        ("gad7_sex_cali", "GAD-7 · Sexo (Cali Adultos 2022, cara a cara)"),
        ("gad7_sex_nhis", "GAD-7 · Sexo (EE. UU. NHIS Esp., CAPI)"),
        ("phq9_mode_capi_vs_self", "PHQ-9 · Contexto (CAPI Perú vs. Cali 2022 cara a cara)"),
        ("phq9_mode_capi_vs_self_balanced_1to1", "PHQ-9 · Contexto Balanceado 1:1 (n = 1.270 vs. 1.270)"),
        ("phq9_true_mode_capi_vs_digital_1to1", "PHQ-9 · Modo Puro 1:1 (CAPI Perú vs. Digital CO/MX)"),
        ("gad7_mode_capi_vs_self", "GAD-7 · Contexto (CAPI NHIS vs. Cali 2022 cara a cara)"),
        ("gad7_true_mode_capi_vs_digital_1to1", "GAD-7 · Modo Puro 1:1 (CAPI NHIS vs. Digital CO/MX)"),
        ("phq9_cohort_selfreport", "PHQ-9 · Cohortes LatAm (3 pares, incl. MX)"),
        ("gad7_cohort_selfreport", "GAD-7 · Cohortes LatAm (3 pares, incl. MX)"),
        ("phq9_jurisdiction_capi_pe_vs_us", "PHQ-9 · Jurisdicción CAPI (Perú vs. EE. UU.)"),
    ]
    rows = []
    for k, lbl in order:
        if k not in inv:
            continue
        x = inv[k]
        al = x["alignment"]
        hl = 'fill: rgb("#F8F9FA"), ' if ("1to1" in k or x["max_d_MACS"] >= 0.30) else ""
        rows.append(
            f'  table.cell({hl})[{lbl}], table.cell({hl})[{fd(x["configural"]["CFI"], 3)}], '
            f'table.cell({hl})[{fd(x["scalar"]["CFI"], 3)}], table.cell({hl})[{fd(x["scalar"]["dCFI_vs_conf"], 4, True)}], '
            f'table.cell({hl})[{fd(x["scalar"]["RMSEA"], 3)}], table.cell({hl})[{fd(al["R2_intercepts"], 3)}], '
            f'table.cell({hl})[*{fd(x["max_d_MACS"], 3)}*], table.cell({hl})[{fd(al["expected_test_score_bias_raw"], 2, True)}],'
        )
    return "\n".join(rows)


def build_dif_rows() -> str:
    dif = LOCK["invariance_dmacs_dif"]["dif_endes_pe2025"]
    names = {
        "PHQ1": "PHQ1 Anhedonia", "PHQ2": "PHQ2 Ánimo deprimido", "PHQ3": "PHQ3 Sueño",
        "PHQ4": "PHQ4 Fatiga", "PHQ5": "PHQ5 Apetito", "PHQ6": "PHQ6 Culpa",
        "PHQ7": "PHQ7 Concentración", "PHQ8": "PHQ8 Psicomotor (38 pal.)", "PHQ9": "PHQ9 Ideación muerte",
    }
    rows = []
    for it in [f"PHQ{i}" for i in range(1, 10)]:
        de = dif["education_primary_vs_higher"][it]
        dr = dif["area_rural_vs_urban"][it]
        da = dif["age_60plus_vs_18_59"][it]
        hl = 'fill: rgb("#F8F9FA"), ' if it in ("PHQ8", "PHQ9") else ""
        rows.append(
            f'  table.cell({hl})[*{names[it]}*], '
            f'table.cell({hl})[{fd(de["OR_uniform_given_rest"], 2)} ({fd(de["dR2_total"], 4)})], '
            f'table.cell({hl})[{fd(dr["OR_uniform_given_rest"], 2)} ({fd(dr["dR2_total"], 4)})], '
            f'table.cell({hl})[{fd(da["OR_uniform_given_rest"], 2)} ({fd(da["dR2_total"], 4)})], '
            f'table.cell({hl})[{esc(de["jodoin_gierl_class"])}],'
        )
    return "\n".join(rows)


def build_montecarlo_rows() -> str:
    mc = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["montecarlo_power_10k"]
    rows = []
    for k, r in mc.items():
        rows.append(
            f'  [{esc(r["stratum"])}], [{esc(r["effect"])}], [{fd(r["pct_zeros"], 1)} %], '
            f'[{fi(r["n_per_group_gpower_normal"])}], [{fd(r["actual_power_at_gpower_n_pct"], 1)} %], '
            f'[*{fi(r["n_per_group_mc_10k_80pct"])}*], [{fd(r["wilcoxon_power_at_mc_n_pct"], 1)} %], [{fd(r["inflation_ratio_vs_gpower"], 2)}x],'
        )
    return "\n".join(rows)


def build_loinc_rows() -> str:
    rows = []
    p9 = LOINC["panels"]["phq9_panel"]
    rows.append(f'  [*Panel PHQ-9*], [`{p9["loinc"]}`], [Panel oficial de 9 ítems PHQ-9 (Reported.PHQ)],')
    for it in p9["items"]:
        rows.append(f'  [{it["code"]}], [`{it["loinc"]}`], [{esc(it["text_es"])}],')
    # FIX #6: Explicit exact LOINC 69722-7 answer-code ordering (LA6572-7, LA6573-5, LA6575-0, LA6574-3)!
    rows.append(f'  [Dificultad func.], [`{p9["functional_difficulty_loinc"]}`], [Interferencia funcional (no suma; códigos ordenados: `LA6572-7` Nada, `LA6573-5` Un poco, `LA6575-0` Muy, `LA6574-3` Extremadamente difícil)],')
    rows.append(f'  [*Total PHQ-9*], [`{p9["total_score_loinc"]}`], [Puntuación total PHQ-9 (rango 0 a 27)],')
    rows.append('  table.hline(stroke: 0.35pt + rgb("#D1D5DB")),')
    g7 = LOINC["panels"]["gad7_panel"]
    rows.append(f'  [*Panel GAD-7*], [`{g7["loinc"]}`], [Panel oficial de 7 ítems GAD-7 (Reported.PHQ)],')
    for it in g7["items"]:
        rows.append(f'  [{it["code"]}], [`{it["loinc"]}`], [{esc(it["text_es"])}],')
    rows.append(f'  [*Total GAD-7*], [`{g7["total_score_loinc"]}`], [Puntuación total GAD-7 (rango 0 a 21)],')
    rows.append(f'  [*Panel PHQ-4*], [`{LOINC["panels"]["phq4_reference_panel"]["loinc"]}`], [Referencia ultrabreve PHQ-2 + GAD-2 (respuestas frecuentes: `LA6568-5`, `LA6569-3`, `LA6570-1`, `LA6571-9`)],')
    return "\n".join(rows)


def build_master_manual():
    inv = LOCK["inventory_summary"]
    het = LOCK["networks_quadrants_heterogeneity"]["heterogeneity_dual_algo"]
    i9  = LOCK["networks_quadrants_heterogeneity"]["item9_massive_audit"]
    bt  = LOCK["networks_quadrants_heterogeneity"]["bipolar_trap_peru_yachay_clinical"]
    net_rep = LOCK["networks_quadrants_heterogeneity"]["networks"]["replicability"]
    cw_all = LOCK["norms_lifespan_who5_drift"]["crosswalk_phq8_who5_spain"]
    cw, cw23, cw25 = cw_all["2023_2025_combined"], cw_all["2023"], cw_all["2025"]
    dis = LOCK["norms_lifespan_who5_drift"]["functional_disability_weighted"]
    mv  = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["multiverse_sensitivity"]
    bp  = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["bayesian_ppv_npv"]
    rci = LOCK["bayesian_rci_mcid_montecarlo_multiverse"]["rci_stratified"]
    irt = LOCK["irt_grm_eap_personfit"]
    ls  = LOCK["norms_lifespan_who5_drift"]["lifespan_norms_pe2025_phq9"]
    inv_m = LOCK["invariance_dmacs_dif"]["invariance_svetina_wlsmv"]
    ns_p = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["phq9"]
    ns_g = LOCK["norms_lifespan_who5_drift"]["norms_stratified"]["gad7"]

    # Language breakdown
    n_eng_us = (inv["nhis_us_hispanic_2019_2025_complete"] - inv["nhis_us_spanish_strict_2019_2025"]) + (inv["nhanes_us_hispanic_2013_2023"] - inv["nhanes_us_spanish_strict_2013_2018"])
    n_es_strict = inv["total_hispanic_protocols_analyzed"] - n_eng_us

    # FIX #4: Exact strict-Spanish Item-9 audit N (5 Spanish strata summing 188.607 = exact match with Fig 5A!)
    n_i9_strict_es = (
        i9["ENDES_PE_2018_2025"]["n"]
        + i9["NHANES_US_ES"]["n"]
        + i9["CALI_ADULT"]["n"]
        + i9["CALI_UNIV"]["n"]
        + i9["MX_MED"]["n"]
    )

    # Lifespan argmin
    min_f = min(ls["F"], key=lambda r: r["P90"])
    min_m = min(ls["M"], key=lambda r: r["P90"])
    f20 = next(r for r in ls["F"] if r["age"] == 20)
    f65 = next(r for r in ls["F"] if r["age"] == 65)
    f80 = next(r for r in ls["F"] if r["age"] == 80)
    m20 = next(r for r in ls["M"] if r["age"] == 20)
    m80 = next(r for r in ls["M"] if r["age"] == 80)

    # Dynamic Z_RCI helpers
    eap_p = {r["raw"]: (r["theta_eap"], r["se_theta"]) for r in irt["phq9_ENDES_PE_2025"]["eap_sum_table"]}
    eap_g = {r["raw"]: (r["theta_eap"], r["se_theta"]) for r in irt["gad7_NHIS_US_ES"]["eap_sum_table"]}
    pro_p = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["phq9"]["prosetta_promis_crosswalk"]}
    pro_g = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["gad7"]["prosetta_promis_crosswalk"]}
    def z_irt_p(t1, t2):
        th1, se1 = eap_p[t1]; th2, se2 = eap_p[t2]
        return (th2 - th1) / math.sqrt(se1**2 + se2**2)
    def z_irt_g(t1, t2):
        th1, se1 = eap_g[t1]; th2, se2 = eap_g[t2]
        return (th2 - th1) / math.sqrt(se1**2 + se2**2)
    za, zb, zc = z_irt_p(18, 7), z_irt_p(16, 12), z_irt_p(6, 17)

    # Worked Case in Parte I Cap. 2 (T0: PHQ-9=16, GAD-7=12 -> T1 at 4 weeks: PHQ-9=7, GAD-7=5)
    wk_p0_pct_ca = next(r["pct"] for r in ns_p["CALI_ADULT_selfreport"]["midrank_table"] if r["raw"] == 16)
    wk_g0_pct_ca = next(r["pct"] for r in ns_g["CALI_ADULT_selfreport"]["midrank_table"] if r["raw"] == 12)
    wk_z_phq = z_irt_p(16, 7)
    wk_z_gad = z_irt_g(12, 5)

    # Classical RCI ranges
    rci_gad_capi_lo = min(rci["gad7_NHIS_US_ES"]["rci95_omega_pts"], rci["gad7_NHIS_US_ES"]["rci95_rtt_pts"])
    rci_gad_capi_hi = max(rci["gad7_NHIS_US_ES"]["rci95_omega_pts"], rci["gad7_NHIS_US_ES"]["rci95_rtt_pts"])
    rci_gad_auto_lo = min(rci["gad7_CALI_ADULT"]["rci95_omega_pts"], rci["gad7_CALI_UNIV"]["rci95_omega_pts"])
    rci_gad_auto_hi = max(rci["gad7_CALI_ADULT"]["rci95_rtt_pts"], rci["gad7_CALI_UNIV"]["rci95_rtt_pts"])

    # Non-extreme Zh and Guttman
    zh_phq_ne = [irt[k]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"] for k in ("phq9_CALI_ADULT", "phq9_ENDES_PE_2025", "phq9_CALI_UNIV")]
    zh_gad_ne = [irt[k]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"] for k in ("gad7_CALI_ADULT", "gad7_NHIS_US_ES", "gad7_CALI_UNIV")]
    gt_phq = [irt[k]["person_fit"]["guttman_p99"] for k in ("phq9_ENDES_PE_2025", "phq9_CALI_ADULT", "phq9_CALI_UNIV")]
    gt_gad = [irt[k]["person_fit"]["guttman_p99"] for k in ("gad7_NHIS_US_ES", "gad7_CALI_ADULT", "gad7_CALI_UNIV")]

    # DIF ordinal
    dif = LOCK["invariance_dmacs_dif"]["dif_endes_pe2025"]
    dif_p8_r2s = [dif[g]["PHQ8"]["dR2_total"] for g in ("education_primary_vs_higher", "area_rural_vs_urban", "age_60plus_vs_18_59")]
    dif_p9_ed = dif["education_primary_vs_higher"]["PHQ9"]
    dif_p9_ag = dif["age_60plus_vs_18_59"]["PHQ9"]

    # Invariance contrasts (context 1:1 AND true digital mode 1:1)
    bal_ctx = inv_m["phq9_mode_capi_vs_self_balanced_1to1"]
    true_p = inv_m["phq9_true_mode_capi_vs_digital_1to1"]
    true_g = inv_m["gad7_true_mode_capi_vs_digital_1to1"]

    # Bayesian PPV/NPV Plummer exact (cutoff >= 10 AND optimal >= 8)
    bp_p = bp["phq9_ge10_negeri2021"]
    bp_g10 = bp["gad7_ge10_plummer2016"]
    bp_g8 = bp["gad7_ge8_plummer2016_optimal"]

    # Integrated Parte III Appendices from single source of truth
    appendices_typ = get_integrated_appendices_typst(LOCK, SPEC)

    src = f"""// ==============================================================================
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
    top: if y == 0 {{ 0.9pt + ink }} else {{ 0.35pt + rule-light }},
    bottom: 0.35pt + rule-light,
    left: none,
    right: none,
  ),
  align: (left + top, left + top),
  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Instrumentos]],
  [#text(font: font-serif, size: 8.8pt)[Cuestionario sobre la Salud del Paciente (PHQ-9 y PHQ-8), Escala del Trastorno de Ansiedad Generalizada (GAD-7) y Escala Combinada de Ansiedad y Depresión (PHQ-ADS-16 y PHQ-ADS-15).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Base empírica y alcance geográfico]],
  [#text(font: font-serif, size: 8.8pt)[{fi(inv["total_hispanic_protocols_analyzed"])} protocolos primarios auditados ({fi(n_es_strict)} en español estricto y {fi(n_eng_us)} en hispanos de Estados Unidos entrevistados en inglés como contraste lingüístico). Cobertura probabilística nacional en Perú (ENDES 2018–2025), España (INE EESE/ESdE 2020–2025) y Estados Unidos (NHIS/NHANES), complementada con muestras urbanas y universitarias de Colombia y México y cohorte clínica ambulatoria de Lima, Perú. Cono Sur, Ecuador y Centroamérica se incorporarán en la edición v2.0.]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Estándares técnicos]],
  [#text(font: font-serif, size: 8.8pt)[AERA/APA/NCME (2014), ITC (2018), COSMIN Reporting Guideline 2.0 (2025), CET-R (2016), STROBE (2007), LOINC (30 códigos verificados) y HL7 FHIR R4.]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Licenciamiento]],
  [#text(font: font-serif, size: 8.8pt)[Manual, baremos abiertos, figuras y apéndices bajo *CC BY 4.0 Internacional* (Cláusula de No Endoso, Secc. 2(a)(6)). Código fuente y software bajo *Licencia MIT*. Reactivos literales de uso libre sin permiso ni regalías (copyright retenido por Pfizer Inc., liberación gratuita del 21 de julio de 2010).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Autor responsable]],
  [#text(font: font-serif, size: 8.8pt)[Jaime Alexander Imbaquingo Castro · ORCID: `https://orcid.org/0009-0001-3526-946X`]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Portal y DOI]],
  [#text(font: font-serif, size: 8.8pt)[`https://somosbivec.com/phq-gad/` · `https://github.com/bivecglobal/bivec-phq-ads-es` · Registro DOI en curso (Concept DOI Zenodo y Crossref PsyArXiv en depósito v1.0).]],

  [#text(font: font-sans, size: 8.2pt, weight: "semibold", fill: ink-sec)[Verificación `SHA-256`]],
  [#text(font: font-mono, size: 7.9pt, fill: ink-sec)[`{LOCK_SHA[:40]}...`]],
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

*Identificación de la obra:* _Manual Técnico: Escalas de Depresión y Ansiedad PHQ-9 y GAD-7 en Español (incluye PHQ-8 y Escala Combinada PHQ-ADS)_. Manual Técnico N.° 02 (`BIVEC-MT-02 · PHQ-GAD-ES`), Primera Edición, Versión 1.0, 2026. Autor responsable: Jaime Alexander Imbaquingo Castro (`ORCID: 0009-0001-3526-946X`). Editado por BIVEC Open Lab (`https://somosbivec.com/`), Ecuador.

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

*Nota técnica de reproducibilidad y transparencia metodológica:* Todas las estimaciones de esta obra proceden de microdatos oficiales primarios y repositorios abiertos verificados, estratificados por país, población y modalidad de aplicación. Cada tabla numérica y figura se compila de forma determinista desde `lock/psychometric_results.lock.json` bajo `R 4.5.1` (`lavaan`, `mirt`, `survey`, `qgraph`, `sirt`, `metafor`, `quantreg`, `MASS`) y `Typst`. Antes de estimar modelos psicométricos, se verificó la exactitud de recodificación y ponderación frente a las cifras oficiales publicadas por el INE de España y el INEI de Perú (Tabla 6, Capítulo 4), registrando divergencias máximas de 0,04 puntos porcentuales. Se emplearon herramientas de asistencia computacional como apoyo en programación y edición técnica; todos los microdatos primarios, modelos estadísticos, resultados numéricos y criterios clínicos fueron verificados y son responsabilidad exclusiva del autor.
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

#show outline.entry.where(level: 1): it => {{
  v(5pt, weak: true)
  text(font: font-serif, size: 9.4pt, weight: "bold", fill: ink)[#it]
}}
#show outline.entry.where(level: 2): it => {{
  text(font: font-sans, size: 8.5pt, fill: ink-sec)[#it]
}}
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

*Paso 1 · Lectura de la hoja y puntuaciones directas (T0):* En el PHQ-9 marcó `[2, 2, 3, 2, 1, 2, 2, 1, 1]`, lo que suma *PHQ-9 = 16* (banda *Moderadamente severa*) y *PHQ-8 = 15*, con dificultad funcional = *2* ("Muy difícil"). En el GAD-7 marcó `[2, 2, 2, 2, 1, 2, 1]`, sumando *GAD-7 = 12* (banda *Moderada*). La suma combinada asciende a *PHQ-ADS-16 = 28* (banda *Moderado*, próximo al umbral severo de 30).

*Paso 2 · Cuadrante, Algoritmo Dual y controles de seguridad:* Dado que PHQ-9 ≥ 10 y GAD-7 ≥ 10, la paciente se ubica en el *Cuadrante Q4 (comorbilidad mixta depresivo-ansiosa)*. Ambos síntomas nucleares DSM-5 están presentes (`PHQ1 = 2` y `PHQ2 = 2`, con 6 síntomas ≥ 2 más Ítem 9 = 1), descartando un falso positivo puramente somático (`Bit 64` inactivo). Sin embargo, dos controles resultan obligatorios antes de planificar el abordaje: primero, al marcar *Ítem 9 = 1*, se activa la entrevista de seguridad (`Bit 16`) con valoración estructurada C-SSRS y plan de protección; segundo, al superar PHQ-9 ≥ 10, se tamizan antecedentes de hipomanía (HCL-32 o MDQ) para descartar depresión bipolar antes de considerar cualquier derivación farmacológica.

*Paso 3 · Ubicación normativa e internacional:* Como referencia comunitaria urbana en consulta, en la Tabla 2 un PHQ-9 = 16 corresponde al *percentil {fd(wk_p0_pct_ca, 1)}* en adultos urbanos (Cali 2022), a una puntuación internacional *PROMIS T = {fd(pro_p[16][0], 1)}* (EE = {fd(pro_p[16][1], 1)}) y a un rasgo latente *θ = {fd(eap_p[16][0], 2)}* (SE = {fd(eap_p[16][1], 2)}). En la Tabla 3, un GAD-7 = 12 equivale al *percentil {fd(wk_g0_pct_ca, 1)}* en adultos urbanos, *PROMIS T = {fd(pro_g[12][0], 1)}* (EE = {fd(pro_g[12][1], 1)}) y *θ = {fd(eap_g[12][0], 2)}* (SE = {fd(eap_g[12][1], 2)}).

*Paso 4 · Seguimiento longitudinal 3D a las 4 semanas (T1):* Tras cuatro sesiones de intervención (28 días, superando el periodo de cautela de 7 días de Shrout et al., 2018), la paciente puntúa *PHQ-9 = 7* (Ítem 9 = 0) y *GAD-7 = 5* (*PHQ-ADS-16 = 12*). Ambas escalas satisfacen simultáneamente los tres criterios de mejoría real: en PHQ-9 logra una reducción del *56,3 %* (supera el MCID del 20 % y la respuesta ≥ 50 %), un índice individualizado *Z#sub[RCI] = {fd(wk_z_phq, 2, True)}* (≤ -1,96, cambio fiable al 95 %) y remisión clínica (\\< 10); en GAD-7 alcanza una reducción del *58,3 %*, *Z#sub[RCI] = {fd(wk_z_gad, 2, True)}* (≤ -1,96) y remisión bajo 10.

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
{build_phq9_norm_table_rows()}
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
{build_gad7_norm_table_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[NHIS ES/H/M = EE. UU. NHIS 2019–2025 entrevista estricta en español ponderada (n = 2.323, CAPI); CO 2022 = Cali Adultos 2022 encuesta urbana cara a cara (n = 1.270); CO Uni. (n = 2.992) y MX Med. (n = 765) = autoinforme digital. PROMIS T verificado contra Schalet et al. (2014, Tabla 3). θ EAP calibrado en NHIS Español.]

== Puente nacional España WHO-5 ↔ PHQ-8 y normas de ciclo vital (18–85+)

La aplicación simultánea del Índice de Bienestar *WHO-5* @topp2015who5 y el *PHQ-8* en las encuestas nacionales oficiales de España (`ESdE 2023` y `ESdE 2025`, n = {fi(cw["n_valid_both"])} adultos ponderados) permite traducir de forma empírica ambos cribados en atención primaria. Debido al cambio parcial de modalidad señalado por el INE entre 2023 y 2025, se reportan primero las cifras por ola: en *ESdE 2023* (n = {fi(cw23["n_valid_both"])}), el WHO-5 alcanza una AUC ponderada de {fd(cw23["weighted_auc_who5_for_phq8_ge10"], 4)}, con sensibilidad del {fd(cw23["cutoff_le50"]["sensitivity"], 1)} % y especificidad del {fd(cw23["cutoff_le50"]["specificity"], 1)} % en WHO-5 ≤ 50 (anclaje equipercentil para PHQ-8 = 10 en *WHO-5 = {int(cw23["equipercentile_anchors"]["who5_equiv_phq8_10"])}*); en *ESdE 2025* (n = {fi(cw25["n_valid_both"])}), la AUC asciende a {fd(cw25["weighted_auc_who5_for_phq8_ge10"], 4)}, la sensibilidad en WHO-5 ≤ 50 sube a {fd(cw25["cutoff_le50"]["sensitivity"], 1)} % (especificidad {fd(cw25["cutoff_le50"]["specificity"], 1)} %) y el punto equipercentil se sitúa en *WHO-5 = {int(cw25["equipercentile_anchors"]["who5_equiv_phq8_10"])}*. En el conjunto 2023–2025 (AUC = {fd(cw["weighted_auc_who5_for_phq8_ge10"], 4)}, equipercentil = {int(cw["equipercentile_anchors"]["who5_equiv_phq8_10"])}), el umbral estricto WHO-5 ≤ 28 logra una especificidad del {fd(cw["cutoff_le28"]["specificity"], 1)} % (Tabla 4).

#table-caption("4", "Distribución ponderada del Índice WHO-5 por banda oficial PHQ-8 en España (INE ESdE 2023 y 2025, n = {fi(cw["n_valid_both"])}).")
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
{build_who5_rows()}
    table.hline(stroke: 1.0pt + ink),
  )
]
#table-note[Estimaciones ponderadas mediante `FACTORADULTO` sobre microdatos oficiales del INE España. Las medias se desglosan por ola para transparentar el cambio parcial de modo entre ESdE 2023 y ESdE 2025.]

Por su parte, la regresión cuantílica ponderada con splines naturales sobre ENDES Perú 2025 (n = 28.438, edades de 18 a 85 años, corte transversal) muestra una trayectoria en forma de U a lo largo de la adultez (Figura 1B): el percentil 90 femenino desciende desde {fd(f20["P90"], 1)} a los 20 años hasta su mínimo exacto de *{fd(min_f["P90"], 1)} a los {int(min_f["age"])} años*, y vuelve a ascender progresivamente hacia la adultez mayor ({fd(f65["P90"], 1)} a los 65 años y {fd(f80["P90"], 1)} a los 80 años, con P95 = {fd(f80["P95"], 1)}). En hombres se observa una trayectoria paralela en un nivel inferior (P90 = {fd(m20["P90"], 1)} a los 20 años, mínimo exacto de *{fd(min_m["P90"], 1)} a los {int(min_m["age"])} años*, y {fd(m80["P90"], 1)} a los 80 años).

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

Mezclar encuestas probabilísticas de hogares con muestras universitarias digitales produce un tamaño muestral aparente muy elevado que no describe adecuadamente a ninguna población clínica concreta. Esta edición adopta la estratificación estricta por país, población y modalidad de entrevista, registrando la huella criptográfica (`SHA-256` en `data/raw/manifest_sources.json`) de los 33 archivos primarios descargados de organismos oficiales y repositorios científicos abiertos. En total se analizaron {fi(inv["total_hispanic_protocols_analyzed"])} protocolos: {fi(n_es_strict)} administrados estrictamente en español y {fi(n_eng_us)} en población hispana de Estados Unidos entrevistada en inglés (conservados únicamente como contraste lingüístico y nunca combinados en baremos en español).

#table-caption("5", "Inventario de fuentes primarias abiertas analizadas (N total = {fi(inv["total_hispanic_protocols_analyzed"])} protocolos).")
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
  [*INEI ENDES* @inei2026endes], [Perú (2018–2025, 6 olas)], [CAPI domiciliario (`svydesign` PSU)], [{fi(inv["endes_peru_2018_2025_complete_15plus"])} (≥ 15 a); {fi(inv["endes_peru_2025_adults_18plus"])} (2025 ≥ 18 a)†], [PHQ-9, PHQ-8, `QS702`], [Baremos ponderados, ciclo vital 18–85+, WLSMV, DIF ordinal, TRI-EAP, deriva 2018–2025 y auditoría Ítem 9.],
  [*INE España* @ine2021eese2020 @ine2025esde2023 @ine2026esde2025], [España (2020, 2023, 2025)], [Ponderado nacional #linebreak() (#text(font: font-mono, size: 7.0pt)[FACTORADULTO])], [62.628 válidos ({fi(inv["spain_esde_2023_2025_valid_who5_phq8"])} WHO-5)], [Bandas PHQ-8, Cuadro activo, WHO-5], [Convergencia oficial INE (≤ 0,04 pp), deriva 2020–2025 y tabla puente WHO-5 ↔ PHQ-8 por ola.],
  [*CDC NHIS* @nchs2020nhis @nchs2023nhis @nchs2026nhis2025], [EE. UU. (2019, 2022, 2025)], [CAPI complejo (`WTFA_A` + PSU)], [{fi(inv["nhis_us_hispanic_2019_2025_complete"])} hisp. ({fi(inv["nhis_us_spanish_strict_2019_2025"])} español)], [PHQ-8, GAD-7, PHQ-ADS-15], [Baremos ponderados GAD-7/PHQ-8 en español, WLSMV Bifactor-15, TRI-EAP GAD-7 y redes CAPI.],
  [*CDC NHANES* @nchs2024nhanes], [EE. UU. (2013–2023, 4 ciclos)], [CAPI complejo (`WTMEC2YR`)], [{fi(inv["nhanes_us_hispanic_2013_2023"])} hisp. ({fi(inv["nhanes_us_spanish_strict_2013_2018"])} español)], [PHQ-9, PHQ-8, `DPQ100`], [Curva ponderada de discapacidad `DPQ100`, invarianza CAPI transnacional y baremos PHQ-9.],
  [*Cali Adultos* @martinez2024cali], [Colombia (2022)], [Encuesta urbana cara a cara], [{fi(inv["cali_adult_face2face_2022"])}], [PHQ-9, GAD-7, PHQ-ADS-16], [Baremos adultos urbanos, AFC/Bifactor-16, redes EBICglasso y contraste frente a CAPI nacional.],
  [*Cali Universitarios* @martinez2022students @martinez2024data], [Colombia (2022)], [Autoinforme digital], [{fi(inv["cali_univ_selfreport"])}], [PHQ-9, GAD-7, PHQ-ADS-16], [Baremos universitarios, contraste de modo puro CAPI vs. digital, replicabilidad de redes y ajuste `Zh`.],
  [*Medicina México* @lopeztavera2018mxmed], [México (2018)], [Autoinforme digital], [{fi(inv["mx_med_selfreport"])}], [PHQ-9, GAD-7, PHQ-ADS-16], [Replicación en ciencias de la salud, contraste de modo puro, Algoritmo Dual somático y redes puente.],
  [*Clínica YACHAY* @villarrealzegarra2025bipolar], [Perú, Lima (2025)], [Clínica psiquiátrica ambulatoria], [{fi(inv["peru_yachay_clinical_outpatients_bipolar_audit"])}], [PHQ-9, GAD-7, HCL-32, MDQ], [Prueba empírica de la Trampa Bipolar (depresión bipolar CIE-10 F31 frente a depresión unipolar F32/F33).],
  table.hline(stroke: 1.0pt + ink),
)
#table-note[† En ENDES 2025 adultos (≥ 18 años) existen 28.599 protocolos completos para análisis no ponderados y 28.438 con factor de expansión positivo (`PESO15_AMAS > 0`); los 161 registros sin factor válido se excluyen de las estimaciones ponderadas.]

*Verificación de diccionarios, convergencia oficial y exclusiones:* Antes de estimar modelos psicométricos, se contrastó la exactitud de recodificación y ponderación frente a las cifras oficiales publicadas por el INE de España y el INEI de Perú (Tabla 6), obteniendo divergencias máximas de 0,04 puntos porcentuales. Durante la inspección primaria se comprobó que el depósito de Honduras en Zenodo (`10.5281/zenodo.24543189`) permanece bajo acceso restringido (`HTTP 403`), por lo que quedó fuera de esta edición. Asimismo, la lectura directa de los libros de códigos oficiales evitó tres errores habituales en análisis secundarios: en `CSALUD01` (ENDES Perú) las variables `QS700A–QS700I` no siguen la numeración estándar `PHQ1–PHQ9` (`QS700I` corresponde al Ítem 6 de culpa, `QS700F` al Ítem 7 de concentración, `QS700G` al Ítem 8 psicomotor y `QS700H` al Ítem 9 de ideación); la interferencia funcional `QS702` se codifica en sentido inverso (1 = Mucho, 2 = Poco, 3 = Nada); y los microdatos públicos del INE España (`EESE 2020`, `ESdE 2023`, `ESdE 2025`) publican únicamente variables derivadas por secreto estadístico, por lo que los modelos factoriales de ítems se restringen a las fuentes con reactivos individuales.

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
{build_benchmark_rows()}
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

La Figura 2 muestra dos hechos determinantes para el uso clínico. En el Panel A, las prevalencias nacionales oscilan con el ciclo epidemiológico: en Perú (ENDES ≥ 18 años), el PHQ-9 ≥ 10 pasó de 6,40 % en 2018 a 8,03 % en 2024 y descendió a 6,91 % en 2025; en España los cuadros depresivos activos pasaron de 5,36 % (2020) a 14,62 % (2023) y 16,24 % (2025, con cambio parcial de modo reportado por el INE); y en hispanos de Estados Unidos (NHIS) el PHQ-8 ≥ 10 se ubicó en 6,34 % (2019), 6,96 % (2022) y 5,22 % (2025). En el Panel B se observa la distancia sostenida entre entrevistas domiciliarias CAPI (M = {fd(ns_p["ENDES_PE_2025_general"]["mean"], 2)} en Perú y {fd(ns_p["NHANES_US_ES_weighted"]["mean"], 2)} en NHANES español), encuesta urbana cara a cara (M = {fd(ns_p["CALI_ADULT_selfreport"]["mean"], 2)} en Cali 2022) y autoinforme digital universitario (M = {fd(ns_p["MX_MED_selfreport"]["mean"], 2)} en México Medicina y {fd(ns_p["CALI_UNIV_selfreport"]["mean"], 2)} en universitarios de Colombia).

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
{build_reliability_rows()}
  table.hline(stroke: 1.0pt + ink),
)
]
#table-note[Los estratos marcados con daga (†) se presentan como contraste longitudinal (ENDES 2024) o lingüístico extendido (NHIS Hispanos inglés + español) y no ingresan en la síntesis REML primaria (`k = 5` en PHQ-9, `k = 4` en GAD-7) para evitar doble conteo. La columna α (IC 95 %) muestra el IC bootstrap por estrato y el IC 95 % REML en cada fila de síntesis.]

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
{build_cfa_rows()}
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
{build_bifactor_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[† Los modelos Bifactor Simétricos marcados con daga presentaron factor específico depresivo bipolar (`bipolar_s_dep = TRUE`, con cargas residuales negativas entre -0,16 y -0,34 en PHQ2, PHQ6 y PHQ9), anomalía descrita por Eid et al. (2017) que el modelo asimétrico *Bifactor (S-1)* corrige por completo (`CFI = 0,974–0,994`, ω#sub[H] = 0,864–0,944, `ECV = 0,817–0,935`).]

En tres de los cuatro estratos, el Bifactor simétrico sufre colapso del factor específico depresivo (ω#sub[HS] = 0,002–0,005), mientras que el modelo *Bifactor (S-1)* resuelve la identificación anómala manteniendo ajuste sobresaliente (`CFI = 0,974–0,994`, `RMSEA = 0,027–0,068`, `SRMR = 0,028–0,053`), con un factor general dominante que explica del 81,7 % al 93,5 % de la varianza común (ω#sub[H] = 0,864–0,944) y varianza específica residual coherente en ansiedad (ω#sub[HS] = 0,12–0,29).

*Sensibilidad Multiverso:* En ENDES Perú 2025 (n = 28.438), el PHQ-9 bajo `WLSMV` ponderado obtiene `CFI = {fd(mv["pe25_phq9_wlsmv_weighted"]["CFI"], 4)}`, `RMSEA = {fd(mv["pe25_phq9_wlsmv_weighted"]["RMSEA"], 4)}` y `SRMR = {fd(mv["pe25_phq9_wlsmv_weighted"]["SRMR"], 4)}`. Sin ponderación, el `CFI` se mantiene en `{fd(mv["pe25_phq9_wlsmv_unweighted"]["CFI"], 4)}` (`SRMR = {fd(mv["pe25_phq9_wlsmv_unweighted"]["SRMR"], 4)}`), pero el `RMSEA` sube a `{fd(mv["pe25_phq9_wlsmv_unweighted"]["RMSEA"], 4)}` (reflejando que los pesos muestrales en `lavaan` sin corrección PSU atenúan la escala del `RMSEA`, limitación detallada en §7.5). En contraste, tratar los ítems ordinales como continuos con `MLR` reduce el `CFI` a `{fd(mv["pe25_phq9_mlr_continuous"]["CFI"], 4)}` (`RMSEA = {fd(mv["pe25_phq9_mlr_continuous"]["RMSEA"], 4)}`). En Cali Adultos 2022 (PHQ-ADS-16), `WLSMV` (`CFI = {fd(mv["cali_ads16_bifactor_wlsmv"]["CFI"], 4)}`, `RMSEA = {fd(mv["cali_ads16_bifactor_wlsmv"]["RMSEA"], 4)}`) también supera al equivalente continuo `MLR` (`CFI = {fd(mv["cali_ads16_bifactor_mlr"]["CFI"], 4)}`, `RMSEA = {fd(mv["cali_ads16_bifactor_mlr"]["RMSEA"], 4)}`).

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
{build_invariance_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Modelos multigrupo WLSMV no ponderados. En contrastes de tres grupos, `Max d_MACS` y `ETS` (sesgo esperado en puntuación total) corresponden al peor par entre los tres pares posibles bajo aproximación lineal `MLR` alineada @nye2011dmacs @asparouhov2014alignment.]

Todos los contrastes por sexo superan holgadamente la invarianza escalar (`|ΔCFI| ≤ 0,001`, `R² interceptos ≥ 0,996`, `Max d_MACS ≤ 0,174`), coincidiendo con estudios latinoamericanos recientes @villarrealzegarra2019peru @caldichoury2025latamphq9 @lopez2025latamgad7. En contraste, al balancear 1:1 el tamaño muestral entre CAPI nacional de Perú y encuesta urbana de Cali 2022 (`n = 1.270` por grupo), la caída de ajuste pasa de `ΔCFI = -0,0008` a `{fd(bal_ctx["scalar"]["dCFI_vs_conf"], 4, True)}` con `Max d_MACS = {fd(bal_ctx["max_d_MACS"], 3)}`. Más aún, en el contraste de *modo puro 1:1* entre entrevista CAPI y autoinforme digital (`n = 3.757` por grupo en PHQ-9; `n = 2.323` en GAD-7), el PHQ-9 registra `ΔCFI = {fd(true_p["scalar"]["dCFI_vs_conf"], 4, True)}` y `Max d_MACS = {fd(true_p["max_d_MACS"], 3)}` (sesgo esperado `{fd(true_p["alignment"]["expected_test_score_bias_raw"], 2, True)}` pts), mientras que el GAD-7 muestra mayor estabilidad (`ΔCFI = {fd(true_g["scalar"]["dCFI_vs_conf"], 4, True)}`, `Max d_MACS = {fd(true_g["max_d_MACS"], 3)}`). Entre cohortes latinoamericanas surgen diferencias focalizadas al contrastar medicina de México frente a Colombia (`Max d_MACS = {fd(inv_m["phq9_cohort_selfreport"]["max_d_MACS"], 3)}` en PHQ-9 y `{fd(inv_m["gad7_cohort_selfreport"]["max_d_MACS"], 3)}` en GAD-7).

*Auditoría DIF ordinal en ENDES Perú 2025 (n = 28.599):* Mediante regresión logística ordinal de momios proporcionales (`MASS::polr` sobre las cuatro categorías intactas 0–3) condicional al puntaje restante, se evaluó el cambio de R² de #cite(<nagelkerke1991r2>, form: "prose") con los umbrales de #cite(<jodoin2001dif>, form: "prose") (ΔR² \\< 0,035 despreciable; 0,035–0,070 moderado; \\> 0,070 grande; Tabla 11).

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
{build_dif_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Cada celda reporta razón de momios uniforme (`OR`) condicional al puntaje restante y cambio total de pseudo-R² de Nagelkerke (`ΔR²`) entre paréntesis.]

En los 27 contrastes ordinales, el efecto global del DIF es psicométricamente despreciable (ΔR² \\< 0,035), incluso en el extenso Ítem 8 psicomotor de 38 palabras (`ΔR² = {fd(min(dif_p8_r2s), 4)}` a `{fd(max(dif_p8_r2s), 4)}`). No obstante, las razones de momios revelan un matiz relevante en el *Ítem 9*: a igual carga en los otros ocho síntomas, los adultos mayores de 60 años (`OR = {fd(dif_p9_ag["OR_uniform_given_rest"], 2)}`) y las personas con escolaridad básica o sin nivel (`OR = {fd(dif_p9_ed["OR_uniform_given_rest"], 2)}`) endosan el Ítem 9 con más del doble de frecuencia relativa, lo cual suele reflejar ideación pasiva de fin de vida en población geriátrica o rural y amerita entrevista aclaratoria respetuosa sin omitir nunca el reactivo.

= Calibración TRI-MRG, Redes de Comorbilidad, Validez Externa y Seguridad

== Modelo de Respuesta Graduada (Samejima), CSEM y Ajuste de Personas

#in-practice[PHQ-9 y GAD-7 alcanzan su máxima precisión justo en la zona donde se toman decisiones terapéuticas (puntuaciones entre 10 y 20), mientras que cerca de 0 tienen el triple de incertidumbre por efecto suelo.]

La Teoría Clásica de los Tests supone un único error de medida constante en toda la escala, supuesto inexacto en medidas clínicas con fuerte efecto suelo. Mediante el Modelo de Respuesta Graduada @samejima1969grm ajustado con `mirt` dentro de estratos homogéneos, se obtuvieron las curvas de información de Fisher y el Error Estándar Condicional de Medida (`CSEM = SE(θ)`) para cada puntuación directa (Figura 3).

En el PHQ-9 (ENDES Perú 2025, n calibración = 12.000 de 28.599), la información alcanza su máximo en I = {fd(irt["phq9_ENDES_PE_2025"]["peak_info"], 2)} en θ = {fd(irt["phq9_ENDES_PE_2025"]["peak_theta"], 2)} (puntuación esperada {fd(irt["phq9_ENDES_PE_2025"]["peak_expected_raw"], 1)}), manteniendo fiabilidad ρ ≥ 0,80 en θ ∈ [{fd(irt["phq9_ENDES_PE_2025"]["theta_range_rel80"][0], 2)}; {fd(irt["phq9_ENDES_PE_2025"]["theta_range_rel80"][1], 2)}]. En el GAD-7 (NHIS Español, n = 2.323), el pico se ubica en I = {fd(irt["gad7_NHIS_US_ES"]["peak_info"], 2)} en θ = {fd(irt["gad7_NHIS_US_ES"]["peak_theta"], 2)} (puntuación esperada {fd(irt["gad7_NHIS_US_ES"]["peak_expected_raw"], 1)}). Mientras que en el puntaje 0 el error estándar es de 0,67 a 0,73, en la ventana clínica 10–20 desciende a 0,22, lo que sustenta el seguimiento individualizado `Z_RCI` del Capítulo 7.

*Ajuste de personas (`Zh`) en perfiles no extremos:* Para evitar que el gran volumen de respuestas todo-cero diluya el denominador, el índice `Zh` @drasgow1985lz se reporta estrictamente sobre *patrones no extremos* (`0 < puntaje < máximo`). La proporción de patrones atípicos (`Zh < -2,0`) entre perfiles no extremos se sitúa entre {fd(min(zh_phq_ne), 2)} % y {fd(max(zh_phq_ne), 2)} % en PHQ-9 (Cali Adultos 2022: {fd(irt["phq9_CALI_ADULT"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %; Cali Universitarios: {fd(irt["phq9_CALI_UNIV"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %; ENDES Perú: {fd(irt["phq9_ENDES_PE_2025"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %) y entre {fd(min(zh_gad_ne), 2)} % y {fd(max(zh_gad_ne), 2)} % en GAD-7 (Cali Adultos: {fd(irt["gad7_CALI_ADULT"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %; Cali Universitarios: {fd(irt["gad7_CALI_UNIV"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %; NHIS Español: {fd(irt["gad7_NHIS_US_ES"]["person_fit"]["pct_aberrant_zh_lt_m2_non_extreme"], 2)} %). El percentil 99 de errores de Guttman varía por estrato entre {min(gt_phq)} y {max(gt_phq)} en PHQ-9 y entre {min(gt_gad)} y {max(gt_gad)} en GAD-7.

#bivec-figure(
  "/build/figures_v2/fig03_irt_information_csem_eap.png",
  "3",
  "Información de Fisher I(θ) en el Modelo de Respuesta Graduada (Panel A) y Error Estándar Condicional EAP SE(θ) por puntuación directa (Panel B).",
  note: [La banda sombreada señala la ventana de máxima precisión psicométrica (puntuaciones 10 a 20), donde el error condicional es tres veces menor que en el suelo de la escala.]
)

== Redes policóricas `EBICglasso` y síntomas puente de comorbilidad

#in-practice[Cuando depresión y ansiedad coexisten (Cuadrante Q4), seis síntomas actúan como puente estable entre ambos cuadros: ánimo deprimido, culpa, miedo anticipatorio, inquietud motora, agitación psicomotora e irritabilidad.]

Para examinar la interacción síntoma a síntoma más allá del factor general, se estimaron redes de correlación parcial regularizadas `EBICglasso` (γ = 0,50, matrices policóricas) @epskamp2018ggm por separado en cuatro estratos homogéneos, calculando la Influencia Esperada Puente de un paso @jones2021bridge (Figura 4). La matriz de pesos mostró alta replicabilidad transnacional entre muestras (r = {fd(net_rep["r_cali_adult_vs_univ_16"], 3)} entre adultos y universitarios de Colombia, r = {fd(net_rep["r_cali_adult_vs_mx_16"], 3)} frente a medicina de México y r = {fd(net_rep["r_cali_adult_vs_nhis_15"], 3)} frente a entrevista CAPI en Estados Unidos). Los nodos puente principales se agrupan en dos vías clínicas estables: la vía afectivo-cognitiva (PHQ2 ánimo deprimido, PHQ6 culpa y GAD7 miedo anticipatorio) y la vía de agitación-irritabilidad (PHQ8 alteración psicomotora, GAD5 inquietud motora y GAD6 irritabilidad).

#bivec-figure(
  "/build/figures_v2/fig02_polychoric_bridge_network.png",
  "4",
  "Red policórica EBICglasso entre PHQ-9 y GAD-7 en adultos urbanos de Cali 2022 (Panel A) y diez síntomas puente principales replicados entre estratos (Panel B).",
  note: [En el Panel A las aristas continuas muestran conexiones puente entre depresión y ansiedad con peso absoluto ≥ 0,045; el tamaño de cada nodo refleja su Influencia Esperada Puente.]
)

== Heterogeneidad sintomática y Algoritmo Dual DSM-5

#in-practice[Dos personas con PHQ-9 = 12 pueden vivir problemas completamente distintos: hasta 1 de cada 4 casos positivos en guardias o turnos nocturnos acumula puntaje solo por sueño y fatiga sin ánimo deprimido ni anhedonia.]

Replicando el análisis de heterogeneidad sintomática de #cite(<fried2015heterogeneity>, form: "prose") sobre {fi(het["ENDES_PE_ALL_2018_2025"]["n_total"])} adultos de ENDES Perú (2018–2025), entre los {fi(het["ENDES_PE_ALL_2018_2025"]["n_phq9_ge10"])} casos con PHQ-9 ≥ 10 aparecieron *{fi(het["ENDES_PE_ALL_2018_2025"]["unique_dsm_binary_profiles"])} combinaciones binarias DSM-5 distintas* (de 512 posibles) y *{fi(het["ENDES_PE_ALL_2018_2025"]["unique_raw_03_profiles"])} perfiles únicos* en la escala 0–3; el perfil más común agrupó apenas al {fd(het["ENDES_PE_ALL_2018_2025"]["most_common_dsm_pct"], 1)} % de los positivos.

Además, la proporción de protocolos con PHQ-9 ≥ 10 que *no presentan ninguno de los dos síntomas nucleares DSM-5* (`PHQ1 < 2` y `PHQ2 < 2`, sumando el umbral solo mediante sueño, fatiga, apetito o concentración) alcanza el {fd(het["ENDES_PE_ALL_2018_2025"]["pct_ge10_without_nuclear_dsm"], 1)} % en ENDES Perú, {fd(het["CALI_ADULT"]["pct_ge10_without_nuclear_dsm"], 1)} % en Cali Adultos 2022, {fd(het["NHANES_US_HISP"]["pct_ge10_without_nuclear_dsm"], 1)} % en NHANES hispanos, {fd(het["CALI_UNIV"]["pct_ge10_without_nuclear_dsm"], 1)} % en universitarios de Colombia y {fd(het["MX_MED"]["pct_ge10_without_nuclear_dsm"], 1)} % en estudiantes de medicina de México. Por este motivo, el *Algoritmo Dual* del paquete conserva el corte universal ≥ 10 para no perder sensibilidad de cribado, pero activa la bandera `Bit 64` cuando faltan ambos criterios nucleares, invitando a explorar primero causas médicas, posparto o privación de sueño.

== Calibración Bayesiana, discapacidad funcional, Ítem 9 y Trampa Bipolar

#in-practice[En atención primaria con prevalencia del 5 %, más de 3 de cada 4 personas con PHQ-9 ≥ 10 no tienen un trastorno depresivo mayor; en cambio, 6 de cada 10 marcas en el Ítem 9 ocurren por debajo de 10 y un PHQ-9 alto nunca distingue depresión bipolar de unipolar.]

*Calibración Bayesiana según prevalencia del servicio:* Tomando los metaanálisis diagnósticos de referencia frente a entrevista semiestructurada, el corte *PHQ-9 ≥ 10* alcanza sensibilidad de 85 % y especificidad de 85 % (`LR+ = 5,67`, `LR- = 0,18`) @levis2019bmj @negeri2021bmj. En el *GAD-7*, el metaanálisis de #cite(<plummer2016gad7>, form: "prose") reporta para el corte clásico *GAD-7 ≥ 10* sensibilidad combinada de *74 %* y especificidad de *83 %* (`LR+ = 4,35`, `LR- = 0,31`), mientras que el punto de corte óptimo *GAD-7 ≥ 8* alcanza sensibilidad de *83 %* y especificidad de *84 %* (`LR+ = 5,19`, `LR- = 0,20`). Aplicando el teorema de Bayes a la tasa base del entorno, en atención primaria (prevalencia del 5 %), el Valor Predictivo Positivo (VPP) de PHQ-9 ≥ 10 es del *{fd(bp_p["by_prevalence"][0]["ppv_pct"], 1)} %* (con VPN del *{fd(bp_p["by_prevalence"][0]["npv_pct"], 1)} %*) y el de GAD-7 ≥ 10 es del *{fd(bp_g10["by_prevalence"][0]["ppv_pct"], 1)} %* (*{fd(bp_g8["by_prevalence"][0]["ppv_pct"], 1)} %* en GAD-7 ≥ 8). En consulta externa (15 %), el VPP sube a *{fd(bp_p["by_prevalence"][2]["ppv_pct"], 1)} %* en PHQ-9 ≥ 10 y *{fd(bp_g10["by_prevalence"][2]["ppv_pct"], 1)} %* en GAD-7 ≥ 10; en psiquiatría especializada (40 %), alcanza *{fd(bp_p["by_prevalence"][4]["ppv_pct"], 1)} %* y *{fd(bp_g10["by_prevalence"][4]["ppv_pct"], 1)} %*, respectivamente (Figura 6B). Ambas escalas descartan con altísima seguridad, pero jamás diagnostican sin entrevista clínica.

La validez externa y los riesgos de seguridad se verificaron en tres auditorías empíricas convergentes (Figura 5):

1. *Auditoría del Ítem 9 en español estricto (N = {fi(n_i9_strict_es)} protocolos PHQ-9):* Aunque la correlación entre PHQ-8 y PHQ-9 supera r = 0,994 en todas las cohortes, entre los {fi(i9["ENDES_PE_2018_2025"]["n_item9_ge1"])} adultos que marcaron Ítem 9 ≥ 1 en ENDES Perú (2018–2025), *{fi(i9["ENDES_PE_2018_2025"]["n_item9_ge1_when_phq8_lt10"])} casos ({fd(i9["ENDES_PE_2018_2025"]["pct_of_item9_cases_under_phq8_lt10"], 1)} %)* tenían PHQ-8 \\< 10, incluidos {fi(i9["ENDES_PE_2018_2025"]["n_item9_ge1_when_phq8_le4"])} adultos con PHQ-8 ≤ 4. El fenómeno se repite en México Medicina ({fd(i9["MX_MED"]["pct_of_item9_cases_under_phq8_lt10"], 1)} %), NHANES Español ({fd(i9["NHANES_US_ES"]["pct_of_item9_cases_under_phq8_lt10"], 1)} %), Cali Adultos 2022 ({fd(i9["CALI_ADULT"]["pct_of_item9_cases_under_phq8_lt10"], 1)} %) y Cali Universitarios ({fd(i9["CALI_UNIV"]["pct_of_item9_cases_under_phq8_lt10"], 1)} %).
2. *Discapacidad funcional ponderada (`NHANES DPQ100` y `ENDES QS702`):* Mediante regresión logística con diseño complejo (`svyglm`), en hispanos de Estados Unidos (n = {fi(dis["nhanes_dpq100"]["n"])}) el 50 % de probabilidad ponderada de interferencia funcional ocurre en PHQ-9 = {fd(dis["nhanes_dpq100"]["thr_50pct_any_diff"], 1)}, y la dificultad severa cruza el 25 % en PHQ-9 = {fd(dis["nhanes_dpq100"]["thr_25pct_sev_diff"], 1)} y el 50 % en PHQ-9 = {fd(dis["nhanes_dpq100"]["thr_50pct_sev_diff"], 1)}. En ENDES Perú 2025 (n = {fi(dis["endes_pe2025_qs702"]["n"])}, tras invertir `QS702`), el 50 % de alguna dificultad se alcanza en PHQ-9 = {fd(dis["endes_pe2025_qs702"]["thr_50pct_any_diff"], 1)} y el 50 % de dificultad marcada en PHQ-9 = {fd(dis["endes_pe2025_qs702"]["thr_50pct_sev_diff"], 1)}.
3. *Prueba empírica de la Trampa Bipolar (Clínica YACHAY, Lima, Perú, n = {fi(bt["total_outpatients"]["n"])}) @villarrealzegarra2025bipolar:* En pacientes ambulatorios de salud mental en Lima, Perú, la depresión bipolar (n = {bt["bipolar_dep"]["n"]}) registra una media de PHQ-9 = {fd(bt["bipolar_dep"]["phq9_mean"], 2)} ({fd(bt["bipolar_dep"]["phq9_pct_ge10"], 1)} % ≥ 10), estadísticamente indistinguible de la depresión unipolar (n = {bt["unipolar_dep"]["n"]}, M = {fd(bt["unipolar_dep"]["phq9_mean"], 2)}, {fd(bt["unipolar_dep"]["phq9_pct_ge10"], 1)} % ≥ 10; Wilcoxon p = {fd(bt["bipolar_vs_unipolar_phq9_wilcox_p"], 3)}), mientras que la escala HCL-32 @angst2005hcl32 separa claramente ambos cuadros (M = {fd(bt["bipolar_dep"]["hcl32_mean"], 1)} frente a {fd(bt["unipolar_dep"]["hcl32_mean"], 1)}), complementable con el cuestionario MDQ @hirschfeld2000mdq. Indicar monoterapia antidepresiva solo a partir de un PHQ-9 ≥ 10 sin explorar hipomanía previa expone a viraje maníaco.

#bivec-figure(
  "/build/figures_v2/fig04_safety_item9_disability_bipolar.png",
  "5",
  "Evidencia de seguridad clínica: endosos del Ítem 9 bajo PHQ-8 < 10 en cinco estratos en español estricto (Panel A), discapacidad funcional ponderada NHANES DPQ100 (Panel B) y Trampa Bipolar en clínica ambulatoria YACHAY de Lima, Perú (Panel C).",
  note: [Panel A agrupa exactamente N = {fi(n_i9_strict_es)} protocolos administrados en español. Panel C contrasta depresión bipolar (F31, n = 24), depresión unipolar (F32/F33, n = 124) y otros diagnósticos ambulatorios (n = 211), correspondientes a los n = 359 pacientes con diagnóstico CIE-10 y PHQ-9 completos de los 370 totales en Villarreal-Zegarra (2025).]
)

= Seguimiento Longitudinal 3D, Potencia Monte Carlo, Interoperabilidad y Limitaciones

== Seguimiento longitudinal 3D (Z#sub[RCI] TRI-EAP + MCID 20 % + alerta Shrout)

#in-practice[Para concluir que una persona mejoró de verdad en consulta, verifique tres condiciones juntas: que el cambio supere el error individual (|Z#sub[RCI]| ≥ 1,96), que baje al menos un 20 % respecto a su inicio y que hayan pasado más de 7 días entre evaluaciones.]

Determinar si el cambio entre dos sesiones supera el error de medida exige corregir tres limitaciones del índice clásico de cambio fiable @jacobson1991rci: la suposición de error constante en toda la escala, la falta de anclaje a la mejoría percibida por el paciente y el sesgo de elevación inicial en retests muy cercanos.

El protocolo longitudinal 3D combina: (1) precisión psicométrica individualizada mediante $Z_("RCI") = (theta_2 - theta_1) / sqrt("SE"_1^2 + "SE"_2^2)$ en escala TRI-EAP (|Z#sub[RCI]| ≥ 1,96 al 95 %); (2) la Diferencia Mínima Clínicamente Importante (MCID) proporcional del 20 % establecida en atención primaria @kounali2022mcid, junto con respuesta (≥ 50 %) y remisión (T1 ≥ 10 y T2 \\< 10); y (3) alerta de elevación inicial @shrout2018elevation si el intervalo T1–T2 es ≤ 7 días. Cuando se requiera referencia rápida sin tabla latente, los umbrales clásicos de Cambio Fiable (RCI 95~%) se ubican en *{rci["phq9_ENDES_PE_2025"]["rci95_omega_pts"]} puntos* en PHQ-9 CAPI, *{rci["phq9_CALI_ADULT"]["rci95_omega_pts"]}–{rci["phq9_CALI_UNIV"]["rci95_rtt_pts"]} puntos* en PHQ-9 urbano/digital, *{rci_gad_capi_lo}–{rci_gad_capi_hi} puntos* en GAD-7 CAPI, *{rci["gad7_CALI_ADULT"]["rci95_omega_pts"]}–{rci["gad7_CALI_ADULT"]["rci95_rtt_pts"]} puntos* en GAD-7 urbano (Cali 2022), *{rci["gad7_CALI_UNIV"]["rci95_omega_pts"]}–{rci["gad7_CALI_UNIV"]["rci95_rtt_pts"]} puntos* en GAD-7 universitario digital y *{rci["ads16_CALI_ADULT"]["rci95_omega_pts"]}–{rci["ads16_CALI_ADULT"]["rci95_rtt_pts"]} puntos* en PHQ-ADS-16.

#bivec-figure(
  "/build/figures_v2/fig06_longitudinal_3d_clinical_cases.png",
  "6",
  [Trayectorias clínicas longitudinales 3D con Z#sub[RCI] TRI-EAP exacto y alerta de Shrout (Panel A) junto a la calibración Bayesiana de VPP y VPN para PHQ-9 ≥ 10 y GAD-7 ≥ 10 y ≥ 8 (Panel B).],
  note: [En el Panel B se incluyen tanto el corte clínico convencional GAD-7 ≥ 10 (S = 74 %, E = 83 %) como el corte óptimo GAD-7 ≥ 8 (S = 83 %, E = 84 %) reportados por Plummer et al. (2016).]
)

La Figura 6A compara tres trayectorias típicas: el *Caso A* (PHQ-9: 18 → 7 en 28 días) cumple los tres ejes (reducción de 61,1 %, Z#sub[RCI] = {fd(za, 2, True)} y remisión \\< 10); el *Caso B* (16 → 12 en 4 días) cae un 25,0 % nominal pero sin cambio estadísticamente fiable (Z#sub[RCI] = {fd(zb, 2, True)}) y dentro del periodo de elevación inicial @shrout2018elevation; y el *Caso C* (6 → 17 en 28 días) muestra deterioro fiable (Z#sub[RCI] = {fd(zc, 2, True)}) que demanda revisión clínica y verificación inmediata del Ítem 9.

== Potencia estadística Monte Carlo (10.000 simulaciones) bajo inflación de ceros

#in-practice[En encuestas comunitarias con muchos puntajes en cero, las fórmulas normales clásicas como G*Power pueden desajustar el tamaño muestral real. La Tabla 12 entrega el tamaño de muestra por grupo calibrado directamente sobre distribuciones empíricas hispanohablantes.]

Los cálculos convencionales de potencia en G\\*Power @faul2007gpower presuponen distribuciones normales con varianzas iguales, supuesto incumplido cuando entre el 20 % y el 65 % de las personas responden 0. La Tabla 12 estima el tamaño muestral por grupo necesario para ≥ 80,0 % de potencia real (α = 0,05 bilateral, prueba de Welch con contraste no paramétrico de Wilcoxon) mediante *10.000 simulaciones bootstrap estocásticas* sobre las distribuciones empíricas de esta edición, incorporando heterogeneidad individual de respuesta y redondeo estocástico de Bernoulli (`lock/montecarlo_power_zero_inflated.csv`).

#table-caption("12", "Tamaño muestral por grupo mediante simulación Monte Carlo estocástica (10.000 iteraciones) frente a G*Power y prueba de Wilcoxon.")
#table(
  columns: (1.70fr, 1.25fr, 0.65fr, 0.78fr, 0.74fr, 0.78fr, 0.74fr, 0.65fr),
  inset: (x: 3.4pt, y: 3.6pt),
  stroke: none,
  align: (left, left, right, right, right, right, right, right),
  table.header(
    repeat: true,
    table.hline(stroke: 1.0pt + ink),
    [*Estrato empírico*], [*Efecto objetivo*], [*Ceros*], [*N G\\*Power*], [*Pot. real*], [*N MC-10k*], [*Wilcoxon*], [*Razón*],
    table.hline(stroke: 0.5pt + ink),
  ),
{build_montecarlo_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[N por grupo para alcanzar ≥ 80,0 % de potencia bilateral (α = 0,05) bajo Welch; la columna Wilcoxon reporta la potencia de la prueba de suma de rangos evaluada exactamente en `N MC-10k`.]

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
{build_loinc_rows()}
  table.hline(stroke: 1.0pt + ink),
)
#table-note[Códigos verificados contra el registro oficial LOINC (Regenstrief Institute). Observe el orden exacto de la lista `69722-7`: `LA6572-7` (0), `LA6573-5` (1), `LA6575-0` (2) y `LA6574-3` (3).]

Todos los componentes de software del repositorio implementan la misma especificación formal (`ROUND_HALF_UP`, bloqueo del Ítem 9 omitido, Algoritmo Dual DSM-5, PROsetta Stone y TRI-EAP) bajo licencia MIT: paquetes `bivec-phq` (Python) y `bivecphq` (R), módulo Jamovi, sintaxis SPSS, motor JavaScript y dos libros de Excel sin macros. Para auditar la calidad de respuesta digital, el motor genera una máscara de bits (`Bits 1–64`): `Bit 1` (rapidez extrema \\< 14 s en PHQ-9, \\< 11 s en GAD-7 o \\< 25 s combinados), `Bit 2` (cadena idéntica no-cero en toda la escala; el perfil asintomático todo-cero jamás activa esta marca), `Bit 4` (inconsistencia extrema |PHQ1 - PHQ2| = 3 o |GAD2 - GAD3| = 3), `Bit 8` (puntuación prorrateada), `Bit 16` (alerta clínica del Ítem 9 ≥ 1, nunca suprimible), `Bit 32` (Ítem 9 omitido que bloquea PHQ-9 y activa PHQ-8) y `Bit 64` (PHQ-9 ≥ 10 sin síntoma nuclear DSM-5). De manera complementaria, `lock/bivec_clinical_eval.jsonl` reúne 50 viñetas clínicas y psicométricas verificables para auditar asistentes digitales y sistemas de apoyo a la decisión antes de su uso clínico.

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
  [Interpretabilidad y normas], [Baremos estratificados por modo y población, equivalencia PROMIS T, puente nacional `WHO-5 ↔ PHQ-8` y ciclo vital 18–85+.], [Parte I, Cap. 3],
  [Diseño muestral y STROBE], [Ocho fuentes primarias trazadas con `SHA-256` (N = {fi(inv["total_hispanic_protocols_analyzed"])}), convergencia oficial ≤ 0,04 pp y deriva 2018–2025.], [Pág. 2 y Cap. 4],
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
7. *Tamaño de la submuestra clínica bipolar:* La verificación empírica de la Trampa Bipolar en la clínica YACHAY de Lima, Perú dispone de `n = 24` pacientes en fase depresiva bipolar dentro de `n = 370` ambulatorios (`n = 359` con diagnóstico CIE-10 y PHQ-9 completos), suficiente para demostrar el solapamiento en PHQ-9 pero con potencia reducida para diferenciar trastorno bipolar tipo I frente a tipo II.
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

{appendices_typ}
"""

    # Clean unnecessary monospace backticks on pure prose numbers while keeping code/LOINC/files/Bits
    def _clean_stat_bt(m):
        inner = m.group(1)
        keep_tokens = ("/", ".json", ".csv", ".parquet", ".bib", ".py", ".R", ".sps", ".xlsx", ".js",
                       "http", "Bit", "ROUND", "bivec", "QS70", "DPQ", "WTFA", "WTMEC", "FACTOR",
                       "CSALUD", "RECH", "svy", "lavaan", "mirt", "qgraph", "sirt", "metafor", "quantreg",
                       "MASS", "polr", "EBIC", "WLSMV", "MLR", "CAPI", "EESE", "ESdE", "ENDES", "NHIS",
                       "NHANES", "LOINC", "FHIR", "SHA", "NA", "d_MACS", "Z_RCI", "LA65", "bipolar_s_dep",
                       "PESO15", "S_ANX", "heywood", "ordered", "std.lv", "r_tt", "mid-rank", "RCI 95",
                       "___", "[ ]", "PHQ1", "PHQ2", "PHQ9", "GAD7", "0 / 1")
        if any(k in inner for k in keep_tokens) or re.match(r"^\d{4,5}-\d$", inner):
            return f"`{inner}`"
        if re.search(r"[\d%≤≥=]", inner):
            return inner.replace("<", "\\<").replace(">", "\\>")
        return f"`{inner}`"

    src = re.sub(r"`([^`\n]+)`", _clean_stat_bt, src)
    tp = BUILD / "Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.typ"
    op = OUT / "Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf"
    tp.write_text(src, encoding="utf-8")
    typst.compile(str(tp), output=str(op), root=str(ROOT), font_paths=[str(FONTS_DIR)])
    print(f">>> COMPILED MASTER MONOGRAPH v3 (BIVEC-STD-01): {op} ({op.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_master_manual()
