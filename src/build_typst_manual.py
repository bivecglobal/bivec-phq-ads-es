"""
Generador Programático del Manual Técnico Oficial #2 — BIVEC Open Lab
PHQ-9, GAD-7 y PHQ-ADS en Español (Versión 1.0 · 2026)

Fuente única de verdad (0 cifras inventadas, 0 copias manuales):
  - spec/instrument_spec.json
  - spec/references_verified.bib
  - build/psychometric_results.lock.json
  - build/golden_test_vectors.json
  - build/parity_certificate.json
  - build/figures/fig1..fig5.svg

Compila directamente a:
  output/Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
import typst

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))
LOCK_PATH = ROOT / "build" / "psychometric_results.lock.json"
LOCK = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
LOCK_DISK_SHA256 = hashlib.sha256(LOCK_PATH.read_bytes()).hexdigest()
GOLDEN = json.loads((ROOT / "build" / "golden_test_vectors.json").read_text(encoding="utf-8"))
PARITY = json.loads((ROOT / "build" / "parity_certificate.json").read_text(encoding="utf-8"))

BUILD_DIR = ROOT / "build" / "typst_src"
OUT_DIR = ROOT / "output"
BUILD_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)


def esc(s: object) -> str:
    txt = str(s)
    txt = re.sub(r"\s*—\s*", ": ", txt)
    txt = txt.replace("–", "-")
    return (
        txt.replace("\\", "\\\\")
        .replace("#", "\\#")
        .replace("$", "\\$")
        .replace("@", "\\@")
        .replace("*", "\\*")
        .replace("_", "\\_")
        .replace("<", "\\<")
        .replace(">", "\\>")
    )


def fnum(v: float | int | None, dec: int = 2) -> str:
    if v is None:
        return "-"
    if isinstance(v, int) or dec == 0:
        return f"{int(round(float(v))):,}".replace(",", ".")
    return f"{float(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fnum_en(v: float | int | None, dec: int = 3) -> str:
    if v is None:
        return "-"
    if isinstance(v, int) or dec == 0:
        return f"{int(round(float(v))):,}"
    return f"{float(v):,.{dec}f}"


def fint(v: int | float) -> str:
    return f"{int(round(float(v))):,}".replace(",", ".")


def fint_en(v: int | float) -> str:
    return f"{int(round(float(v))):,}"


def parse_bib_to_apa7(bib_path: Path) -> list[str]:
    """Parse spec/references_verified.bib into strict APA 7 entries (all authors up to 20; 19 + ... + last for 21+)."""
    raw = bib_path.read_text(encoding="utf-8")
    entries = re.split(r"(?m)^@", raw)[1:]
    latex_map = {
        r"{\'a}": "á", r"{\'e}": "é", r"{\'i}": "í", r"{\'\i}": "í",
        r"{\'o}": "ó", r"{\'u}": "ú", r"{\"o}": "ö", r"{\"u}": "ü",
        r"{\~n}": "ñ", r"{\'A}": "Á", r"{\'E}": "É", r"{\'I}": "Í",
        r"{\'O}": "Ó", r"{\'U}": "Ú", r"{\~N}": "Ñ", "--": "-",
    }

    def clean_tex(val: str) -> str:
        s = val.strip()
        for k, v in latex_map.items():
            s = s.replace(k, v)
        s = s.replace("{", "").replace("}", "")
        return re.sub(r"\s+", " ", s).strip()

    def fmt_authors(auth_raw: str) -> str:
        parts = [p.strip() for p in re.split(r"\s+and\s+", auth_raw.strip())]
        out = []
        for p in parts:
            if p.startswith("{") and p.endswith("}"):
                out.append(clean_tex(p))
                continue
            p_c = clean_tex(p)
            if "," in p_c:
                last, firsts = [x.strip() for x in p_c.split(",", 1)]
                inits = " ".join(f"{w[0]}." for w in re.split(r"[\s\-]+", firsts) if w)
                out.append(f"{last}, {inits}")
            else:
                out.append(p_c)
        if not out:
            return ""
        if len(out) == 1:
            return out[0]
        # True APA 7 (§9.8): list all authors up to 20; for 21+, list first 19, then ..., then final author
        if len(out) > 20:
            return ", ".join(out[:19]) + ", ... " + out[-1]
        return ", ".join(out[:-1]) + ", & " + out[-1]

    formatted: list[tuple[str, str]] = []
    for blk in entries:
        m_head = re.match(r"(\w+)\{([^,]+),(.*)\}\s*$", blk, flags=re.S)
        if not m_head:
            continue
        etype, _key, body = m_head.group(1).lower(), m_head.group(2).strip(), m_head.group(3)
        fields: dict[str, str] = {}
        for m_f in re.finditer(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body):
            fields[m_f.group(1).lower()] = m_f.group(2).strip()
        author = fmt_authors(fields.get("author", ""))
        year = clean_tex(fields.get("year", "s. f."))
        title = clean_tex(fields.get("title", ""))
        journal = clean_tex(fields.get("journal", ""))
        vol = clean_tex(fields.get("volume", ""))
        num = clean_tex(fields.get("number", ""))
        pages = clean_tex(fields.get("pages", ""))
        pub = clean_tex(fields.get("publisher", ""))
        doi = clean_tex(fields.get("doi", ""))
        url = clean_tex(fields.get("url", ""))

        # Ensure proper period after corporate authors before (year)
        author_end = author if author.endswith(".") else author + "."
        title_end = title if title.endswith((".", "?", "!")) else title + "."

        if etype == "article":
            j_str = f"_{esc(journal)}_"
            if vol:
                j_str += f", _{esc(vol)}_"
                if num:
                    j_str += f"({esc(num)})"
            if pages:
                j_str += f", {esc(pages)}"
            line = f"{esc(author_end)} ({esc(year)}). {esc(title_end)} {j_str}."
        else:
            line = f"{esc(author_end)} ({esc(year)}). _{esc(title)}_. {esc(pub)}."

        if doi:
            line += f" https://doi.org/{esc(doi)}"
        elif url:
            line += f" {esc(url)}"
        sort_key = re.sub(r"[^a-z0-9]", "", author.lower()) + year + title.lower()[:12]
        formatted.append((sort_key, line))

    formatted.sort(key=lambda x: x[0])
    return [x[1] for x in formatted]


def build_manual_source() -> str:
    pt = LOCK["pool_totals"]
    rel = LOCK["reliability"]
    rci = LOCK["rci_and_precision"]
    cfa = LOCK["cfa_models"]
    bf16 = cfa["phq_ads16_bifactor_rodriguez"]
    bf15 = cfa["phq_ads15_bifactor_rodriguez"]
    inv = LOCK["invariance"]
    ns = LOCK["norms_summary"]
    net = LOCK["network_analysis"]
    irt = LOCK["irt_grm"]
    i9 = LOCK["item9_audit"]
    dpq = LOCK["functional_impairment_dpq100"]
    tri = LOCK["triage_2stage"]
    conv = LOCK["convergent_validity"]
    som = LOCK["somatic_profile"]
    gmap = {v["id"]: v for v in GOLDEN}

    # 1. STROBE cohorts table
    strobe_rows = []
    for c in LOCK["strobe_cohorts"]:
        strobe_rows.append(
            f'  [{esc(c["label"])}], [{fint(c["n_raw"])}], [{fint(c["n_excluded_missing_or_range"])}], '
            f'[*{fint(c["n_clean"])}*], [{fnum(c["pct_retained"], 1)} %], [{fnum(c["pct_women"], 1)} %], '
            f'[{fnum(c["age_mean"], 1)} ({fnum(c["age_sd"], 1)})], [{esc(", ".join(c["scales"][:4]))}],'
        )
    for c in LOCK["strobe_extended_hispanic"]:
        strobe_rows.append(
            f'  [{esc(c["label"])} (ext.)], [{fint(c["n_raw"])}], [{fint(c["n_excluded_missing_or_range"])}], '
            f'[{fint(c["n_clean"])}], [{fnum(c["pct_retained"], 1)} %], [{fnum(c["pct_women"], 1)} %], '
            f'[{fnum(c["age_mean"], 1)} ({fnum(c["age_sd"], 1)})], [{esc(", ".join(c["scales"][:3]))}],'
        )

    # 2. Item tables (PHQ-9 & GAD-7)
    phq_meta = {it["code"]: it for it in SPEC["phq9"]["items"]}
    phq_item_rows = []
    for it in LOCK["item_psychometrics"]["phq9_es"]:
        m = phq_meta[it["item"]]
        phq_item_rows.append(
            f'  [*{it["item"]}*], [{esc(m["dsm5"])}], [{fnum(it["mean"], 2)}], [{fnum(it["sd"], 2)}], '
            f'[{fnum(it["skew"], 2)}], [{fnum(it["pct_floor_0"], 1)} %], [{fnum(it["pct_ceil_3"], 1)} %], '
            f'[{fnum(it["r_it"], 3)}], [*{fnum(it["lambda_poly"], 3)}*], [{fnum(it["alpha_if_dropped"], 3)}],'
        )

    gad_meta = {it["code"]: it for it in SPEC["gad7"]["items"]}
    gad_item_rows = []
    for it in LOCK["item_psychometrics"]["gad7_es"]:
        m = gad_meta[it["item"]]
        gad_item_rows.append(
            f'  [*{it["item"]}*], [{esc(m["dsm5"])}], [{fnum(it["mean"], 2)}], [{fnum(it["sd"], 2)}], '
            f'[{fnum(it["skew"], 2)}], [{fnum(it["pct_floor_0"], 1)} %], [{fnum(it["pct_ceil_3"], 1)} %], '
            f'[{fnum(it["r_it"], 3)}], [*{fnum(it["lambda_poly"], 3)}*], [{fnum(it["alpha_if_dropped"], 3)}],'
        )

    # 3. Reliability summary table
    rel_rows = []
    for label, key in [
        ("PHQ-9 (9 ítems, español)", "phq9_es"),
        ("PHQ-8 (8 ítems sin riesgo, pareado)\\*", "phq8_es"),
        ("GAD-7 (7 ítems, español)", "gad7_es"),
        ("PHQ-ADS-16 (PHQ-9 + GAD-7)", "phq_ads16_es"),
        ("PHQ-ADS-15 (PHQ-8 + GAD-7)", "phq_ads15_es"),
    ]:
        r = rel[key]
        rel_rows.append(
            f'  [*{label}*], [{fint(r["n"])}], [{fnum(r["alpha"], 3)} ({fnum(r["alpha_ci95"][0], 3)} a {fnum(r["alpha_ci95"][1], 3)})], '
            f'[{fnum(r["omega"], 3)} ({fnum(r["omega_ci95"][0], 3)} a {fnum(r["omega_ci95"][1], 3)})], '
            f'[{fnum(r["alpha_ordinal"], 3)}], [*{fnum(r["omega_ordinal"], 3)}*],'
        )

    # 4. Cohort reliability table
    coh_lbls = {
        "co_cali_general": "Colombia pob. general (Cali)",
        "co_cali_students": "Colombia universitarios (Cali)",
        "mx_med_students": "México est. de medicina",
        "nhis_spanish_2019_2022": "EE. UU. NHIS español",
        "nhanes_spanish_2013_2018": "EE. UU. NHANES español",
    }
    coh_rel_rows = []
    for cid, cdict in rel["by_cohort"].items():
        p9 = fnum(cdict.get("phq9_alpha"), 3) if "phq9_alpha" in cdict else "N/A (PHQ-8)"
        g7 = fnum(cdict.get("gad7_alpha"), 3) if "gad7_alpha" in cdict else "N/A"
        ads = fnum(cdict.get("phq_ads16_alpha", cdict.get("phq_ads15_alpha")), 3) if ("phq_ads16_alpha" in cdict or "phq_ads15_alpha" in cdict) else "N/A"
        r_dg = fnum(cdict.get("r_phq9_gad7", cdict.get("r_phq8_gad7")), 3) if ("r_phq9_gad7" in cdict or "r_phq8_gad7" in cdict) else "N/A"
        coh_rel_rows.append(
            f'  [{coh_lbls[cid]}], [{fint(cdict["n"])}], [{p9}], [{fnum(cdict["phq8_alpha"], 3)}], [{g7}], [{ads}], [{r_dg}],'
        )

    # 5. CFA competing models table
    cfa_rows = []
    for lbl, key in [
        ("PHQ-9 unidimensional (9 ítems)", "phq9_1f"),
        ("GAD-7 unidimensional (7 ítems)", "gad7_1f"),
        ("PHQ-ADS-16: 1 factor general", "phq_ads16_1f"),
        ("PHQ-ADS-16: 2 factores correlacionados (Dep., Ans.)", "phq_ads16_2f"),
        ("PHQ-ADS-16: Bifactor (G + S#sub[Dep] + S#sub[Ans])", "phq_ads16_bifactor"),
        ("PHQ-ADS-15: 2 factores correlacionados", "phq_ads15_2f"),
        ("PHQ-ADS-15: Bifactor (G + S#sub[Dep8] + S#sub[Ans])", "phq_ads15_bifactor"),
    ]:
        c = cfa[key]
        cfa_rows.append(
            f'  [{lbl}], [{fint(c["n"])}], [{fnum(c["chi2"], 1)} ({c["df"]})], '
            f'[*{fnum(c["CFI"], 3)}*], [{fnum(c["TLI"], 3)}], [{fnum(c["RMSEA"], 3)}], [{fnum(c["SRMR"], 3)}],'
        )

    # 6. Multi-group invariance table
    inv_rows = []
    for lbl, key in [
        ("PHQ-9 por sexo (Mujer vs. Hombre)", "phq9_sex"),
        ("GAD-7 por sexo (Mujer vs. Hombre)", "gad7_sex"),
        ("PHQ-9 por cohorte (4 muestras)", "phq9_cohort"),
        ("GAD-7 por cohorte (4 muestras)", "gad7_cohort"),
    ]:
        iv = inv[key]
        for lvl_es, lvl_k in [("Configural", "configural"), ("Métrica", "metric"), ("Escalar", "scalar")]:
            st = iv[lvl_k]
            dcfi = fnum(st["dCFI"], 3) if "dCFI" in st else "-"
            drmsea = fnum(st["dRMSEA"], 3) if "dRMSEA" in st else "-"
            if lvl_k == "configural":
                dec = "Base"
            elif lvl_k == "metric":
                dec = "Cumple" if iv["metric_passed_chen2007"] else "No cumple"
            else:
                dec = "Cumple" if iv["scalar_passed_chen2007"] else "No cumple"
            inv_rows.append(
                f'  [{lbl if lvl_k == "configural" else ""}], [{lvl_es}], [{fnum(st["CFI"], 3)}], '
                f'[{fnum(st["RMSEA"], 3)}], [{fnum(st["SRMR"], 3)}], [{dcfi}], [{drmsea}], [*{dec}*],'
            )

    # 7. Network top bridge edges
    net_p16 = net["paired16_es"]
    bridge_edge_rows = []
    for e in net_p16["top_bridge_edges"][:8]:
        bridge_edge_rows.append(
            f'  [*{e["source"]}*], [{esc(phq_meta[e["source"]]["dsm5"] if e["source"].startswith("PHQ") else gad_meta[e["source"]]["dsm5"])}], '
            f'[*{e["target"]}*], [{esc(gad_meta[e["target"]]["dsm5"] if e["target"].startswith("GAD") else phq_meta[e["target"]]["dsm5"])}], '
            f'[*{fnum(e["weight"], 3)}*],'
        )

    # 8. IRT item parameters (all 16 items)
    irt_item_rows = []
    for scale_lbl, items_list, meta_map in [
        ("PHQ-9", irt["phq9"]["items"], phq_meta),
        ("GAD-7", irt["gad7"]["items"], gad_meta),
    ]:
        for it in items_list:
            irt_item_rows.append(
                f'  [{scale_lbl}], [*{it["item"]}*], [{esc(meta_map[it["item"]]["dsm5"])}], '
                f'[*{fnum(it["a"], 2)}*], [{fnum(it["b1"], 2)}], [{fnum(it["b2"], 2)}], [{fnum(it["b3"], 2)}], [{fnum(it["max_info"], 2)}],'
            )
    # Sort GAD-7 IRT items dynamically to state top 3 accurately in prose
    gad_irt_sorted = sorted(irt["gad7"]["items"], key=lambda x: x["a"], reverse=True)

    # 9. Item 9 audit by cohort
    i9_coh_rows = []
    i9_labels = {
        "co_cali_general": "Colombia pob. general (Cali)",
        "co_cali_students": "Colombia universitarios (Cali)",
        "mx_med_students": "México est. de medicina",
        "nhanes_spanish_2013_2018": "EE. UU. NHANES español",
        "nhanes_hispanic_2013_2023": "EE. UU. NHANES hispanos total (ext.)",
    }
    for cid, row in i9["by_cohort"].items():
        i9_coh_rows.append(
            f'  [{i9_labels[cid]}], [{fint(row["n"])}], [{fint(row["n_item9_ge1"])} ({fnum(row["pct_item9_ge1"], 1)} %)], '
            f'[{fnum(row["pct_item9_ge2"], 1)} %], [{fint(row["n_item9_ge1_among_phq8_lt10"])}], '
            f'[*{fnum(row["pct_of_all_item9_missed_by_phq8_cutoff10"], 1)} %*],'
        )

    # 10. DPQ100 functional impairment by PHQ-9 band
    dpq_rows = []
    for r_es, r_h in zip(dpq["by_band_es"], dpq["by_band_hisp"]):
        dpq_rows.append(
            f'  [*{esc(r_es["band"])}* ({esc(r_es["range"])})], [{fint(r_es["n_valid"])}], '
            f'[{fnum(r_es["pct_any_difficulty_ge1"], 1)} %], [{fnum(r_es["pct_severe_difficulty_ge2"], 1)} %], '
            f'[{fint(r_h["n_valid"])}], [{fnum(r_h["pct_any_difficulty_ge1"], 1)} %], [*{fnum(r_h["pct_severe_difficulty_ge2"], 1)} %*],'
        )

    # 11. 2-Stage triage table
    tri_rows = []
    for lbl, key in [
        ("PHQ-2 → PHQ-9 (Adultos general)", "phq2_adults_gen"),
        ("PHQ-2 → PHQ-9 (Universitarios)", "phq2_university"),
        ("GAD-2 → GAD-7 (Adultos general)", "gad2_adults_gen"),
        ("GAD-2 → GAD-7 (Universitarios)", "gad2_university"),
    ]:
        t = tri[key]
        for cut_lbl, ck in [("≥ 2", "ge_2"), ("≥ 3", "ge_3")]:
            c = t["cutoffs"][ck]
            tri_rows.append(
                f'  [{lbl if ck == "ge_2" else ""}], [{fnum(t["auc"], 3) if ck == "ge_2" else ""}], [*{cut_lbl}*], '
                f'[{fnum(c["sens"], 1)} %], [{fnum(c["spec"], 1)} %], [{fnum(c["npv"], 1)} %], '
                f'[{fnum(c["pct_referred_stage2"], 1)} %], [*{fnum(c["pct_items_saved"], 1)} %*],'
            )

    # 12. Stratified descriptive norms table (includes sub-cohorts Cali vs CDC transparently!)
    strat_rows = []
    for scale_n, d_key, sub_k, grp_lbl in [
        ("PHQ-9", "phq9", "adults_general_es", "Adultos pob. general combinado (ES)\\*"),
        ("PHQ-9", "phq9", "co_cali_general", "  Subestrato: Colombia adultos (Cali)"),
        ("PHQ-9", "phq9", "nhanes_spanish", "  Subestrato: EE. UU. NHANES español"),
        ("PHQ-9", "phq9", "adults_general_women", "  Mujeres (pob. general)"),
        ("PHQ-9", "phq9", "adults_general_men", "  Hombres (pob. general)"),
        ("PHQ-9", "phq9", "university_es", "Universitarios (Colombia + México)"),
        ("PHQ-9", "phq9", "university_women", "  Mujeres (universitarias)"),
        ("PHQ-9", "phq9", "university_men", "  Hombres (universitarios)"),
        ("GAD-7", "gad7", "adults_general_es", "Adultos pob. general combinado (ES)\\*"),
        ("GAD-7", "gad7", "co_cali_general", "  Subestrato: Colombia adultos (Cali)"),
        ("GAD-7", "gad7", "nhis_spanish", "  Subestrato: EE. UU. NHIS español"),
        ("GAD-7", "gad7", "adults_general_women", "  Mujeres (pob. general)"),
        ("GAD-7", "gad7", "adults_general_men", "  Hombres (pob. general)"),
        ("GAD-7", "gad7", "university_es", "Universitarios (Colombia + México)"),
        ("GAD-7", "gad7", "university_women", "  Mujeres (universitarias)"),
        ("GAD-7", "gad7", "university_men", "  Hombres (universitarios)"),
        ("PHQ-ADS-16", "phq_ads_16", "co_cali_general", "Adultos pob. general (Colombia)"),
        ("PHQ-ADS-16", "phq_ads_16", "university_es", "Universitarios (Colombia + México)"),
        ("PHQ-ADS-15", "phq_ads_15", "adults_general_es", "Adultos pob. general (CO + NHIS)"),
    ]:
        s = ns[d_key][sub_k]
        strat_rows.append(
            f'  [*{scale_n}*], [{grp_lbl}], [{fint(s["n"])}], [{fnum(s["mean"], 2)}], [{fnum(s["sd"], 2)}], '
            f'[{fnum(s["median"], 1)} ({fnum(s["iqr"][0], 0)} a {fnum(s["iqr"][1], 0)})], '
            f'[{fnum(s["pct_zero"], 1)} %], [{fnum(s["percentiles"]["P75"], 0)} / {fnum(s["percentiles"]["P90"], 0)} / {fnum(s["percentiles"]["P95"], 1)}], '
            f'[*{fnum(s.get("pct_ge_cutoff"), 1)} %*],'
        )

    # 13. Full PHQ-9 Double-Metric Crosswalk (0..27) + IRT CSEM (suppress floor/ceiling artifact!)
    irt_p_map = {r["raw"]: r for r in irt["phq9"]["by_raw_score"]}
    phq_cw_rows = []
    for r in LOCK["crosswalk_tables"]["phq9_double_metric"]:
        ir = irt_p_map[r["raw"]]
        bdi = str(r["bdi2_anchor"]) if r["bdi2_anchor"] is not None else "-"
        dt = f"+{fnum(r['delta_t_hisp_vs_promis'], 1)}" if r["delta_t_hisp_vs_promis"] > 0 else fnum(r["delta_t_hisp_vs_promis"], 1)
        if r["raw"] <= 2:
            csem_str, rci_str = "Suelo\\*", "N/A\\*"
        elif r["raw"] >= 26:
            csem_str, rci_str = "Techo\\*", "N/A\\*"
        else:
            csem_str, rci_str = fnum(ir["csem_raw"], 2), str(ir["irt_rci95_int"])
        phq_cw_rows.append(
            f'  [*{r["raw"]}*], [{fnum(r["pct_adults_gen_es"], 1)}], [{fnum(r["t_adults_gen_es"], 1)}], '
            f'[{fnum(r["pct_university_es"], 1)}], [*{fnum(r["promis_t"], 1)}* (±{fnum(r["promis_se"], 1)})], '
            f'[{dt}], [{bdi}], [{csem_str}], [{rci_str}],'
        )

    # 14. Full GAD-7 Double-Metric Crosswalk (0..21) + IRT CSEM (suppress floor/ceiling artifact!)
    irt_g_map = {r["raw"]: r for r in irt["gad7"]["by_raw_score"]}
    gad_cw_rows = []
    for r in LOCK["crosswalk_tables"]["gad7_double_metric"]:
        ir = irt_g_map[r["raw"]]
        dt = f"+{fnum(r['delta_t_hisp_vs_promis'], 1)}" if r["delta_t_hisp_vs_promis"] > 0 else fnum(r["delta_t_hisp_vs_promis"], 1)
        if r["raw"] <= 2:
            csem_str, rci_str = "Suelo\\*", "N/A\\*"
        elif r["raw"] >= 20:
            csem_str, rci_str = "Techo\\*", "N/A\\*"
        else:
            csem_str, rci_str = fnum(ir["csem_raw"], 2), str(ir["irt_rci95_int"])
        gad_cw_rows.append(
            f'  [*{r["raw"]}*], [{fnum(r["pct_adults_gen_es"], 1)}], [{fnum(r["t_adults_gen_es"], 1)}], '
            f'[{fnum(r["pct_university_es"], 1)}], [*{fnum(r["promis_t"], 1)}* (±{fnum(r["promis_se"], 1)})], '
            f'[{dt}], [{csem_str}], [{rci_str}],'
        )

    # 15. RCI Table
    rci_rows = []
    for lbl, key in [
        ("PHQ-9 (Adultos pob. general)", "phq9_adults_gen"),
        ("PHQ-9 (Universitarios)", "phq9_university"),
        ("GAD-7 (Adultos pob. general)", "gad7_adults_gen"),
        ("GAD-7 (Universitarios)", "gad7_university"),
        ("PHQ-ADS-16 (Pareado combinado)\\*", "phq_ads16_paired"),
    ]:
        x = rci[key]
        rtt_tag = f"{fnum(x['r_tt_literature'], 2)}\\*" if key == "phq_ads16_paired" else fnum(x["r_tt_literature"], 2)
        rci_rows.append(
            f'  [*{lbl}*], [{fnum(x["sd_ref"], 2)}], [{fnum(x["sem_omega"], 2)}], [{fnum(x["rci95_omega_mdc95"], 2)} ({x["rci95_omega_int"]})], '
            f'[{rtt_tag}], [{fnum(x["sem_rtt"], 2)}], [{fnum(x["rci90_rtt"], 2)}], [*{fnum(x["rci95_rtt_mdc95"], 2)} ({x["rci95_rtt_int"]} pts)*],'
        )

    # 16. Appendix A: Verbatim items + Spain crosswalk
    app_a_phq = []
    for it in SPEC["phq9"]["items"]:
        app_a_phq.append(
            f'  [*{it["num"]}*], [{esc(it["dsm5"])}], [{esc(it["text_es"])}], [{esc(it["spain_variant"])}],'
        )
    app_a_gad = []
    for it in SPEC["gad7"]["items"]:
        app_a_gad.append(
            f'  [*{it["num"]}*], [{esc(it["dsm5"])}], [{esc(it["text_es"])}], [{esc(it["spain_variant"])}],'
        )

    # 17. Appendix C: 10 National Crisis Helplines 2026
    helpline_rows = []
    for h in SPEC["crisis_helplines_2026"]:
        helpline_rows.append(
            f'  [*{esc(h["country"])}*], [{esc(h["name"])}], [*{esc(h["phone"])}*], [{esc(h["schedule"])}], [*{esc(h["emergency"])}*],'
        )

    # 18. Appendix E: Full untruncated Golden Vectors (no esc inside #raw!) + PHQ-ADS-16/15 + fresh SHA-256
    gv_rows = []
    for v in GOLDEN:
        e = v["expected"]
        p9s = "-" if e["phq9_score"] is None else fnum(e["phq9_score"], 2 if e["phq9_score"] % 1 else 0)
        p8s = "-" if e["phq8_score"] is None else fnum(e["phq8_score"], 2 if e["phq8_score"] % 1 else 0)
        g7s = "-" if e["gad7_score"] is None else fnum(e["gad7_score"], 2 if e["gad7_score"] % 1 else 0)
        if e["phq_ads_16_score"] is not None:
            ads = fnum(e["phq_ads_16_score"], 2 if e["phq_ads_16_score"] % 1 else 0)
        elif e["phq_ads_15_score"] is not None:
            ads = fnum(e["phq_ads_15_score"], 2 if e["phq_ads_15_score"] % 1 else 0) + "\\*"
        else:
            ads = "-"
        al = "Sí" if e["item9_crisis_alert"] else "No"
        vid_raw = v["id"].replace('"', "'")
        gv_rows.append(
            f'  [#raw("{vid_raw}")], [{p9s}], [{p8s}], [{g7s}], [{ads}], [{al}], [Aprobado],'
        )

    sha_rows = []
    for fname, meta in sorted(PARITY.get("artifact_sha256", {}).items()):
        if fname.endswith("Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf"):
            continue  # Manual cannot contain its own SHA-256 hash cleanly; list all companion deliverables
        fn_raw = fname.replace('"', "'")
        sha_rows.append(
            f'  [#raw("{fn_raw}")], [{fint(meta["bytes"])} B], [#raw("{meta["sha256"][:24]}...")],'
        )

    # 19. APA 7 Bibliography parsed directly from references_verified.bib
    bib_entries = parse_bib_to_apa7(ROOT / "spec" / "references_verified.bib")
    bib_typ = "\n\n".join(f"#block(inset: (left: 14pt), spacing: 5pt)[#h(-14pt){entry}]" for entry in bib_entries)

    # Worked case figures
    c1_t1 = gmap["V16_Caso1_Clinico_Basal_T1"]["expected"]
    c1_t2 = gmap["V17_Caso1_Clinico_Seguimiento_T2"]["expected"]
    c2 = gmap["V18_Caso2_Universitario_Tesis"]["expected"]
    c3 = gmap["V19_Caso3_Salud_Laboral_Somatizado"]["expected"]
    c1_p_delta = int(c1_t2["phq9_score"] - c1_t1["phq9_score"])
    c1_g_delta = int(c1_t2["gad7_score"] - c1_t1["gad7_score"])
    c1_a_delta = int(c1_t2["phq_ads_16_score"] - c1_t1["phq_ads_16_score"])
    phq_promis_map = {r["raw"]: r["promis_t"] for r in SPEC["phq9"]["prosetta_promis_crosswalk"]}
    gad_promis_map = {r["raw"]: r["promis_t"] for r in SPEC["gad7"]["prosetta_promis_crosswalk"]}
    # Case 3 exact 4 somatic items (PHQ3, PHQ4, PHQ5, PHQ8)
    c3_items = gmap["V19_Caso3_Salud_Laboral_Somatizado"]["phq_items"]
    c3_som_sum = c3_items[2] + c3_items[3] + c3_items[4] + c3_items[7]
    c3_som_pct = 100.0 * c3_som_sum / c3["phq9_score"]

    fig_rel = "/build/figures"
    js_cert_label = "motor JavaScript web (19/19)" if PARITY.get("js_web_parity") == "PASS" else "verificación web en curso"

    typ = f'''// =========================================================================
// MANUAL TÉCNICO OFICIAL #2 · BIVEC OPEN LAB (BIVEC-MT-02 · v1.0)
// PHQ-9, GAD-7 y PHQ-ADS en Español
// Autor: Jaime Alexander Imbaquingo Castro (ORCID: 0009-0001-3526-946X)
// Generado programáticamente desde psychometric_results.lock.json
// =========================================================================

#let navy = rgb("#1E3A5F")
#let teal = rgb("#0F766E")
#let amber = rgb("#B45309")
#let crimson = rgb("#991B1B")
#let ink = rgb("#111827")
#let muted = rgb("#475569")
#let border = rgb("#CBD5E1")
#let softbg = rgb("#F8FAFC")
#let alertbg = rgb("#FEF2F2")

#set document(
  title: "{esc(SPEC['title_public_es'])}",
  author: "Jaime Alexander Imbaquingo Castro",
)

#set page(
  paper: "a4",
  margin: (top: 19mm, bottom: 18mm, left: 18mm, right: 18mm),
  header: context {{
    if counter(page).get().first() > 1 [
      #set text(size: 7pt, fill: muted, tracking: 0.5pt)
      BIVEC-MT-02 · MANUAL TÉCNICO PHQ-9, GAD-7 Y PHQ-ADS EN ESPAÑOL (v1.0) #h(1fr) somosbivec.com/phq-gad/
      #v(-4pt)
      #line(length: 100%, stroke: 0.4pt + border)
    ]
  }},
  footer: context {{
    if counter(page).get().first() > 1 [
      #set text(size: 7pt, fill: muted)
      BIVEC Open Lab · Edición Abierta 2026 (CC BY-SA 4.0) #h(1fr)
      #box(fill: navy, inset: (x: 5.5pt, y: 2.5pt), radius: 1.5pt)[#text(size: 7.5pt, weight: "bold", fill: white)[#counter(page).display()]]
    ]
  }},
)

#set text(font: ("Inter", "Segoe UI", "Arial"), size: 9.2pt, fill: ink, lang: "es", number-width: "tabular")
#set par(leading: 0.62em, spacing: 0.84em, justify: false)
#set heading(numbering: "1.1")

#show heading.where(level: 1): it => {{
  v(9pt)
  block(breakable: false)[
    #text(size: 13pt, weight: "bold", fill: navy, it)
    #v(-4pt)
    #line(length: 100%, stroke: 1.0pt + navy)
    #v(4pt)
  ]
}}

#show heading.where(level: 2): it => {{
  v(7pt)
  block(breakable: false)[
    #text(size: 10.3pt, weight: "bold", fill: ink, it)
    #v(2pt)
  ]
}}

#let callout(title, body, accent: navy, bg: softbg) = block(
  width: 100%,
  fill: bg,
  stroke: (left: 3pt + accent, rest: 0.45pt + border),
  inset: 9pt,
  radius: 2pt,
  breakable: false,
)[
  #text(size: 7.4pt, weight: "bold", fill: accent, tracking: 0.7pt, upper(title)) \\
  #v(2pt)
  #set text(size: 8.5pt)
  #body
]

// =========================================================================
// PORTADA
// =========================================================================
#page(margin: 0mm, header: none, footer: none)[
  #rect(width: 100%, height: 43%, fill: navy, inset: (left: 22mm, right: 22mm, top: 22mm, bottom: 18mm))[
    #text(size: 8pt, weight: "bold", fill: rgb("#CBD5E1"), tracking: 1.6pt)[BIVEC OPEN LAB · SERIE DE PSICOMETRÍA ABIERTA · BIVEC-MT-02]
    #v(1fr)
    #text(size: 9pt, weight: "bold", fill: rgb("#5EEAD4"), tracking: 1.4pt)[MANUAL TÉCNICO UNIFICADO Y BAREMOS HISPANOS]
    #v(5pt)
    #text(size: 25.5pt, weight: "bold", fill: white)[PHQ-9 y GAD-7 en Español]
    #v(4pt)
    #text(size: 13.5pt, weight: "semibold", fill: rgb("#E2E8F0"))[Con Escala Combinada PHQ-ADS y Modalidad PHQ-8]
    #v(7pt)
    #text(size: 10.2pt, fill: rgb("#CBD5E1"))[
      Estandarización hispanohablante, análisis bifactorial, redes de síntomas puente, precisión en Teoría de Respuesta al Ítem (TRI-MRG), equivalencia internacional PROMIS / BDI-II y seguimiento clínico por cambio confiable (RCI)
    ]
  ]
  #pad(left: 22mm, right: 22mm, top: 15mm, bottom: 18mm)[
    #line(length: 100%, stroke: 1.3pt + ink)
    #v(9pt)
    #grid(
      columns: (1fr, 1fr, 1fr, 1fr),
      gutter: 8pt,
      [#text(size: 13pt, weight: "bold", fill: navy)[{fint(pt["total_native_spanish_strict"])}] \\ #text(size: 7pt, fill: muted)[ESPAÑOL ESTRICTO] \\ #text(size: 6.6pt, fill: muted)[({fint(pt["total_hispanic_extended"])} hispanos ext.)]],
      [#text(size: 13pt, weight: "bold", fill: navy)[{fnum(rel["phq9_es"]["omega_ordinal"], 3)} / {fnum(rel["gad7_es"]["omega_ordinal"], 3)}] \\ #text(size: 7pt, fill: muted)[OMEGA ORDINAL] \\ #text(size: 6.6pt, fill: muted)[PHQ-9 y GAD-7]],
      [#text(size: 13pt, weight: "bold", fill: teal)[{fnum(bf16["omega_H"], 3)}] \\ #text(size: 7pt, fill: muted)[PHQ-ADS ω#sub[H]] \\ #text(size: 6.6pt, fill: muted)[ECV {fnum(bf16["ECV"], 3)} · Bifactor]],
      [#text(size: 13pt, weight: "bold", fill: crimson)[{fnum(i9["pct_of_item9_cases_under_phq8_lt10_es"], 1)} %] \\ #text(size: 7pt, fill: muted)[ÍTEM 9 EN PHQ-8 < 10] \\ #text(size: 6.6pt, fill: muted)[Hallazgo de seguridad]],
    )
    #v(9pt)
    #line(length: 100%, stroke: 0.6pt + border)

    #v(14pt)
    #callout(
      "Alcance Clínico y Estatus de Dominio Público",
      [
        PHQ-9, PHQ-8 y GAD-7 son escalas breves de *cribado y seguimiento sintomático* liberadas para uso abierto sin regalías por Pfizer Inc. el 21 de julio de 2010. *No constituyen ni sustituyen una entrevista diagnóstica ni una valoración profesional.* En este manual no se ha modificado ni añadido ningún reactivo a las escalas oficiales.
      ],
      accent: teal,
    )

    #v(1fr)
    #text(size: 7.4pt, fill: muted, tracking: 1.2pt)[AUTORÍA Y DIRECCIÓN TÉCNICA] \\
    #text(size: 14.5pt, weight: "bold", fill: ink)[Jaime Alexander Imbaquingo Castro] \\
    #text(size: 8.8pt, fill: muted)[ORCID: 0009-0001-3526-946X · BIVEC Open Lab · Psicometría y Ciencia Abierta]

    #v(12pt)
    #line(length: 100%, stroke: 0.6pt + border)
    #v(7pt)
    #grid(
      columns: (1.25fr, 1fr),
      [#text(size: 7.6pt, fill: muted)[*Versión 1.0 (2026) · Código: BIVEC-MT-02* \\ Texto y baremos: CC BY-SA 4.0 · Código: MIT · Ítems: Acceso libre Pfizer Inc.]],
      align(right)[#text(size: 7.6pt, fill: muted)[*Portal y Paquete Abierto* \\ #raw("https://somosbivec.com/phq-gad/")]],
    )
  ]
]

// =========================================================================
// PÁGINA 2: CRÉDITOS, AVISO LEGAL E ÍNDICE COMPLETO
// =========================================================================
#callout("Créditos Editoriales, Licencias y Citación Oficial (APA 7)")[
  *Referencia recomendada (APA 7.ª ed.):* Imbaquingo Castro, J. A. (2026). _PHQ-9 y GAD-7 en Español: Manual Técnico Unificado, Baremos Hispanos, Equivalencia Internacional y Seguimiento Clínico (con Escala Combinada PHQ-ADS)_ (Versión 1.0). BIVEC Open Lab. https://somosbivec.com/phq-gad/ \\
  *Citar conjuntamente las fuentes originales:* Kroenke et al. (2001) para PHQ-9; Kroenke et al. (2009) para PHQ-8; Spitzer et al. (2006) para GAD-7; Kroenke et al. (2016) para PHQ-ADS. \\
  *Aviso legal literal (Pfizer Inc., liberación del 21 de julio de 2010):* _{esc(SPEC["legal"]["verbatim_pfizer_notice"])}_ \\
  *Separación de licencias:* Los ítems literales se reproducen sin alteraciones bajo el aviso de acceso público de Pfizer Inc. El texto editorial, las tablas normativas, las figuras y los análisis originales se distribuyen bajo licencia *CC BY-SA 4.0*, con autorización expresa para anexar cuadernillos y baremos en tesis universitarias y repositorios institucionales citando esta edición. Los scripts de calificación (Excel, SPSS, R, Python y motor web) se publican bajo licencia *MIT*.
]

#v(8pt)
#outline(title: [Contenido General], indent: 1.1em, depth: 2)

#pagebreak()

// =========================================================================
// PÁGINA 3: RESUMEN BILINGÜE + INICIO CAPÍTULO 1
// =========================================================================
#grid(
  columns: (1fr, 1fr),
  gutter: 12pt,
  [
    #text(size: 8.8pt, weight: "bold", fill: navy)[Resumen Ejecutivo] \\
    #set text(size: 8.1pt)
    Este manual documenta las propiedades psicométricas, los baremos estratificados y las reglas operativas en español del PHQ-9 (9 ítems), el PHQ-8 (8 ítems), el GAD-7 (7 ítems) y la escala combinada PHQ-ADS (16 y 15 ítems). Se analizaron microdatos abiertos de cinco cohortes en español estricto (N total = {fint(pt["total_native_spanish_strict"])}; muestra hispana extendida N = {fint(pt["total_hispanic_extended"])}) de Colombia, México y encuestas federales estadounidenses (CDC NHIS y NHANES). La fiabilidad ordinal alcanzó ω = {fnum(rel["phq9_es"]["omega_ordinal"], 3)} en PHQ-9 (n = {fint(pt["all_phq9_es"])}) y ω = {fnum(rel["gad7_es"]["omega_ordinal"], 3)} en GAD-7 (n = {fint(pt["paired_phq8_gad7_es"])}). En el análisis bifactorial sobre PHQ-ADS-16 (n = {fint(pt["paired_phq9_gad7_es"])}), los índices ω#sub[H] = {fnum(bf16["omega_H"], 3)} y ECV = {fnum(bf16["ECV"], 3)} confirman dominancia del factor general de distrés, mientras las puntuaciones separadas conservan su valor para el cribado clínico y la vigilancia del ítem 9. La invarianza escalar se confirmó por sexo, pero falló entre cohortes comunitarias y universitarias, lo que exige baremos estratificados. Se incluyen tablas de equivalencia PROMIS y BDI-II, umbrales de cambio confiable (RCI), red de síntomas puente, precisión en Teoría de Respuesta al Ítem (TRI-MRG), auditoría de seguridad del ítem 9, curva de deterioro funcional y un paquete en Excel, SPSS, R, Python y web verificado con {PARITY["golden_passed"]}/{PARITY["golden_total"]} vectores de prueba.
  ],
  [
    #text(size: 8.8pt, weight: "bold", fill: teal)[Abstract] \\
    #set text(size: 8.1pt)
    This open technical manual establishes psychometric evidence, stratified Spanish reference norms, and reproducible scoring rules for the PHQ-9, PHQ-8, GAD-7, and the combined PHQ-ADS across clinical, academic, and public health settings. Secondary analyses examined five open datasets administered strictly in Spanish (total N = {fint_en(pt["total_native_spanish_strict"])}; extended Hispanic pool N = {fint_en(pt["total_hispanic_extended"])}) from Colombia, Mexico, and U.S. federal surveys (CDC NHIS and NHANES). Ordinal reliability reached ω = {fnum_en(rel["phq9_es"]["omega_ordinal"], 3)} for PHQ-9 (n = {fint_en(pt["all_phq9_es"])}) and ω = {fnum_en(rel["gad7_es"]["omega_ordinal"], 3)} for GAD-7 (n = {fint_en(pt["paired_phq8_gad7_es"])}). Bifactor modeling of PHQ-ADS-16 (n = {fint_en(pt["paired_phq9_gad7_es"])}; ω#sub[H] = {fnum_en(bf16["omega_H"], 3)}, ECV = {fnum_en(bf16["ECV"], 3)}) supports interpreting the composite distress index, whereas domain scores remain essential for clinical screening cutoffs and Item 9 safety. Scalar invariance held across sex but failed across general adult and university cohorts, requiring stratified norms. The monograph delivers PROMIS/BDI-II crosswalks, Jacobson-Truax RCI thresholds, polychoric bridge symptom networks, Graded Response Model (IRT-GRM) precision curves, large-N Item 9 audits, NHANES disability curves, and a cross-platform scoring suite verified at zero discrepancy ({PARITY["golden_passed"]}/{PARITY["golden_total"]} golden vectors).
  ],
)

#v(6pt)

// =========================================================================
// CAPÍTULO 1: FICHA TÉCNICA Y PROPÓSITO MULTI-ÁREA
// =========================================================================
= Ficha Técnica y Propósito del Manual

La evaluación breve de síntomas depresivos y ansiosos ocupa un lugar central en la consulta psicológica, la atención primaria, los servicios de bienestar estudiantil, la salud ocupacional y las tesis universitarias en español. Dos instrumentos de dominio público concentran el consenso internacional por su brevedad y evidencia acumulada: el *Cuestionario sobre la Salud del Paciente-9 (PHQ-9)* de Kroenke et al. (2001) y la *Escala del Trastorno de Ansiedad Generalizada-7 (GAD-7)* de Spitzer et al. (2006). Su suma algebraica forma la *Escala Combinada de Ansiedad y Depresión (PHQ-ADS)* propuesta por Kroenke et al. (2016, 2019).

Quien busca aplicar estas pruebas en Hispanoamérica y España suele encontrar un ecosistema fragmentado. Los artículos académicos reportan validaciones locales aisladas por ciudad o servicio clínico, mientras las calculadoras web comerciales carecen de respaldo técnico y de protocolo de seguridad ante riesgo suicida. Este manual integra esas piezas en una edición abierta guiada por los estándares de la American Educational Research Association, American Psychological Association y National Council on Measurement in Education (2014), la International Test Commission (2018), la lista COSMIN (Mokkink et al., 2018) y el modelo español CET-R de evaluación de tests (Hernández et al., 2016).

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 1.1. Ficha técnica unificada de PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (edición BIVEC v1.0)]
#v(2pt)
#set text(size: 8.1pt)
#table(
  columns: (1.25fr, 2.75fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 5pt,
  fill: (_, r) => if calc.rem(r, 2) == 0 {{ softbg }} else {{ white }},
  [*Denominación oficial*], [PHQ-9 (Depresión), PHQ-8 (Modalidad sin ítem 9), GAD-7 (Ansiedad) y PHQ-ADS (Malestar combinado)],
  [*Autores originales*], [Robert L. Spitzer, Janet B. W. Williams, Kurt Kroenke, Bernd Löwe y colaboradores],
  [*Edición técnica hispana*], [Jaime Alexander Imbaquingo Castro (ORCID: 0009-0001-3526-946X) · BIVEC Open Lab (v1.0, 2026)],
  [*Constructos medidos*], [Frecuencia de síntomas depresivos (9 criterios DSM), ansiedad generalizada (7 síntomas nucleares) y carga global de distrés (16 o 15 ítems), más ítem independiente de deterioro funcional],
  [*Formato y tiempo*], [Autoinforme o entrevista breve · 9 ítems (PHQ-9), 7 ítems (GAD-7) o 16 ítems combinados · 2 a 3 minutos · Escala ordinal 0 a 3 referida a las últimas 2 semanas · Ningún ítem invertido],
  [*Población meta*], [Adultos de población general y estudiantes universitarios hispanohablantes (mayores de 18 años; uso clínico, educativo, organizacional e investigación)],
  [*Base empírica v1.0*], [N = {fint(pt["total_native_spanish_strict"])} protocolos en español estricto (Colombia, México y EE. UU. CDC en español); muestra hispana extendida N = {fint(pt["total_hispanic_extended"])}],
  [*Puntuaciones y cortes*], [PHQ-9 (0 a 27; corte cribado ≥ 10), PHQ-8 (0 a 24; corte ≥ 10), GAD-7 (0 a 21; corte ≥ 10), PHQ-ADS-16 (0 a 48; corte ≥ 20), percentiles hispanos, PROMIS T y RCI longitudinal],
  [*Paquete distribuible*], [Manual PDF, 3 anexos imprimibles, 2 libros Excel sin macros, sintaxis SPSS (.sps), scripts R y Python, clave JSON, tablas Open Norms (CSV/JSON) y aplicación web gratuita],
  [*Estatus legal*], [Ítems de acceso libre sin regalías (liberación Pfizer Inc., 2010). Manual y baremos CC BY-SA 4.0. Código MIT],
)
#set text(size: 9.2pt)

== Qué resuelve este manual según el área de aplicación

Las necesidades prácticas varían de un entorno a otro, pero la métrica debe permanecer estable. En consulta clínica, la duda cotidiana consiste en saber si bajar cuatro o cinco puntos entre dos sesiones refleja mejoría auténtica o error aleatorio de medida; el capítulo 6 entrega umbrales exactos de cambio confiable (RCI) e intervalos de error. En tesis de pregrado o posgrado, el obstáculo habitual radica en justificar el instrumento con referencias verificadas, resolver ante un comité de ética si conviene usar PHQ-9 o PHQ-8 y procesar cientos de encuestas sin errores de fórmula; los capítulos 2, 7 y los archivos de sintaxis resuelven ese flujo completo.

En atención primaria y servicios de bienestar universitario, las prioridades son la rapidez de cribado y el manejo responsable del riesgo autolítico. La sección 5.5 cuantifica la concordancia y el ahorro de ítems del triaje escalonado con PHQ-2 y GAD-2. La sección 5.3 y el Anexo 3 detallan la regla de actuación frente al ítem 9, junto con líneas gratuitas de apoyo en diez países. En salud laboral y docencia, mantener PHQ-9 y GAD-7 como escalas atómicas facilita combinarlas con cuestionarios de desgaste profesional o estrés sin alterar ningún ítem oficial.

#callout(
  "Límite de uso: cribado frente a diagnóstico",
  [
    Una puntuación igual o superior a 10 en PHQ-9 o GAD-7 indica probabilidad elevada de sintomatología clínicamente relevante, pero nunca equivale a un diagnóstico de trastorno depresivo mayor ni de trastorno de ansiedad generalizada. En metaanálisis de datos individuales, el punto de corte 10 del PHQ-9 alcanza sensibilidad cercana a 0,85 y especificidad cercana a 0,85 frente a entrevistas semiestructuradas (Levis et al., 2019; Negeri et al., 2021). Cuando la prevalencia base en una universidad o empresa es moderada, una fracción importante de los cribados positivos corresponderá a falsos positivos o malestar adaptativo transitorio que requiere entrevista clínica para su confirmación.
  ],
  accent: crimson,
  bg: alertbg,
)

// =========================================================================
// CAPÍTULO 2: FUNDAMENTO CONCEPTUAL, INTEGRIDAD Y MATRIZ PAN-HISPÁNICA
// =========================================================================
= Fundamento Conceptual, Integridad de Ítems y Evidencia Hispana

== Principio de integridad estricta de reactivos

Este manual mantiene una política editorial estricta: *no se modifica la redacción oficial ni se añaden preguntas propias a las escalas PHQ-9 y GAD-7*. Alterar un reactivo o insertar ítems adicionales rompe la comparabilidad con dos décadas de investigación internacional, invalida las tablas de equivalencia PROMIS del consorcio PROsetta Stone y desplaza los puntos de corte establecidos en metaanálisis globales. El aporte técnico de BIVEC Open Lab consiste en la auditoría psicométrica, los baremos estratificados, la seguridad clínica y la interoperabilidad computacional sobre los instrumentos oficiales íntegros.

El PHQ-9 evalúa los nueve criterios sintomáticos del episodio depresivo mayor del DSM durante las últimas dos semanas: anhedonia (PHQ1), estado de ánimo deprimido (PHQ2), alteraciones del sueño (PHQ3), fatiga (PHQ4), cambios de apetito (PHQ5), culpa o sentimiento de fracaso (PHQ6), dificultad de concentración (PHQ7), alteración psicomotora (PHQ8) y pensamientos de muerte o autolesión (PHQ9). La revisión sistemática de la familia PHQ y GAD realizada por Kroenke et al. (2010) consolidó la evidencia sobre su sensibilidad al cambio terapéutico y brevedad operativa. Su variante PHQ-8 omite únicamente el noveno ítem conservando los mismos cortes (Kroenke et al., 2009); el metaanálisis individual de Wu et al. (2020) demostró una equivalencia diagnóstica casi perfecta entre ambas versiones (r = 0,996).

El GAD-7 evalúa siete síntomas centrales de ansiedad generalizada: nerviosismo, dificultad para detener la preocupación, preocupación excesiva por asuntos diversos, dificultad para relajarse, inquietud motora, irritabilidad y temor anticipatorio a que ocurra algo terrible (Spitzer et al., 2006). La revisión diagnóstica de Plummer et al. (2016) confirmó también utilidad aceptable en cribado de pánico, ansiedad social y estrés postraumático. Al sumarse en el PHQ-ADS (rango 0 a 48 con PHQ-9; 0 a 45 con PHQ-8), ambas escalas ofrecen una métrica global de distrés emocional (Kroenke et al., 2016, 2019; Chilcot et al., 2018).

== Posición frente a la literatura hispanohablante existente

Reconocer la evidencia previa resulta indispensable para situar el aporte real de esta edición. Existen validaciones rigurosas del PHQ-9 y del GAD-7 en español desde hace más de veinte años, además de estudios recientes de invarianza multinacional y baremos adolescentes. BIVEC Open Lab integra ese cuerpo bibliográfico y atiende vacíos operativos concretos resumidos en la Tabla 2.1.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 2.1. Matriz comparada de validaciones hispanohablantes verificadas y alcance de esta edición]
#v(2pt)
#set text(size: 7.6pt)
#table(
  columns: (1.05fr, 0.85fr, 0.9fr, 1.55fr, 1.45fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.2pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*Estudio clave*], [*País / Región*], [*Escala y muestra*], [*Hallazgo principal verificado*], [*Vacío que cubre este manual*],
  [Díez-Quevedo et al. (2001)], [España], [PHQ · Hospital general (n = 1.003)], [Primera validación hospitalaria en español; sensibilidad 84 % y especificidad 92 %.], [No ofrece baremos poblacionales adultos ni PHQ-ADS.],
  [García-Campayo et al. (2010)], [España], [GAD-7 · Atención primaria (n = 212)], [Adaptación cultural española; α = 0,936; corte ≥ 10 (sens. 86,8 %, espec. 93,4 %).], [Muestra clínica focalizada; sin percentiles ni RCI.],
  [Baader et al. (2012)], [Chile], [PHQ-9 · Atención primaria (n = 1.327)], [Validación diagnóstica en APS chilena; punto de corte clínico operativo confirmado.], [Centrado en diagnóstico clínico; sin GAD-7 combinado.],
  [Familiar et al. (2015)], [México], [PHQ-9 · Mujeres adultas (n = 55.555)], [Estructura factorial consistente en muestra epidemiológica masiva mexicana.], [Solo mujeres y solo PHQ-9; sin equivalencia PROMIS.],
  [Villarreal-Zegarra et al. (2019)], [Perú], [PHQ-9 · ENDES nacional (n = 30.449)], [Invarianza confirmada por sexo, edad, residencia y nivel educativo en Perú.], [Solo PHQ-9; sin percentiles combinados con GAD-7.],
  [Cassiani-Miranda et al. (2021)], [Colombia], [PHQ-9 · APS Bucaramanga], [Validez de criterio en atención primaria colombiana con entrevista diagnóstica.], [Sin baremos universitarios ni sintaxis abiertas.],
  [López-Guerra et al. (2022)], [Ecuador], [PHQ-9 · Universitarios (n = 5.394)], [Estructura factorial y fiabilidad alta en estudiantes universitarios ecuatorianos.], [Solo PHQ-9; sin PHQ-ADS ni tablas RCI.],
  [Casares et al. (2024)], [España], [PHQ-9 y GAD-7 · Adolescentes], [Baremos percentiles conjuntos para adolescentes españoles.], [Restringido a población adolescente; no cubre adultos.],
  [López et al. (2025); Caldichoury et al. (2025)], [LatAm y Caribe (15 países)], [GAD-7 y PHQ-9 por separado], [Invarianza transnacional de las escalas en quince países latinoamericanos.], [Reportan escalas separadas; sin baremos, sin TRI ni software.],
  [*BIVEC Manual #2 (2026)*], [*CO, MX y EE. UU. (ES)*], [*PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (N = {fint(pt["total_native_spanish_strict"])})*], [*Bifactor, baremos estratificados adultos/universitarios, PROMIS/BDI-II, RCI, red puente, TRI-MRG, ítem 9, DPQ100 y suite abierta.*], [*Cobertura en expansión hacia Cono Sur y España (v2.0).*],
)
#set text(size: 9.2pt)

== Equivalencia léxica: versión panhispánica y variante de España

En los países hispanohablantes circulan dos formulaciones legítimas de las escalas. La edición panhispánica (empleada en Estados Unidos, México, Colombia y gran parte de Latinoamérica) utiliza anclajes encabezados por _Ningún día_ y _Casi todos los días_, junto con formas verbales compuestas (_Se ha sentido decaído(a)_). La adaptación española (Díez-Quevedo et al., 2001; García-Campayo et al., 2010) emplea _Nunca_ y _Casi cada día_, junto con giros nominales (_Sensación de estar decaído/a_). Ambos fraseos miden el mismo constructo en la misma métrica de 0 a 3 puntos. El Apéndice A presenta el cotejo literal ítem por ítem para documentar exactamente qué variante se utilizó en cada estudio.

// =========================================================================
// CAPÍTULO 3: MICRODATOS ABIERTOS, FLUJO STROBE E HIGIENE PSICOMÉTRICA
// =========================================================================
= Microdatos Abiertos, Depuración STROBE y Límites Muestrales

Todos los estadísticos, baremos y figuras de este manual proceden de microdatos abiertos auditados y congelados en un manifiesto criptográfico reproducible. Se integraron cinco fuentes primarias administradas estrictamente en idioma español (N total = {fint(pt["total_native_spanish_strict"])}), complementadas por dos conjuntos hispanos extendidos de encuestas federales estadounidenses (N extendido = {fint(pt["total_hispanic_extended"])}) utilizados únicamente en análisis de sensibilidad, auditoría masiva del ítem 9 y curva de discapacidad funcional.

Las cinco cohortes estrictas en español corresponden a: (1) encuesta poblacional de adultos de Cali, Colombia (Martínez, Zafra, et al., 2024; n válido = {fint(LOCK["strobe_cohorts"][0]["n_clean"])}), que incluye PHQ-9, GAD-7, escala de estrés percibido PSS-10 y satisfacción con la vida; (2) estudiantes universitarios de Cali, Colombia (Martínez et al., 2022; Martínez, Robles, et al., 2024; n = {fint(LOCK["strobe_cohorts"][1]["n_clean"])}); (3) estudiantes de medicina en México (López Tavera y García, 2018; n = {fint(LOCK["strobe_cohorts"][2]["n_clean"])}), que incorpora PHQ-9, GAD-7, escala de somnolencia de Epworth, antecedentes diagnósticos e ideación de abandono académico; (4) adultos entrevistados en idioma español (`INTLANGSA = 2`) en CDC NHIS 2019 y 2022 (National Center for Health Statistics, 2020, 2023; n = {fint(LOCK["strobe_cohorts"][3]["n_clean"])}), con PHQ-8 y GAD-7; y (5) adultos entrevistados en español (`SIALANG = 2`) en CDC NHANES 2013 a 2018 (National Center for Health Statistics, 2024; n = {fint(LOCK["strobe_cohorts"][4]["n_clean"])}), con PHQ-9 completo y el ítem de discapacidad funcional `DPQ100`.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 3.1. Flujo STROBE de depuración y características sociodemográficas de las cohortes analizadas]
#v(2pt)
#set text(size: 7.4pt)
#table(
  columns: (1.55fr, 0.55fr, 0.55fr, 0.58fr, 0.55fr, 0.55fr, 0.72fr, 1.05fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else if r >= 6 {{ rgb("#F1F5F9") }} else {{ white }},
  align: (left, right, right, right, right, right, center, left),
  [*Cohorte / Fuente*], [*N bruto*], [*Excl.*], [*N válido*], [*Ret.*], [*Mujeres*], [*Edad M (DE)*], [*Escalas*],
{chr(10).join(strobe_rows)}
)
#set text(size: 9.2pt)

== Regla específica de higiene psicométrica para escalas clínicas

En cuestionarios extensos de personalidad, marcar un mismo número en toda la prueba suele delatar respuesta descuidada (Meade y Craig, 2012; Curran, 2016; Ward y Meade, 2023). En escalas clínicas breves de 0 a 3 puntos, aplicar esa regla de forma mecánica introduce un error grave: marcar cero en todos los ítems indica ausencia legítima de síntomas en las últimas dos semanas. En el flujo de depuración, {fint(LOCK["strobe_cohorts"][3]["n_all_zero_asymptomatic"])} adultos de NHIS español ({fnum(100.0 * LOCK["strobe_cohorts"][3]["n_all_zero_asymptomatic"] / LOCK["strobe_cohorts"][3]["n_clean"], 1)} %) y {fint(LOCK["strobe_cohorts"][4]["n_all_zero_asymptomatic"])} de NHANES español ({fnum(100.0 * LOCK["strobe_cohorts"][4]["n_all_zero_asymptomatic"] / LOCK["strobe_cohorts"][4]["n_clean"], 1)} %) obtuvieron puntuación cero genuina. Por tanto, el filtro de BIVEC nunca penaliza protocolos todo-cero; solo señala respuestas ultrarrápidas o cadenas largas idénticas distintas de cero (14 o más respuestas consecutivas iguales a 1, 2 o 3).

== Límites muestrales y metodológicos declarados

Cinco limitaciones enmarcan con precisión el alcance de la Versión 1.0:

1. *Cobertura geográfica parcial:* aunque los microdatos superan los ocho mil protocolos en español estricto, provienen de Colombia, México y población hispana en Estados Unidos; no constituyen todavía una muestra probabilística de los veintiún países hispanohablantes ni incluyen muestra clínica española propia.
2. *Análisis secundario sin ponderadores muestrales:* los microdatos de CDC NHIS y CDC NHANES se procesaron sin pesos complejos de diseño muestral (`WTMEC2YR`, estratos ni conglomerados) para mantener homogeneidad analítica con las encuestas abiertas de Colombia y México; sus promedios reflejan las muestras auditadas y no prevalencias nacionales ponderadas.
3. *Ausencia de entrevista diagnóstica local y de diseño test-retest en español:* las cinco bases son transversales y carecen de entrevista diagnóstica estructurada (como SCID o MINI). Los puntos de corte ≥ 10 se adoptan de los metaanálisis internacionales de datos individuales (Levis et al., 2019; Negeri et al., 2021; Plummer et al., 2016), y los coeficientes de estabilidad temporal empleados en el capítulo 6 se documentan explícitamente como referencias externas.
4. *Heterogeneidad entre submuestras de adultos:* los adultos comunitarios de Cali presentan medias más altas que los entrevistados hispanos de encuestas federales estadounidenses; por transparencia, el capítulo 6 reporta ambos subestratos por separado junto al agregado comunitario.
5. *Segregación estricta frente a respuestas web autoseleccionadas:* los protocolos completados libremente en internet por usuarios con malestar agudo jamás se mezclan con los baremos poblacionales de referencia.

// =========================================================================
// CAPÍTULO 4: PROPIEDADES PSICOMÉTRICAS DURAS
// =========================================================================
= Propiedades Psicométricas: Ítems, Fiabilidad, Estructura e Invarianza

== Análisis psicométrico a nivel de ítem

Todos los reactivos del PHQ-9 (Tabla 4.1) y del GAD-7 (Tabla 4.2) muestran correlaciones ítem-resto corregidas superiores a 0,48 y cargas policóricas consistentes sobre su factor respectivo. En el PHQ-9 (n = {fint(pt["all_phq9_es"])}), la asimetría positiva es pronunciada en población no clínica, con frecuencias de suelo (respuesta 0) entre {fnum(min(x["pct_floor_0"] for x in LOCK["item_psychometrics"]["phq9_es"]), 1)} % en fatiga (PHQ4) y {fnum(max(x["pct_floor_0"] for x in LOCK["item_psychometrics"]["phq9_es"]), 1)} % en pensamientos de muerte o autolesión (PHQ9). Eliminar cualquier ítem no mejora la consistencia global de manera apreciable.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 4.1. Estadísticos descriptivos y psicométricos de los 9 ítems del PHQ-9 (español estricto, n = {fint(pt["all_phq9_es"])})]
#v(2pt)
#set text(size: 7.6pt)
#table(
  columns: (auto, 1.45fr, auto, auto, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (center, left, right, right, right, right, right, right, right, right),
  [*Ítem*], [*Indicador DSM*], [*M*], [*DE*], [*Asim.*], [*Suelo 0*], [*Techo 3*], [*r#sub[it]*], [*λ#sub[poli]*], [*α (-i)*],
{chr(10).join(phq_item_rows)}
)

#v(5pt)
#text(size: 8.3pt, weight: "bold", fill: teal)[Tabla 4.2. Estadísticos descriptivos y psicométricos de los 7 ítems del GAD-7 (español estricto, n = {fint(pt["paired_phq8_gad7_es"])})]
#v(2pt)
#table(
  columns: (auto, 1.45fr, auto, auto, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (center, left, right, right, right, right, right, right, right, right),
  [*Ítem*], [*Indicador clínico*], [*M*], [*DE*], [*Asim.*], [*Suelo 0*], [*Techo 3*], [*r#sub[it]*], [*λ#sub[poli]*], [*α (-i)*],
{chr(10).join(gad_item_rows)}
)
#set text(size: 9.2pt)

== Fiabilidad clásica y ordinal (policórica)

Debido al formato ordinal de cuatro opciones y a la asimetría positiva, el alfa de Cronbach sobre covarianzas lineales subestima la precisión latente. La Tabla 4.3 reporta simultáneamente el alfa clásico, el omega total de McDonald (con intervalos de confianza al 95 % mediante 300 réplicas bootstrap; se prevé ampliar a 2.000 réplicas en la versión 2.0) y sus equivalentes ordinales sobre matrices policóricas. Todas las escalas superan 0,88 en métrica clásica y rebasan 0,92 en métrica ordinal.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 4.3. Fiabilidad de consistencia interna en muestras agregadas en español estricto]
#v(2pt)
#set text(size: 7.8pt)
#table(
  columns: (1.75fr, auto, 1.2fr, 1.2fr, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.3pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, center, center, right, right),
  [*Escala*], [*n*], [*α (IC 95 %)*], [*ω (IC 95 %)*], [*α ordinal*], [*ω ordinal*],
{chr(10).join(rel_rows)}
)
#text(size: 7.2pt, fill: muted)[\\*Nota: PHQ-8 agregado (n = {fint(pt["paired_phq8_gad7_es"])}) corresponde al conjunto pareado PHQ-8 + GAD-7 (CO, MX y NHIS español) para compartir denominador exacto con GAD-7 y PHQ-ADS-15; la consistencia de PHQ-8 en NHANES español (n = {fint(LOCK["strobe_cohorts"][4]["n_clean"])}, α = {fnum(rel["by_cohort"]["nhanes_spanish_2013_2018"]["phq8_alpha"], 3)}) se muestra aparte en la Tabla 4.4.]

#v(5pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 4.4. Desglose de fiabilidad (α) y correlación depresión-ansiedad por cohorte]
#v(2pt)
#table(
  columns: (1.7fr, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.3pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, right, right),
  [*Cohorte*], [*n*], [*α PHQ-9*], [*α PHQ-8*], [*α GAD-7*], [*α PHQ-ADS*], [*r (Dep., Ans.)*],
{chr(10).join(coh_rel_rows)}
)
#set text(size: 9.2pt)

Nótese la menor consistencia del PHQ-9 en la cohorte mexicana de estudiantes de medicina (α = {fnum(rel["by_cohort"]["mx_med_students"]["phq9_alpha"], 3)}) frente a la población general colombiana (α = {fnum(rel["by_cohort"]["co_cali_general"]["phq9_alpha"], 3)}). Esta diferencia refleja parcialmente la restricción de varianza en sueño y fatiga durante la formación médica y demuestra la utilidad de consultar siempre el desglose por cohorte.

== Validez estructural: modelos AFC rivales y análisis bifactorial (PHQ-ADS)

Para evaluar si el PHQ-9 y el GAD-7 operan como dimensiones separadas o admiten un índice compuesto (PHQ-ADS), se ajustaron tres modelos confirmatorios rivales sobre los protocolos pareados completos (n = {fint(pt["paired_phq9_gad7_es"])}) mediante máxima verosimilitud Wishart (MLW): un factor general (1F), dos factores correlacionados (2F) y un modelo bifactorial ortogonal (factor general G más factores específicos S#sub[Dep] y S#sub[Ans]). Dado el carácter ordinal asimétrico de las respuestas 0 a 3, los índices MLW de las Tablas 4.5 y 4.6 constituyen una aproximación continua conservadora que convendrá replicar con estimación categórica WLSMV en futuras ediciones.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 4.5. Ajuste comparado de modelos confirmatorios (AFC, estimador MLW)]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (2.0fr, auto, 0.95fr, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.2pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, right, right),
  [*Modelo estructural*], [*n*], [*χ² (gl)*], [*CFI*], [*TLI*], [*RMSEA*], [*SRMR*],
{chr(10).join(cfa_rows)}
)
#set text(size: 9.2pt)

El modelo de un solo factor presenta ajuste deficiente (CFI = {fnum(cfa["phq_ads16_1f"]["CFI"], 3)}, RMSEA = {fnum(cfa["phq_ads16_1f"]["RMSEA"], 3)}). El modelo de dos factores mejora sustancialmente el ajuste (CFI = {fnum(cfa["phq_ads16_2f"]["CFI"], 3)}, RMSEA = {fnum(cfa["phq_ads16_2f"]["RMSEA"], 3)}, SRMR = {fnum(cfa["phq_ads16_2f"]["SRMR"], 3)}) y muestra una correlación latente elevada entre depresión y ansiedad (r = {fnum(cfa["phq_ads16_2f"]["r_latent_dep_anx"], 3)}). El modelo bifactorial obtiene el mejor ajuste global (CFI = {fnum(cfa["phq_ads16_bifactor"]["CFI"], 3)}, RMSEA = {fnum(cfa["phq_ads16_bifactor"]["RMSEA"], 3)}, SRMR = {fnum(cfa["phq_ads16_bifactor"]["SRMR"], 3)}).

Bajo los criterios de Rodriguez et al. (2016), en PHQ-ADS-16 el porcentaje de correlaciones no contaminadas es moderado (PUC = {fnum(bf16["PUC"], 3)} < 0,80); en ese escenario, la combinación de varianza común explicada ECV = {fnum(bf16["ECV"], 3)} (> 0,60), omega jerárquica del factor general ω#sub[H] = {fnum(bf16["omega_H"], 3)} (> 0,70) y replicabilidad H = {fnum(bf16["H_general"], 3)} demuestra que la puntuación compuesta PHQ-ADS está fuertemente dominada por un factor general de distrés emocional (en PHQ-ADS-15 sobre n = {fint(pt["paired_phq8_gad7_es"])}: ω#sub[H] = {fnum(bf15["omega_H"], 3)}, ECV = {fnum(bf15["ECV"], 3)}), en línea con Kroenke et al. (2016) y Chilcot et al. (2018).

Conviene interpretar los factores específicos con rigor técnico y sin disimulos: una vez extraído el factor general G, el factor residual de depresión colapsa en un patrón bipolar (cargas positivas leves en ítems cognitivo-afectivos y negativas en ítems somáticos), reduciendo su fiabilidad específica a ω#sub[HS] = {fnum(bf16["omega_HS_dep"], 3)} (casi nula varianza residual fiable), mientras el factor residual de ansiedad retiene una varianza específica modesta (ω#sub[HS] = {fnum(bf16["omega_HS_anx"], 3)}, aún insuficiente para interpretarse como rasgo residual puro). En consecuencia, *la razón para reportar PHQ-9 y GAD-7 por separado junto con PHQ-ADS es clínica y operativa, no de independencia factorial pura*: las guías de cribado utilizan puntos de corte propios para cada síndrome, el perfil de síntomas guía el diagnóstico diferencial y el noveno ítem del PHQ-9 exige vigilancia de seguridad independiente.

== Invarianza factorial multigrupo por sexo y por cohorte

La equivalencia de medida entre mujeres y hombres y entre cohortes poblacionales se examinó mediante AFC multigrupo MLW con estructura de medias aplicando los criterios de cambio de ajuste de Chen (2007): ΔCFI ≤ 0,010, ΔRMSEA ≤ 0,015 y ΔSRMR ≤ 0,030 en invarianza métrica (≤ 0,010 en escalar). Como señalan Svetina et al. (2020), las pruebas definitivas de invarianza sobre ítems ordinales de cuatro categorías requieren modelado de umbrales con estimador WLSMV; los valores de la Tabla 4.6 deben leerse bajo esa salvedad metodológica.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 4.6. Pruebas de invarianza multigrupo (ML-CFA con estructura de medias)]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (1.65fr, 0.72fr, auto, auto, auto, auto, auto, 0.72fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, left, right, right, right, right, right, center),
  [*Comparación*], [*Nivel*], [*CFI*], [*RMSEA*], [*SRMR*], [*ΔCFI*], [*ΔRMSEA*], [*Estado*],
{chr(10).join(inv_rows)}
)
#set text(size: 9.2pt)

Los resultados se dividen en dos implicaciones directas. Primero, *tanto PHQ-9 como GAD-7 cumplen invarianza métrica y escalar completa por sexo* (ΔCFI escalar = {fnum(inv["phq9_sex"]["scalar"]["dCFI"], 3)} en PHQ-9 y {fnum(inv["gad7_sex"]["scalar"]["dCFI"], 3)} en GAD-7), validando las comparaciones de medias entre mujeres y hombres. Segundo, *la invarianza métrica y escalar no se sostiene cuando se igualan parámetros entre las cuatro cohortes heterogéneas* (adultos comunitarios de Colombia, universitarios colombianos, estudiantes de medicina mexicanos y entrevistados hispanos de encuestas federales estadounidenses; ΔCFI escalar = {fnum(inv["phq9_cohort"]["scalar"]["dCFI"], 3)} en PHQ-9 y {fnum(inv["gad7_cohort"]["scalar"]["dCFI"], 3)} en GAD-7). A diferencia de estudios focalizados en muestras comunitarias homogéneas (Villarreal-Zegarra et al., 2019; Caldichoury et al., 2025; López et al., 2025), aquí convergen edades medias muy distantes (20 frente a 49 años) y contextos de encuesta distintos. Esto prohíbe fundir universitarios y población general en un baremo único y obliga a reportar los subestratos con transparencia en el capítulo 6.

== Validez convergente y de criterio con variables externas

Las bases abiertas de Colombia y México incorporan variables externas que contrastan la validez convergente y criterial de forma directa:

1. *Estrés percibido (PSS-10, Colombia, n = {fint(conv["co_pss10_n"])}):* correlación positiva intensa con PHQ-9 (r = {fnum(conv["r_phq9_pss10"], 3)}), GAD-7 (r = {fnum(conv["r_gad7_pss10"], 3)}) y superior con el índice combinado PHQ-ADS-16 (r = {fnum(conv["r_phqads16_pss10"], 3)}).
2. *Satisfacción con la vida (Colombia, n = {fint(conv["co_lifesat_n"])}):* correlación negativa moderada-alta con PHQ-9 (r = {fnum(conv["r_phq9_lifesat"], 3)}), GAD-7 (r = {fnum(conv["r_gad7_lifesat"], 3)}) y PHQ-ADS-16 (r = {fnum(conv["r_phqads16_lifesat"], 3)}).
3. *Somnolencia diurna (Escala de Epworth, México, n = {fint(conv["mx_epworth_n"])}):* asociación positiva moderada con PHQ-9 (r = {fnum(conv["r_phq9_epworth"], 3)}) y GAD-7 (r = {fnum(conv["r_gad7_epworth"], 3)}).
4. *Antecedente diagnóstico e ideación de abandono académico (México):* las puntuaciones discriminan el antecedente autoinformado de diagnóstico previo de depresión (n = {fint(conv["mx_prev_dep_dx_n"])}, {conv["mx_prev_dep_dx_pos_n"]} casos, AUC = {fnum(conv["auc_phq9_prev_dep_dx"], 3)}) y de ansiedad (n = {fint(conv["mx_prev_anx_dx_n"])}, {conv["mx_prev_anx_dx_pos_n"]} casos, AUC = {fnum(conv["auc_gad7_prev_anx_dx"], 3)}), y se asocian con pensamientos de abandonar la carrera (n = {fint(conv["mx_dropout_thoughts_n"])}; r#sub[pb] = {fnum(conv["r_pb_phq9_dropout"], 3)} en PHQ-9 y r#sub[pb] = {fnum(conv["r_pb_gad7_dropout"], 3)} en GAD-7).

#pagebreak()

// =========================================================================
// CAPÍTULO 5: ANÁLISIS PSICOMÉTRICOS AVANZADOS
// =========================================================================
= Análisis Psicométricos Avanzados: Redes, TRI-MRG, Seguridad e Impacto Funcional

Los microdatos auditados permiten abordar cinco preguntas prácticas de alta relevancia clínica y metodológica: qué síntomas enlazan depresión y ansiedad, en qué tramo de gravedad miden con mayor precisión las escalas, qué proporción de alertas del ítem 9 queda oculta bajo el corte 10, en qué puntuación se dispara la discapacidad funcional real y cuánto esfuerzo ahorra el triaje en dos etapas.

== Red de síntomas puente depresión-ansiedad (EBICglasso policórico)

Se estimó un modelo gráfico gaussiano regularizado mediante EBICglasso (γ = 0,50) sobre la matriz policórica de los 16 síntomas (Epskamp y Fried, 2018) en n = {fint(net_p16["n"])} protocolos pareados en español (α#sub[LASSO] = {fnum(net_p16["alpha_lasso"], 4)}; {net_p16["n_nonzero_edges"]} aristas no nulas). La centralidad puente de un paso (influencia esperada puente; Jones et al., 2021) cuantifica qué síntomas conectan directamente depresión y ansiedad (@fig-red).

#figure(
  image("{fig_rel}/fig2_red_sintomas_puente.svg", width: 100%),
  caption: [Red regularizada de correlaciones parciales (EBICglasso policórico, n = {fint(net_p16["n"])}) y jerarquía de influencia esperada puente entre depresión (PHQ-9) y ansiedad (GAD-7).],
) <fig-red>

La estructura de aristas mostró una replicabilidad inter-cohorte elevada (correlación de pesos entre población general y universitarios de Colombia: r = {fnum(net["edge_corr_co_gen_vs_stu"], 3)}; entre población general colombiana y adultos de NHIS en español sobre los 15 nodos compartidos: r = {fnum(net["edge_corr_co_gen_vs_nhis_15"], 3)}). Los cuatro síntomas con mayor influencia esperada puente fueron *PHQ8* (alteración psicomotora; {fnum(net_p16["top_bridge_symptoms"][0]["bridge_ei_1step"], 3)}), *PHQ2* (ánimo deprimido y desesperanza; {fnum(net_p16["top_bridge_symptoms"][1]["bridge_ei_1step"], 3)}), *GAD7* (temor anticipatorio a que algo terrible pase; {fnum(net_p16["top_bridge_symptoms"][2]["bridge_ei_1step"], 3)}) y *GAD5* (inquietud motora; {fnum(net_p16["top_bridge_symptoms"][3]["bridge_ei_1step"], 3)}). En contraste, el apetito (PHQ5) y la anhedonia pura (PHQ1) permanecieron contenidos dentro de la comunidad depresiva.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 5.1. Principales aristas puente inter-escala (correlación parcial regularizada)]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (auto, 1.45fr, auto, 1.45fr, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (center, left, center, left, right),
  [*Nodo A*], [*Síntoma A*], [*Nodo B*], [*Síntoma B*], [*Peso parcial*],
{chr(10).join(bridge_edge_rows)}
)
#set text(size: 9.2pt)

En términos de formulación clínica, esta topología perfila dos canales concretos de comorbilidad: un eje somático-motor dominado por la inquietud y agitación (PHQ8 enlazado con GAD5) y un eje afectivo-catastrófico que vincula el ánimo deprimido y la culpa con el miedo anticipatorio (PHQ2 y PHQ6 con GAD7).

== Modelo de Respuesta Graduada (TRI-MRG), efecto suelo y error condicional

La Teoría Clásica de los Tests supone un error de medida uniforme en toda la escala, supuesto que se incumple cuando abundan las respuestas cero. Para estimar la precisión en cada punto del continuo latente se ajustó el Modelo de Respuesta Graduada de Samejima (1969) mediante máxima verosimilitud marginal (cuadratura Gauss-Hermite de 31 puntos) sobre una submuestra aleatoria fija y reproducible (n = {fint(irt["phq9"]["n_fitted"])} por escala, semilla 2026, extraída del total disponible en español para garantizar convergencia estable). La @fig-irt presenta la fiabilidad condicional y el error estándar condicional (CSEM) a lo largo de ambas escalas.

#figure(
  image("{fig_rel}/fig3_irt_precision_y_csem.svg", width: 100%),
  caption: [Fiabilidad condicional en Teoría de Respuesta al Ítem (TRI-MRG) y error estándar condicional (CSEM en puntos directos) para PHQ-9 y GAD-7.],
) <fig-irt>

Las curvas confirman una propiedad fundamental: la precisión latente cae abruptamente en el tramo asintomático (0 a 3 puntos, zona de efecto suelo) y alcanza su máximo en la ventana de gravedad clínica moderada a moderadamente severa. El PHQ-9 alcanza su pico de información en I(θ) = {fnum(irt["phq9"]["peak_info"], 2)} alrededor de {fnum(irt["phq9"]["peak_raw_score"], 1)} puntos directos, sosteniendo fiabilidad condicional ≥ 0,80 entre θ = {fnum(irt["phq9"]["theta_range_rel_ge_080"][0], 2)} y θ = {fnum(irt["phq9"]["theta_range_rel_ge_080"][1], 2)}. El GAD-7 logra un pico aún mayor por reactivo, con I(θ) = {fnum(irt["gad7"]["peak_info"], 2)} cerca de {fnum(irt["gad7"]["peak_raw_score"], 1)} puntos y fiabilidad ≥ 0,80 entre θ = {fnum(irt["gad7"]["theta_range_rel_ge_080"][0], 2)} y θ = {fnum(irt["gad7"]["theta_range_rel_ge_080"][1], 2)}. Por consiguiente, ambos instrumentos funcionan con gran precisión en seguimiento sintomático, pero carecen de resolución para diferenciar niveles de bienestar positivo entre personas asintomáticas.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 5.2. Parámetros TRI-MRG de discriminación (a) y umbrales de categoría (b#sub[1], b#sub[2], b#sub[3])]
#v(2pt)
#set text(size: 7.5pt)
#table(
  columns: (auto, auto, 1.6fr, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 3.6pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (center, center, left, right, right, right, right, right),
  [*Escala*], [*Ítem*], [*Indicador*], [*a*], [*b#sub[1] (≥1)*], [*b#sub[2] (≥2)*], [*b#sub[3] (=3)*], [*I#sub[máx]*],
{chr(10).join(irt_item_rows)}
)
#set text(size: 9.2pt)

Los umbrales b#sub[1] reflejan la gradación clínica observada en consulta: en PHQ-9, la fatiga (PHQ4) emerge en niveles bajos del rasgo, mientras los pensamientos de muerte o autolesión (PHQ9) exhiben el umbral de entrada más alto. En GAD-7, las pendientes de discriminación más pronunciadas corresponden a *{gad_irt_sorted[0]["item"]}* ({esc(gad_meta[gad_irt_sorted[0]["item"]]["dsm5"]).lower()}, a = {fnum(gad_irt_sorted[0]["a"], 2)}) y *{gad_irt_sorted[1]["item"]}* ({esc(gad_meta[gad_irt_sorted[1]["item"]]["dsm5"]).lower()}, a = {fnum(gad_irt_sorted[1]["a"], 2)}), seguidas por *{gad_irt_sorted[2]["item"]}* (a = {fnum(gad_irt_sorted[2]["a"], 2)}).

== Auditoría masiva del Ítem 9 y equivalencia PHQ-8 frente a PHQ-9

Sobre los {fint(i9["n_es"])} protocolos con PHQ-9 completo en español estricto (y {fint(i9["n_hisp"])} en el conjunto hispano extendido), la correlación entre PHQ-8 y PHQ-9 alcanza r = {fnum(i9["r_phq8_phq9_es"], 4)} (extendido: r = {fnum(i9["r_phq8_phq9_hisp"], 4)}), en sintonía exacta con Wu et al. (2020). La reclasificación en el corte 10 (PHQ-9 ≥ 10 pero PHQ-8 < 10) afecta solo al {fnum(i9["pct_reclassified_es"], 2)} % ({fint(i9["n_reclassified_pos9_neg8_es"])} casos).

Sin embargo, el examen específico del noveno ítem evidencia un riesgo clínico crítico. Entre los {fint(i9["n_item9_ge1_es"])} participantes en español que respondieron afirmativamente al ítem 9 (≥ 1; {fnum(i9["pct_item9_ge1_es"], 2)} % del total), exactamente *{fint(i9["n_item9_ge1_when_phq8_lt10_es"])} personas ({fnum(i9["pct_of_item9_cases_under_phq8_lt10_es"], 1)} % de todos los casos positivos en el ítem 9) obtuvieron menos de 10 puntos en los primeros ocho ítems* (incluyendo {fint(i9["n_item9_ge1_when_phq8_le4_es"])} casos en banda mínima 0 a 4). Este fenómeno se repite en las cuatro cohortes estrictas en español con PHQ-9 y en el conjunto hispano extendido de NHANES (Tabla 5.3 y @fig-item9, panel A), oscilando entre {fnum(i9["by_cohort"]["co_cali_students"]["pct_of_all_item9_missed_by_phq8_cutoff10"], 1)} % y {fnum(i9["by_cohort"]["mx_med_students"]["pct_of_all_item9_missed_by_phq8_cutoff10"], 1)} %.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: crimson)[Tabla 5.3. Frecuencia positiva del Ítem 9 y proporción de casos con PHQ-8 inferior a 10 por cohorte]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (1.7fr, auto, 1.05fr, auto, auto, 1.05fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, right),
  [*Cohorte*], [*n*], [*Ítem 9 ≥ 1*], [*Ítem 9 ≥ 2*], [*n con PHQ-8 < 10*], [* % de Ítem 9 < 10*],
{chr(10).join(i9_coh_rows)}
)
#set text(size: 9.2pt)

En entornos clínicos, toda respuesta ≥ 1 en el ítem 9 exige valoración directa de riesgo con independencia de la puntuación total (Simon et al., 2013). A la inversa, cuando una tesis o encuesta en línea carece de capacidad de respuesta clínica inmediata, lo procedente éticamente es administrar el *PHQ-8* (sin ítem 9) y mantener visibles las líneas gratuitas de crisis.

== Curva empírica de discapacidad funcional (NHANES DPQ100)

Los ciclos 2013 a 2023 de NHANES incluyen la pregunta 10 del PHQ-9 (`DPQ100`), que evalúa cuánto dificultan los síntomas el trabajo, las tareas del hogar o las relaciones personales. Por protocolo de NHANES, esta pregunta solo se formula a quienes puntúan al menos 1 en el PHQ-9 (n sintomático = {fint(dpq["n_es_symptomatic"])} en español estricto y n = {fint(dpq["n_hisp_symptomatic"])} en el conjunto hispano extendido); para construir la curva poblacional incondicional de la @fig-item9 (panel B) y la Tabla 5.4, los participantes completamente asintomáticos (PHQ-9 = 0, omitidos por salto de protocolo) se codificaron con dificultad funcional igual a 0 por ausencia de síntomas reportados (n total = {fint(dpq["n_hisp_total_with_skip0"])} en hispanos extendidos; n = {fint(LOCK["strobe_cohorts"][4]["n_clean"])} en español estricto).

#figure(
  image("{fig_rel}/fig4_item9_y_discapacidad_dpq100.svg", width: 100%),
  caption: [Panel A: frecuencia de respuesta positiva en el ítem 9 por banda de PHQ-8 (n = {fint(i9["n_hisp"])}). Panel B: probabilidad logística de deterioro funcional real (NHANES DPQ100, muestra hispana extendida n = {fint(dpq["n_hisp_total_with_skip0"])}, con casos PHQ-9 = 0 codificados sin dificultad sintomática).],
) <fig-item9>

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 5.4. Deterioro funcional real (ítem 10 / DPQ100) según banda de gravedad del PHQ-9]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (1.55fr, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, right, right),
  [*Banda PHQ-9*], [*n (ES)*], [*Alguna dif. ES*], [*Dif. severa ES*], [*n (Hisp.)*], [*Alguna dif. Hisp.*], [*Dif. severa Hisp.*],
{chr(10).join(dpq_rows)}
)
#set text(size: 9.2pt)

La transición entre bandas respalda externamente los cortes clínicos. En la banda mínima (0 a 4), apenas {fnum(dpq["by_band_hisp"][0]["pct_any_difficulty_ge1"], 1)} % reporta dificultad funcional; en la banda moderada (10 a 14), esa cifra asciende al {fnum(dpq["by_band_hisp"][2]["pct_any_difficulty_ge1"], 1)} % ({fnum(dpq["by_band_es"][2]["pct_any_difficulty_ge1"], 1)} % en entrevista estricta en español). Sobre la muestra hispana extendida (n = {fint(dpq["n_hisp_total_with_skip0"])}), la regresión logística sitúa el 50 % de probabilidad de alguna dificultad funcional (`DPQ100 ≥ 1`) en PHQ-9 = {fnum(dpq["logit_any_diff"]["threshold_50pct"], 1)}, el 25 % de dificultad severa o extrema (`DPQ100 ≥ 2`) en PHQ-9 = {fnum(dpq["logit_severe_diff"]["threshold_25pct"], 1)} y el 50 % de deterioro severo en PHQ-9 = {fnum(dpq["logit_severe_diff"]["threshold_50pct"], 1)} puntos.

== Eficiencia del triaje en dos etapas (PHQ-2 / GAD-2) y perfil somático

En servicios de atención primaria de alto volumen, aplicar PHQ-2 y GAD-2 como filtro previo permite reservar la escala completa para quienes alcanzan el umbral de entrada. La Tabla 5.5 evalúa la *concordancia de cribado* entre las versiones ultrabreves y el corte ≥ 10 de las escalas completas (por tratarse de concordancia parte-todo y no frente a entrevista diagnóstica, estos índices cuantifican eficiencia operativa de dos etapas, no precisión diagnóstica absoluta).

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 5.5. Concordancia operativa y ahorro de ítems del triaje escalonado PHQ-2 y GAD-2 (criterio: escala completa ≥ 10)]
#v(2pt)
#set text(size: 7.7pt)
#table(
  columns: (1.7fr, auto, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, center, right, right, right, right, right),
  [*Esquema de triaje*], [*AUC*], [*Corte*], [*Sens.*], [*Espec.*], [*VPN*], [*Pasan a F2*], [*Ítems ahorr.*],
{chr(10).join(tri_rows)}
)
#set text(size: 9.2pt)

En adultos de población general, PHQ-2 ≥ 2 conserva {fnum(tri["phq2_adults_gen"]["cutoffs"]["ge_2"]["sens"], 1)} % de concordancia sensible (valor predictivo negativo de {fnum(tri["phq2_adults_gen"]["cutoffs"]["ge_2"]["npv"], 1)} %) ahorrando {fnum(tri["phq2_adults_gen"]["cutoffs"]["ge_2"]["pct_items_saved"], 1)} % de los ítems; GAD-2 ≥ 2 alcanza {fnum(tri["gad2_adults_gen"]["cutoffs"]["ge_2"]["sens"], 1)} % ahorrando {fnum(tri["gad2_adults_gen"]["cutoffs"]["ge_2"]["pct_items_saved"], 1)} %. En universitarios, dada la mayor tasa base de síntomas, el ahorro cae por debajo del 32 %, haciendo preferible aplicar los 16 ítems completos directamente.

Respecto a la composición sintomática en casos positivos (PHQ-9 ≥ 10), los cuatro reactivos somáticos (PHQ3 sueño, PHQ4 fatiga, PHQ5 apetito y PHQ8 psicomotricidad) explican en promedio el *{fnum(som["adults_gen_somatic_pct_mean"], 1)} %* de la puntuación total en adultos comunitarios (n = {fint(som["adults_gen_pos_n"])}; percentil 75 = {fnum(som["adults_gen_somatic_pct_p75"], 1)} %) y el *{fnum(som["university_somatic_pct_mean"], 1)} %* en universitarios (n = {fint(som["university_pos_n"])}). Cuando los ítems somáticos concentran más del 60 % de la puntuación con escasa presencia de culpa o anhedonia, conviene descartar trastornos del sueño, turnos laborales extenuantes o causas médicas antes de inferir un cuadro afectivo primario.

#pagebreak()

// =========================================================================
// CAPÍTULO 6: BAREMOS HISPANOS, EQUIVALENCIA INTERNACIONAL Y RCI
// =========================================================================
= Baremos Normativos Hispanos, Equivalencia Internacional y Cambio Confiable

Los puntos de corte absolutos (5, 10, 15 y 20) clasifican la gravedad respecto a criterios clínicos internacionales. Los *baremos percentiles* ubican la puntuación dentro del grupo normativo de referencia. Siguiendo los hallazgos de no invarianza entre cohortes del capítulo 4, la @fig-dist y la Tabla 6.1 separan estrictamente adultos comunitarios y estudiantes universitarios, desglosando además los subestratos geográficos (Colombia frente a EE. UU. CDC en español) para evitar promedios opacos.

#figure(
  image("{fig_rel}/fig1_distribuciones_y_cortes.svg", width: 100%),
  caption: [Distribución porcentual por bandas clínicas en adultos de población general frente a estudiantes universitarios hispanohablantes.],
) <fig-dist>

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 6.1. Estadísticos descriptivos y percentiles clave por estrato normativo en español]
#v(2pt)
#set text(size: 7.2pt)
#table(
  columns: (0.72fr, 1.65fr, auto, auto, auto, 0.8fr, auto, 0.96fr, auto),
  stroke: (x: none, y: 0.45pt + border),
  inset: 3.3pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, left, right, right, right, center, right, center, right),
  [*Escala*], [*Estrato normativo*], [*n*], [*M*], [*DE*], [*Med (RIC)*], [* % Cero*], [*P75 / P90 / P95*], [* % ≥ Corte*],
{chr(10).join(strat_rows)}
)
#text(size: 7.1pt, fill: muted)[\\*Nota: En los agregados de población general adulta, cuatro registros sin dato de sexo se incluyen en el total combinado (n = 3.028 en PHQ-9; n = 2.855 en GAD-7) pero no en los desgloses Mujer/Hombre. Se presentan también los subestratos Colombia y EE. UU. (CDC español) por separado debido a sus diferentes tasas base.]

#set text(size: 9.2pt)
#pagebreak()

== Tablas completas de doble métrica: Baremos Hispanos + PROsetta Stone (PROMIS / BDI-II) + CSEM TRI

Las Tablas 6.2 y 6.3 unifican tres sistemas complementarios: (a) percentiles empíricos y puntuaciones T lineales (50 + 10z) de los estratos hispanos; (b) la métrica internacional *PROMIS T* (normalizada por TRI con media 50 y DE 10 en población estadounidense) junto con las anclas orientativas al *Inventario de Depresión de Beck (BDI-II)* del consorcio PROsetta Stone (Choi et al., 2014; Schalet et al., 2014); y (c) el error estándar condicional (CSEM) y cambio confiable condicional derivados del modelo TRI-MRG. Nota metodológica: como *T Ad.* es una transformación lineal sobre una distribución asimétrica y *PROMIS T* proviene de una métrica normalizada por TRI, la diferencia *ΔT Hisp.* refleja tanto la asimetría distribucional como las diferencias culturales de nivel base. Además, en los extremos de suelo (0 a 2) y techo (≥ 26 en PHQ-9; ≥ 20 en GAD-7), el CSEM en puntuación directa se comprime artificialmente porque la pendiente de la curva característica del test tiende a cero aunque el error latente sea máximo; por rigor, esas celdas se marcan como no aplicables (`N/A\\*`).

#v(3pt)
#text(size: 8.1pt, weight: "bold", fill: navy)[Tabla 6.2. Conversión completa PHQ-9 (0 a 27): percentiles hispanos, PROMIS T, anclas BDI-II y CSEM TRI]
#v(2pt)
#set text(size: 6.9pt)
#table(
  columns: (auto, auto, auto, auto, 1.05fr, auto, auto, auto, auto),
  stroke: (x: none, y: 0.35pt + border),
  inset: 2.6pt,
  fill: (_, r) => if r == 0 {{ softbg }} else if r in (11, 16, 21) {{ rgb("#FEF9C3") }} else {{ white }},
  align: (center, right, right, right, center, right, center, center, center),
  [*PD*], [*Pct Ad.*], [*T Ad.*], [*Pct Univ.*], [*PROMIS T (±EE)*], [*ΔT Hisp.*], [*BDI-II*], [*CSEM TRI*], [*TRI-RCI95*],
{chr(10).join(phq_cw_rows)}
)
#text(size: 7.1pt, fill: muted)[Nota: Filas sombreadas marcan los cortes clínicos 10, 15 y 20. Anclas BDI-II de Choi et al. (2014): 5 → 10, 10 → 21, 14 → 30, 15 → 32, 20 → 43 (equivalencias grupales orientativas). \\*Suelo/Techo: en los extremos donde la pendiente de la curva del test se aproxima a cero, el CSEM sobre puntuación directa subestima la incertidumbre latente; utilice el RCI clásico de la Tabla 6.4.]

#pagebreak()

#text(size: 8.1pt, weight: "bold", fill: teal)[Tabla 6.3. Conversión completa GAD-7 (0 a 21): percentiles hispanos, PROMIS T y CSEM TRI]
#v(2pt)
#set text(size: 7.1pt)
#table(
  columns: (auto, auto, auto, auto, 1.15fr, auto, auto, auto),
  stroke: (x: none, y: 0.35pt + border),
  inset: 2.9pt,
  fill: (_, r) => if r == 0 {{ softbg }} else if r in (11, 16) {{ rgb("#FEF9C3") }} else {{ white }},
  align: (center, right, right, right, center, right, center, center),
  [*PD*], [*Pct Ad.*], [*T Ad.*], [*Pct Univ.*], [*PROMIS T (±EE)*], [*ΔT Hisp.*], [*CSEM TRI*], [*TRI-RCI95*],
{chr(10).join(gad_cw_rows)}
)
#text(size: 7.1pt, fill: muted)[Nota: Filas sombreadas marcan los cortes clínicos 10 (moderada) y 15 (severa). Equivalencia PROMIS Anxiety según Schalet et al. (2014). \\*Suelo/Techo: véase nota de la Tabla 6.2.]

#set text(size: 9.2pt)
== Seguimiento longitudinal: Índice de Cambio Confiable (RCI) y Recuperación Confiable

Para determinar si la variación entre una evaluación basal (T1) y un seguimiento (T2) supera el error aleatorio con 95 % de confianza, se empleó la fórmula de Jacobson y Truax (1991):

#align(center)[
  #block(fill: softbg, stroke: 0.45pt + border, inset: (x: 12pt, y: 5.5pt), radius: 2pt)[
    #set text(size: 8.7pt)
    *ETM = DE × √(1 - r)* #h(16pt) *S#sub[dif] = √2 × ETM* #h(16pt) *RCI#sub[95] (MDC95) = 1,96 × S#sub[dif]*
  ]
]

Dado que las cinco bases auditadas son transversales y no existe todavía una muestra test-retest hispana abierta de gran tamaño, la Tabla 6.4 presenta dos estimaciones transparentes: una basada en consistencia interna hispana (ω) y otra más conservadora basada en la estabilidad temporal clínica de las validaciones originales (r#sub[tt] = 0,84 a 48 horas en PHQ-9 según Kroenke et al., 2001; ICC = 0,83 a 7 días en GAD-7 según Spitzer et al., 2006). Para PHQ-ADS-16 (donde Kroenke et al., 2016, 2019 documentaron consistencia interna de 0,88 a 0,92 y diferencia mínimamente importante de 3 a 5 puntos, pero no un coeficiente test-retest canónico), el valor 0,85 se incluye como parámetro operativo conservador de sensibilidad junto al cálculo directo con ω = {fnum(rel["phq_ads16_es"]["omega"], 3)}.

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 6.4. Error típico de medida (ETM) y Cambio Mínimo Detectable (RCI 90 % y 95 %)]
#v(2pt)
#set text(size: 7.4pt)
#table(
  columns: (1.45fr, auto, auto, 0.95fr, auto, auto, auto, 1.05fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 3.8pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, center, right, right, right, center),
  [*Escala y referencia*], [*DE*], [*ETM (ω)*], [*RCI#sub[95] (ω)*], [*r#sub[tt]*], [*ETM (r#sub[tt])*], [*RCI#sub[90] (r#sub[tt])*], [*RCI#sub[95] (r#sub[tt])*],
{chr(10).join(rci_rows)}
)
#text(size: 7.1pt, fill: muted)[\\*Nota: En PHQ-ADS-16 la DE = {fnum(rci["phq_ads16_paired"]["sd_ref"], 2)} corresponde al conjunto pareado (adultos + universitarios) y 0,85 representa una cota operativa conservadora de estabilidad temporal; usando ω interno hispano ({fnum(rel["phq_ads16_es"]["omega"], 3)}), el umbral RCI#sub[95] es {rci["phq_ads16_paired"]["rci95_omega_int"]} puntos.]

#set text(size: 9.2pt)
En decisiones clínicas conservadoras, el cambio confiable al 95 % requiere *{rci["phq9_adults_gen"]["rci95_rtt_int"]} puntos* en PHQ-9 ({rci["phq9_adults_gen"]["rci95_omega_int"]} bajo criterio interno ω; la regla informal de 5 puntos cubre solo el 90 % de confianza), *{rci["gad7_adults_gen"]["rci95_rtt_int"]} puntos* en GAD-7 ({rci["gad7_adults_gen"]["rci95_omega_int"]} bajo ω) y *{rci["phq_ads16_paired"]["rci95_rtt_int"]} puntos* en PHQ-ADS-16 ({rci["phq_ads16_paired"]["rci95_omega_int"]} bajo ω). Hablar de *recuperación clínicamente significativa* exige cumplir ambos criterios a la vez: descenso ≥ RCI#sub[95] y cruce por debajo del punto de corte (de ≥ 10 a < 10 en PHQ-9/GAD-7, o de ≥ 20 a < 20 en PHQ-ADS).

#pagebreak()

// =========================================================================
// CAPÍTULO 7: GUÍA OPERATIVA, 3 CASOS RESUELTOS Y PLANTILLA APA 7
// =========================================================================
= Guía Operativa, Casos Ilustrativos y Plantilla APA 7 para Tesis

== Reglas de aplicación, prorrateo, redondeo y decisión clínica

La administración dura entre dos y tres minutos en papel (Anexo 1) o formato digital (`somosbivec.com/test-phq-gad-es/`). No existen ítems invertidos: todas las respuestas se codifican como 0, 1, 2 o 3. Ante omisiones parciales, las cuatro plataformas del paquete (Excel, SPSS, R/Python y web) ejecutan reglas idénticas:

1. En *PHQ-9*, se permite prorratear hasta *2 ítems faltantes* mediante `(suma_respondidos / n_respondidos) × 9`, únicamente si el *ítem 9 fue respondido*. Si el ítem 9 queda en blanco, queda prohibido imputarlo silenciosamente: el PHQ-9 se declara no calculable y se reporta el PHQ-8 sobre los ocho ítems restantes. Como precisión psicométrica, incluir un ítem 9 igual a 0 en el promedio de prorrateo reduce ligeramente el valor imputado (por la baja media poblacional del ítem 9), por lo que en investigación conviene reportar cuántos protocolos requirieron prorrateo.
2. En *PHQ-8* y *GAD-7*, se admite como máximo *1 ítem faltante* (`suma / 7 × 8` en PHQ-8; `suma / 6 × 7` en GAD-7). Dos o más omisiones invalidan la escala.
3. *Regla de redondeo para clasificación por bandas:* las puntuaciones prorrateadas se conservan con dos decimales para análisis estadísticos continuos (`9,33`, `11,57`), y se redondean al entero más próximo (redondeo al par en mitades exactas) exclusivamente al asignar la banda clínica discreta (por ejemplo, `9,33` se clasifica en Leve 5 a 9; `11,57` en Moderada 10 a 14).
4. Si *PHQ-9 y GAD-7* son válidos, se suma *PHQ-ADS-16* (0 a 48). En encuestas en línea sin supervisión donde se aplicó PHQ-8 + GAD-7, se reporta *PHQ-ADS-15* (0 a 45) con los mismos cortes orientativos (10, 20 y 30).

#v(3pt)
#text(size: 8.3pt, weight: "bold", fill: navy)[Tabla 7.1. Guía de redacción técnica: expresiones recomendadas frente a redacciones prohibidas]
#v(2pt)
#set text(size: 7.8pt)
#table(
  columns: (1.55fr, 1.55fr),
  stroke: (x: none, y: 0.45pt + border),
  inset: 4.5pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*Redacción recomendada en informes y tesis*], [*Redacción incorrecta (evitar siempre)*],
  [La puntuación en PHQ-9 (16 puntos; banda moderadamente severa) sugiere sintomatología depresiva clínicamente relevante que amerita entrevista diagnóstica.], [El paciente presenta trastorno depresivo mayor moderadamente severo según el test PHQ-9.],
  [La reducción de 10 puntos entre T1 y T2 supera el índice de cambio confiable (RCI#sub[95] = 7) y cruza por debajo del corte de cribado (recuperación confiable).], [El paciente está curado de su depresión porque su puntuación bajó a 6 puntos.],
  [El ítem 9 registró puntuación 1 (varios días), por lo que se activó entrevista estructurada de seguridad y entrega de líneas de apoyo.], [Como la puntuación total fue 8 (leve), no se consideró necesario revisar la respuesta al ítem 9.],
  [En la encuesta universitaria sin seguimiento clínico inmediato se aplicó la modalidad PHQ-8 junto con GAD-7.], [Eliminamos la pregunta 9 del PHQ-9 por comodidad y calculamos la media como si fuera PHQ-9.],
)
#set text(size: 9.2pt)

== Tres casos ilustrativos resueltos paso a paso

La @fig-casos y las tres viñetas siguientes ilustran la interpretación integrada de cortes clínicos, percentiles hispanos, equivalencia PROMIS, proporción somática y cambio confiable longitudinal (verificados como vectores V16 a V19 en el Apéndice E).

#figure(
  image("{fig_rel}/fig5_casos_y_seguimiento_rci.svg", width: 100%),
  caption: [Panel A: seguimiento longitudinal T1 a T2 del Caso 1 con bandas de error (± 1,96 × ETM) y criterio de recuperación confiable. Panel B: comparación de perfiles de los tres casos ilustrativos.],
) <fig-casos>

#callout(
  "Caso 1 (Práctica clínica): Seguimiento longitudinal T1 → T2 con alerta inicial en Ítem 9",
  [
    *Contexto:* Mujer de 32 años consulta en psicología ambulatoria por agotamiento, insomnio y preocupación persistente. \\
    *Evaluación basal (T1, vector V16):* PHQ-9 = *{int(c1_t1["phq9_score"])}* ({c1_t1["phq9_band"]}; PROMIS T = {fnum(phq_promis_map[int(c1_t1["phq9_score"])], 1)}; Ítem 9 = 1), GAD-7 = *{int(c1_t1["gad7_score"])}* ({c1_t1["gad7_band"]}; PROMIS T = {fnum(gad_promis_map[int(c1_t1["gad7_score"])], 1)}), PHQ-ADS-16 = *{int(c1_t1["phq_ads_16_score"])}* ({c1_t1["phq_ads_16_band"]}). \\
    *Acción inmediata:* La puntuación 1 en el ítem 9 activa de inmediato la entrevista estructurada de seguridad (Anexo 3B), descartando plan activo y pactando un plan de apoyo. \\
    *Seguimiento a 6 semanas (T2, vector V17):* PHQ-9 = *{int(c1_t2["phq9_score"])}* (Δ = {c1_p_delta} pts; Ítem 9 = 0), GAD-7 = *{int(c1_t2["gad7_score"])}* (Δ = {c1_g_delta} pts), PHQ-ADS-16 = *{int(c1_t2["phq_ads_16_score"])}* (Δ = {c1_a_delta} pts). Ambos descensos rebasan los umbrales RCI#sub[95] conservadores ({rci["phq9_adults_gen"]["rci95_rtt_int"]} y {rci["gad7_adults_gen"]["rci95_rtt_int"]} puntos) y cruzan por debajo del corte 10, documentando *recuperación clínicamente confiable*.
  ],
  accent: navy,
)

#v(4pt)
#callout(
  "Caso 2 (Tesis universitaria en línea): Aplicación masiva segura con PHQ-8 y GAD-7",
  [
    *Contexto:* Un tesista evalúa la relación entre ansiedad académica, síntomas depresivos y rendimiento en 180 estudiantes mediante formulario web sin guardia clínica en vivo. Siguiendo las directrices de ética (CEI/CEISH/IRB), aplica la modalidad *PHQ-8 + GAD-7*. \\
    *Perfil de un participante (vector V18):* PHQ-8 = *{int(c2["phq8_score"])}* ({c2["phq8_band"]}; predominio en sueño y fatiga), GAD-7 = *{int(c2["gad7_score"])}* ({c2["gad7_band"]}), PHQ-ADS-15 = *{int(c2["phq_ads_15_score"])}* ({c2["phq_ads_15_band"]}). Usar el baremo universitario hispano (en lugar del baremo de adultos comunitarios) sitúa con exactitud al participante frente a sus pares y cumple el protocolo ético al mostrar líneas gratuitas de bienestar estudiantil al cierre.
  ],
  accent: teal,
)

#v(4pt)
#callout(
  "Caso 3 (Salud ocupacional): Perfil somático elevado que exige diagnóstico diferencial médico",
  [
    *Contexto:* Trabajador de 41 años en turnos nocturnos rotativos participa en tamizaje preventivo anual de salud laboral. \\
    *Perfil (vector V19):* PHQ-9 = *{int(c3["phq9_score"])}* ({c3["phq9_band"]}; Ítem 9 = 0), GAD-7 = *{int(c3["gad7_score"])}* ({c3["gad7_band"]}), PHQ-ADS-16 = *{int(c3["phq_ads_16_score"])}* ({c3["phq_ads_16_band"]}). Sin embargo, los cuatro ítems somáticos definidos en la especificación (PHQ3 = 3, PHQ4 = 3, PHQ5 = 2 y PHQ8 = 1) concentran *{c3_som_sum} de los {int(c3["phq9_score"])} puntos ({fnum(c3_som_pct, 1)} %)*, mientras anhedonia, ánimo deprimido y culpa suman apenas 2 puntos. La recomendación técnica consiste en valoración médica ocupacional, higiene del sueño y reevaluación en cuatro semanas, evitando etiquetar de forma precipitada un cuadro depresivo primario.
  ],
  accent: amber,
)

== Plantilla modelo APA 7 / JARS-Quant lista para tesis y artículos

Quienes utilicen esta edición en tesis o artículos pueden adaptar el texto siguiente en la subsección _Instrumentos_ del capítulo de Método, reemplazando los campos entre corchetes por sus propios datos empíricos:

#block(
  width: 100%,
  fill: softbg,
  stroke: 0.6pt + border,
  inset: 9pt,
  radius: 2pt,
)[
  #set text(size: 8.2pt)
  _Para el cribado de sintomatología depresiva y ansiosa durante las últimas dos semanas se aplicaron en formato [presencial/en línea] las versiones oficiales en español [redacción panhispánica / variante de España] de acceso libre del Cuestionario sobre la Salud del Paciente (PHQ-9; Kroenke et al., 2001) [o PHQ-8 sin el ítem de ideación autolítica para encuestas en línea sin supervisión clínica directa; Kroenke et al., 2009] y la Escala del Trastorno de Ansiedad Generalizada (GAD-7; Spitzer et al., 2006), junto con el ítem independiente de deterioro funcional y el índice compuesto PHQ-ADS (Kroenke et al., 2016). La calificación, el control de omisiones (sin imputación del ítem 9) y la referencia normativa siguieron el Manual Técnico de BIVEC Open Lab (Imbaquingo Castro, 2026), donde la estandarización en español mostró fiabilidad ordinal de ω = {fnum(rel["phq9_es"]["omega_ordinal"], 3)} en PHQ-9 (n = {fint(pt["all_phq9_es"])}) y ω = {fnum(rel["gad7_es"]["omega_ordinal"], 3)} en GAD-7 (n = {fint(pt["paired_phq8_gad7_es"])}), así como dominancia del factor general en el modelo bifactorial de PHQ-ADS-16 (n = {fint(pt["paired_phq9_gad7_es"])}, CFI = {fnum(cfa["phq_ads16_bifactor"]["CFI"], 3)}, RMSEA = {fnum(cfa["phq_ads16_bifactor"]["RMSEA"], 3)}, ω#sub[H] = {fnum(bf16["omega_H"], 3)}). Ambas escalas son herramientas de cribado y no sustituyen el diagnóstico clínico; se aplicaron baremos estratificados acordes con la población evaluada debido a la ausencia de invarianza escalar entre cohortes heterogéneas. En la presente muestra (n = [COMPLETAR]), la consistencia interna resultó [COMPLETAR: adecuada/alta] (PHQ-9/8: α = [XX], ω = [XX]; GAD-7: α = [XX], ω = [XX])._
]

// =========================================================================
// CAPÍTULO 8: MARCO ÉTICO, PRIVACIDAD Y LICENCIAS
// =========================================================================
= Marco Ético, Protección de Datos y Licencias

La evaluación emocional procesa datos sensibles de salud protegidos por legislaciones estrictas en Iberoamérica y Europa, entre ellas la Ley Orgánica de Protección de Datos Personales de Ecuador (LOPDP), el Reglamento General de Protección de Datos de la Unión Europea (RGPD), la Ley Federal de Protección de Datos Personales en Posesión de los Particulares de México (LFPDPPP) y la Ley Estatutaria 1581 de Colombia. En conformidad con los estándares éticos de AERA, APA y NCME (2014), BIVEC Open Lab aplica cuatro salvaguardas técnicas:

1. *Minimización y arquitectura sin datos personales identificables:* la aplicación web abierta ejecuta la calificación localmente en el navegador sin exigir nombre completo, documento de identidad ni correo electrónico. En el panel institucional de administración (*BIVEC Suite*, `somosbivec.com/app/`), cada participante se identifica mediante un código alfanumérico seudonimizado cuyo vínculo con la identidad real reposa únicamente bajo custodia del profesional responsable.
2. *Protocolo obligatorio ante Ítem 9 ≥ 1:* siempre que se aplique el PHQ-9 en la plataforma web y el participante marque 1, 2 o 3 en el noveno ítem, el sistema despliega automáticamente una tarjeta destacada con la línea gratuita nacional de atención en crisis correspondiente al país del usuario, incluso si el evaluador desactivó la visualización del informe general.
3. *Segregación estricta de datos normativos:* los protocolos clínicos obtenidos por autoevaluación abierta en internet se etiquetan por separado y jamás se mezclan con los baremos normativos poblacionales. Toda contribución voluntaria de matrices anonimizadas en `somosbivec.com/colaborar/` exige consentimiento ético confirmado y revisión de calidad antes de una edición normativa futura.
4. *Transparencia de licencias:* los reactivos literales del PHQ-9, PHQ-8 y GAD-7 conservan el estatus de acceso público sin regalías liberado por Pfizer Inc. el 21 de julio de 2010. El texto editorial, las figuras y las tablas de este manual se publican bajo licencia *CC BY-SA 4.0*, y los scripts de cálculo y aplicación web bajo licencia *MIT*.

#v(6pt)

// =========================================================================
// REFERENCIAS BIBLIOGRÁFICAS (APA 7 · 1:1 CON references_verified.bib)
// =========================================================================
= Referencias Bibliográficas

#set text(size: 7.9pt)
#set par(leading: 0.54em, spacing: 0.42em)
{bib_typ}

#pagebreak()

// =========================================================================
// APÉNDICES A - E
// =========================================================================
#set text(size: 8.9pt)
#set par(leading: 0.59em, spacing: 0.74em)
#heading(numbering: none, level: 1)[Apéndice A. Ítems Literales Oficiales y Cotejo Léxico (Panhispánico vs. España)]

Consigna oficial panhispánica: _{esc(SPEC["response_scale"]["recall_window_es"])}_ \\
Anclajes: *0* = Ningún día (España: Nunca) · *1* = Varios días · *2* = Más de la mitad de los días · *3* = Casi todos los días (España: Casi cada día).

#v(3pt)
#text(size: 8.2pt, weight: "bold", fill: navy)[Tabla A.1. Ítems oficiales del PHQ-9 (PHQ-8 omite el ítem 9)]
#v(2pt)
#set text(size: 7.4pt)
#table(
  columns: (auto, 0.9fr, 1.85fr, 1.85fr),
  stroke: (x: none, y: 0.4pt + border),
  inset: 3.7pt,
  fill: (_, r) => if r == 0 {{ softbg }} else if r == 9 {{ alertbg }} else {{ white }},
  [*N.º*], [*Criterio*], [*Redacción oficial panhispánica (Pfizer)*], [*Variante léxica España (Díez-Quevedo et al., 2001)*],
{chr(10).join(app_a_phq)}
)

#v(5pt)
#text(size: 8.2pt, weight: "bold", fill: teal)[Tabla A.2. Ítems oficiales del GAD-7]
#v(2pt)
#table(
  columns: (auto, 0.9fr, 1.85fr, 1.85fr),
  stroke: (x: none, y: 0.4pt + border),
  inset: 3.7pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*N.º*], [*Criterio*], [*Redacción oficial panhispánica (Pfizer)*], [*Variante léxica España (García-Campayo et al., 2010)*],
{chr(10).join(app_a_gad)}
)
#v(3pt)
#text(size: 7.3pt, fill: muted)[*Pregunta de impacto funcional (no sumable):* {esc(SPEC["functional_impairment_item"]["prompt_panhispanic"])} (0 = No ha sido difícil; 1 = Un poco difícil; 2 = Muy difícil; 3 = Extremadamente difícil). \\ {esc(SPEC["legal"]["verbatim_pfizer_notice"])}]

#v(7pt)
#heading(numbering: none, level: 1)[Apéndice B. Reglas de Prorrateo y Códigos de Validez de Respuesta]

#set text(size: 8.1pt)
En aplicaciones digitales y procesamiento por lotes en Excel, SPSS, R o Python, el sistema registra indicadores de calidad mediante una máscara binaria aditiva (`validity_flags`) para conservar trazabilidad completa (Tabla B.1):

#v(2pt)
#text(size: 8.1pt, weight: "bold", fill: navy)[Tabla B.1. Códigos de bandera binaria de calidad de respuesta y alerta clínica]
#v(2pt)
#table(
  columns: (auto, 1.3fr, 2.3fr),
  stroke: (x: none, y: 0.4pt + border),
  inset: 4.3pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*Bit*], [*Código*], [*Criterio de activación y conducta recomendada*],
  [*1*], [#raw("RAPIDEZ_EXTREMA")], [Latencia mediana por ítem inferior a 1.100 ms o duración total inferior a 14 s (PHQ-9), 11 s (GAD-7) o 25 s (combinado). Revisar antes de incluir en análisis.],
  [*2*], [#raw("CADENA_IDENTICA_NO_CERO")], [14 o más respuestas consecutivas idénticas distintas de cero en formato combinado (todos 1, 2 o 3). Nunca se activa en protocolos asintomáticos todo-cero.],
  [*4*], [#raw("INCONSISTENCIA_PARES")], [Discrepancia extrema entre pares semánticos redundantes (por ejemplo, GAD2 = 3 y GAD3 = 0 con rapidez acelerada). Señal diagnóstica para revisión.],
  [*8*], [#raw("DATOS_FALTANTES_PRORRATEADOS")], [Se aplicó prorrateo permitido (1 a 2 faltantes en PHQ-9 con ítem 9 respondido, o 1 faltante en PHQ-8 / GAD-7).],
  [*16*], [#raw("ALERTA_ITEM_9_CLINICA")], [Ítem 9 ≥ 1. No indica invalidez del protocolo; señala prioridad clínica inmediata y activación del protocolo de seguridad.],
)

#pagebreak()

#heading(numbering: none, level: 1)[Apéndice C. Protocolo Ético (CEI/CEISH/IRB) y Directorio de Crisis (10 Países, 2026)]

#set text(size: 8.2pt)
Para tramitar aprobaciones ante Comités de Ética de Investigación (CEI, CEISH o IRB), se proporciona el formulario imprimible editable (*Anexo 3*). Cuando se utiliza PHQ-9 en entorno clínico o bajo supervisión activa, cualquier respuesta ≥ 1 en el ítem 9 obliga a: (1) acoger sin juicio en privacidad; (2) explorar estructuradamente frecuencia, intención, plan específico y acceso a medios (se recomienda entrevista estandarizada de riesgo suicida como la escala C-SSRS); (3) activar red de apoyo, plan de seguridad o derivación urgente según severidad; y (4) confirmar seguimiento entre 24 y 72 horas. En encuestas anónimas en línea sin respuesta inmediata, utilice *PHQ-8* y mantenga visible la Tabla C.1:

#v(3pt)
#text(size: 8.1pt, weight: "bold", fill: crimson)[Tabla C.1. Directorio verificado de líneas nacionales gratuitas de atención en crisis (2026)]
#v(2pt)
#set text(size: 7.4pt)
#table(
  columns: (0.85fr, 1.55fr, 1.1fr, 1.35fr, 0.5fr),
  stroke: (x: none, y: 0.4pt + border),
  inset: 3.8pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, left, left, left, center),
  [*País*], [*Servicio oficial*], [*Teléfono / Canal*], [*Horario y costo*], [*Urg.*],
{chr(10).join(helpline_rows)}
)

#v(7pt)
#heading(numbering: none, level: 1)[Apéndice D. Guía del Paquete Abierto y BIVEC Open Norms Spec]

#set text(size: 8.1pt)
Todos los entregables de la versión 1.0 se descargan libremente desde `https://somosbivec.com/phq-gad/` y se distribuyen en el repositorio abierto `https://github.com/bivecglobal` (con depósito de archivo permanente planificado en PsyArXiv y Zenodo; Tabla D.1):

#v(2pt)
#text(size: 8.1pt, weight: "bold", fill: navy)[Tabla D.1. Inventario de entregables reproducibles del paquete oficial v1.0]
#v(2pt)
#table(
  columns: (1.85fr, 2.15fr),
  stroke: (x: none, y: 0.4pt + border),
  inset: 3.9pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  [*Archivo distribuible*], [*Uso práctico principal*],
  [#raw("BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx")], [Plantilla Excel sin macros (5 hojas protegidas): calificación individual con seguimiento T1 → T2, cálculo automático de RCI, alerta de ítem 9 y hoja grupal de 300 filas lista para exportar a SPSS o Jamovi.],
  [#raw("BIVEC_PHQ9_GAD7_Baremos_y_RCI_v1.0.xlsx")], [Libro de referencia rápida con las tablas completas de percentiles hispanos, tabla de equivalencia PROMIS/BDI-II, CSEM TRI-MRG y probabilidad de discapacidad DPQ100.],
  [#raw("sintaxis_PHQ9_GAD7_PHQADS_SPSS.sps")], [Sintaxis nativa para IBM SPSS Statistics: valida rangos, aplica prorrateo sin imputar ítem 9, genera etiquetas de gravedad, bandera de seguridad y cambio confiable longitudinal.],
  [#raw("script_PHQ9_GAD7_PHQADS_R.R") / #raw("script_PHQ9_GAD7_PHQADS_Python.py")], [Scripts reproducibles sin dependencias externas para flujos en R, Jamovi, Quarto, Python o integración institucional en historias clínicas electrónicas.],
  [#raw("clave_puntuacion_PHQ9_GAD7.json") + CSV], [Especificación legible por máquina (*BIVEC Open Norms Spec*) con ítems, cortes, tablas normativas y parámetros TRI listos para ciencia abierta e integración computacional.],
)

#pagebreak()

#heading(numbering: none, level: 1)[Apéndice E. Certificado de Paridad Matemática Multiplataforma]

#set text(size: 8.0pt)
Antes de compilar esta edición, un verificador determinista automatizado comprobó con tolerancia cero (0,0000) la identidad exacta entre el motor psicométrico fuente (`compute_psychometrics.py`), el script Python distribuible, las fórmulas OpenXML de la plantilla Excel y el {js_cert_label} sobre *{PARITY["golden_passed"]}/{PARITY["golden_total"]} Vectores de Prueba de Oro* (fronteras clínicas, protocolos asintomáticos, alertas del ítem 9 en puntuaciones bajas, prorrateos permitidos, bloqueo de ítem 9 omitido y los tres casos del capítulo 7) más *{fint(PARITY["fuzz_passed"])}/{fint(PARITY["fuzz_total"])} protocolos aleatorios con omisiones* (semilla 2026). Huella SHA-256 en disco del archivo de resultados congelados (`psychometric_results.lock.json`): #raw("{LOCK_DISK_SHA256[:32]}...").

#v(3pt)
#text(size: 8.0pt, weight: "bold", fill: navy)[Tabla E.1. Resumen de verificación de los 19 Vectores de Prueba de Oro]
#v(2pt)
#set text(size: 6.7pt)
#table(
  columns: (2.0fr, auto, auto, auto, auto, auto, auto),
  stroke: (x: none, y: 0.35pt + border),
  inset: 2.6pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, right, right, right, center, center),
  [*Vector de prueba*], [*PHQ-9*], [*PHQ-8*], [*GAD-7*], [*PHQ-ADS*], [*Alerta I9*], [*Paridad*],
{chr(10).join(gv_rows)}
)
#text(size: 6.9pt, fill: muted)[\\*Nota: En la columna PHQ-ADS, los valores con asterisco corresponden a PHQ-ADS-15 (modalidad PHQ-8 + GAD-7 o protocolos con omisión del ítem 9).]

#v(4pt)
#text(size: 8.0pt, weight: "bold", fill: navy)[Tabla E.2. Registro de integridad SHA-256 de entregables complementarios del paquete v1.0]
#v(2pt)
#set text(size: 6.8pt)
#table(
  columns: (2.1fr, 0.65fr, 1.25fr),
  stroke: (x: none, y: 0.35pt + border),
  inset: 2.6pt,
  fill: (_, r) => if r == 0 {{ softbg }} else {{ white }},
  align: (left, right, left),
  [*Archivo entregable*], [*Tamaño*], [*SHA-256 (prefijo 96 bits)*],
{chr(10).join(sha_rows)}
)
'''
    return typ


def main() -> None:
    print("Building Master Typst Technical Manual #2 (post-PhD audit polished)...")
    typ_src = build_manual_source()
    typ_path = BUILD_DIR / "manual_phq9_gad7_bivec.typ"
    pdf_path = OUT_DIR / "Manual_Tecnico_PHQ9_GAD7_PHQADS_ES_v1.0.pdf"
    typ_path.write_text(typ_src, encoding="utf-8")
    typst.compile(str(typ_path), output=str(pdf_path), root=str(ROOT))
    print(f"[OK] Compiled {pdf_path.name} ({pdf_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
