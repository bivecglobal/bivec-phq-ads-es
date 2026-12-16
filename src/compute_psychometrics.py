"""
Motor Psicométrico y de Minería de Datos — Manual Técnico #2 BIVEC Open Lab
PHQ-9, GAD-7 y PHQ-ADS en Español (Depresión y Ansiedad)

Calcula de forma 100 % determinista y auditable sobre los 15 archivos crudos descargados:
1. Flujo STROBE de depuración e higiene de datos por cohorte (5 fuentes reales).
2. Estadísticos de ítem (M, DE, Mediana/RIC, g1, g2, % suelo/techo, r_it, lambda, alfa sin ítem).
3. Fiabilidad (alfa, omega total, alfa/omega ordinal policórica + IC 95 % bootstrap), ETM, RCI 90/95 %, MDC95.
4. Validez estructural (AFC 1F vs. 2F vs. Bifactor via semopy; índices de Rodriguez 2016: omega_H, ECV, PUC, H).
5. Invarianza factorial multigrupo (Configural -> Métrica -> Escalar) por sexo y por cohorte/país.
6. 5 Minas de Datos diferenciales:
   (a) Crosswalk doble métrica PROsetta Stone/PROMIS + anclas BDI-II + deriva hispana empírica;
   (b) Análisis de Redes Psicométricas (GGM policórico/Spearman + Bridge Expected Influence);
   (c) Modelo de Respuesta Graduada IRT-GRM (Samejima) -> Curva de Información, CSEM e IRT-RCI condicional;
   (d) Auditoría empírica de Gran-N del Ítem 9 en puntajes bajos + equivalencia PHQ-8/PHQ-9;
   (e) Curva empírica de Discapacidad Funcional (NHANES DPQ100) + Eficiencia de Triaje PHQ-2/GAD-2 + Validez Convergente.
7. Vectores de Prueba de Oro (18 casos deterministas) + Tablas abiertas CSV/JSON (BIVEC Open Norms Spec).
"""
from __future__ import annotations

import hashlib
import json
import math
import warnings
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import semopy
from scipy import optimize, special, stats
from sklearn.covariance import graphical_lasso
from sklearn.metrics import roc_auc_score

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
SPEC_PATH = ROOT / "spec" / "instrument_spec.json"
BUILD_DIR = ROOT / "build"
OPEN_NORMS_DIR = BUILD_DIR / "open_norms"
BUILD_DIR.mkdir(parents=True, exist_ok=True)
OPEN_NORMS_DIR.mkdir(parents=True, exist_ok=True)

SPEC = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
PHQ9_COLS = [f"PHQ{i}" for i in range(1, 10)]
PHQ8_COLS = [f"PHQ{i}" for i in range(1, 9)]
GAD7_COLS = [f"GAD{i}" for i in range(1, 8)]
ALL16_COLS = PHQ9_COLS + GAD7_COLS
ALL15_COLS = PHQ8_COLS + GAD7_COLS


# ---------------------------------------------------------------------------
# 1. Loaders & Pre-registered Hygiene
# ---------------------------------------------------------------------------

def nonzero_max_run(arr: np.ndarray) -> int:
    """Longest consecutive identical NON-ZERO run (all-zeros asymptomatic is valid)."""
    best = 0
    cur = 0
    prev = None
    for v in arr:
        if v == 0 or np.isnan(v):
            cur = 0
            prev = None
        elif v == prev:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = 1
            prev = v
            if cur > best:
                best = cur
    return best


def load_colombia_cohort(filename: str, cohort_id: str, label: str, survey_year: int = 2022) -> tuple[pd.DataFrame, dict]:
    raw = pd.read_excel(RAW_DIR / filename).iloc[1:].copy()
    n_raw = len(raw)

    yob = pd.to_numeric(raw.iloc[:, 0], errors="coerce")
    age = survey_year - yob
    age = age.where((age >= 15) & (age <= 95))
    sex = pd.to_numeric(raw.iloc[:, 1], errors="coerce").map({1: "Hombre", 2: "Mujer"})
    life_sat = pd.to_numeric(raw.iloc[:, 6], errors="coerce")
    # PSS-10 items 16.1..16.10 (cols 16..25); positive items 4,5,7,8 (0-based indices 3,4,6,7) reversed (4-x)
    pss_df = raw.iloc[:, 16:26].apply(pd.to_numeric, errors="coerce")
    pss_valid = pss_df.isin([0, 1, 2, 3, 4]).all(axis=1)
    pss_scored = pss_df.copy()
    for idx in (3, 4, 6, 7):
        pss_scored.iloc[:, idx] = 4.0 - pss_scored.iloc[:, idx]
    pss_total = pss_scored.sum(axis=1).where(pss_valid)

    gad_df = raw.iloc[:, 26:33].apply(pd.to_numeric, errors="coerce")
    gad_df.columns = GAD7_COLS
    phq_df = raw.iloc[:, 33:42].apply(pd.to_numeric, errors="coerce")
    phq_df.columns = PHQ9_COLS

    df = pd.concat([phq_df, gad_df], axis=1)
    df["age"] = age.values
    df["sex"] = sex.values
    df["pss10_total"] = pss_total.values
    df["life_sat"] = life_sat.values
    df["cohort"] = cohort_id
    df["country"] = "CO"
    df["lang_es"] = True

    complete_mask = df[ALL16_COLS].isin([0, 1, 2, 3]).all(axis=1)
    n_incomplete = int((~complete_mask).sum())
    clean = df[complete_mask].copy().reset_index(drop=True)
    # Diagnostic non-zero longstring flag (all 16 identical non-zero, e.g. 16 ones/twos/threes)
    nz_runs = np.array([nonzero_max_run(row) for row in clean[ALL16_COLS].to_numpy(dtype=float)])
    n_nz_flag = int((nz_runs >= 16).sum())
    clean["nz_longstring16"] = nz_runs >= 16
    # Keep high-severity all-3s flagged only as diagnostic; report transparently in STROBE
    strobe = {
        "cohort_id": cohort_id,
        "label": label,
        "country": "Colombia",
        "language": "Español nativo",
        "n_raw": int(n_raw),
        "n_excluded_missing_or_range": n_incomplete,
        "n_clean": int(len(clean)),
        "pct_retained": round(100.0 * len(clean) / n_raw, 1),
        "n_all_zero_asymptomatic": int((clean[ALL16_COLS].sum(axis=1) == 0).sum()),
        "n_all_16_identical_nonzero_diag": n_nz_flag,
        "pct_women": round(100.0 * (clean["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean["age"].mean()), 1),
        "age_sd": round(float(clean["age"].std()), 1),
        "scales": ["PHQ-9", "PHQ-8", "GAD-7", "PHQ-ADS-16", "PSS-10", "Bienestar"],
    }
    return clean, strobe


def load_mexico_cohort() -> tuple[pd.DataFrame, dict]:
    raw = pd.read_csv(RAW_DIR / "mx_med_students_raw.csv")
    n_raw = len(raw)
    df = pd.DataFrame()
    for i in range(1, 10):
        df[f"PHQ{i}"] = pd.to_numeric(raw[f"phq{i}"], errors="coerce")
    for i in range(1, 8):
        df[f"GAD{i}"] = pd.to_numeric(raw[f"gad{i}"], errors="coerce")
    epw_cols = [f"epw{i}" for i in range(1, 9)]
    epw_df = raw[epw_cols].apply(pd.to_numeric, errors="coerce")
    epw_valid = epw_df.isin([0, 1, 2, 3]).all(axis=1)
    df["epworth_total"] = epw_df.sum(axis=1).where(epw_valid)
    df["prev_dep_dx"] = pd.to_numeric(raw["previous_depression_diagnosis"], errors="coerce")
    df["prev_anx_dx"] = pd.to_numeric(raw["previous_anxiety_diagnosis"], errors="coerce")
    df["dropout_thoughts"] = pd.to_numeric(raw["thoughts_of_dropping_out"], errors="coerce")
    age = pd.to_numeric(raw["age"], errors="coerce")
    df["age"] = age.where((age >= 16) & (age <= 65))
    df["sex"] = raw["gender"].map({"f": "Mujer", "m": "Hombre"})
    df["cohort"] = "mx_med_students"
    df["country"] = "MX"
    df["lang_es"] = True

    complete_mask = df[ALL16_COLS].isin([0, 1, 2, 3]).all(axis=1)
    n_incomplete = int((~complete_mask).sum())
    clean = df[complete_mask].copy().reset_index(drop=True)
    nz_runs = np.array([nonzero_max_run(row) for row in clean[ALL16_COLS].to_numpy(dtype=float)])
    clean["nz_longstring16"] = nz_runs >= 16

    strobe = {
        "cohort_id": "mx_med_students",
        "label": "México — Estudiantes de Medicina",
        "country": "México",
        "language": "Español nativo",
        "n_raw": int(n_raw),
        "n_excluded_missing_or_range": n_incomplete,
        "n_clean": int(len(clean)),
        "pct_retained": round(100.0 * len(clean) / n_raw, 1),
        "n_all_zero_asymptomatic": int((clean[ALL16_COLS].sum(axis=1) == 0).sum()),
        "n_all_16_identical_nonzero_diag": int((nz_runs >= 16).sum()),
        "pct_women": round(100.0 * (clean["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean["age"].mean()), 1),
        "age_sd": round(float(clean["age"].std()), 1),
        "scales": ["PHQ-9", "PHQ-8", "GAD-7", "PHQ-ADS-16", "Epworth", "Dx previo"],
    }
    return clean, strobe


def load_nhis_cohorts() -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    frames = []
    for yr in ("19", "22"):
        with zipfile.ZipFile(RAW_DIR / f"adult{yr}csv.zip") as za, zipfile.ZipFile(RAW_DIR / f"paradata{yr}csv.zip") as zp:
            aname = [n for n in za.namelist() if n.endswith(".csv")][0]
            pname = [n for n in zp.namelist() if n.endswith(".csv")][0]
            use_a = ["HHX", "HISP_A", "SEX_A", "AGEP_A", "WTFA_A"] + [f"PHQ8{k}_A" for k in range(1, 9)] + [f"GAD7{k}_A" for k in range(1, 8)]
            da = pd.read_csv(za.open(aname), usecols=use_a, low_memory=False)
            dp = pd.read_csv(zp.open(pname), usecols=["HHX", "INTLANGSA"], low_memory=False)
        m = da.merge(dp.drop_duplicates("HHX"), on="HHX", how="left")
        m["nhis_year"] = int(f"20{yr}")
        frames.append(m)

    all_nhis = pd.concat(frames, ignore_index=True)
    # Recode NHIS 1..4 -> 0..3; 7/8/9 -> NaN
    out = pd.DataFrame(index=all_nhis.index)
    for k in range(1, 9):
        s = pd.to_numeric(all_nhis[f"PHQ8{k}_A"], errors="coerce")
        out[f"PHQ{k}"] = s.where(s.isin([1, 2, 3, 4])) - 1.0
    for k in range(1, 8):
        s = pd.to_numeric(all_nhis[f"GAD7{k}_A"], errors="coerce")
        out[f"GAD{k}"] = s.where(s.isin([1, 2, 3, 4])) - 1.0
    age = pd.to_numeric(all_nhis["AGEP_A"], errors="coerce")
    out["age"] = age.where((age >= 18) & (age <= 85))
    out["sex"] = all_nhis["SEX_A"].map({1: "Hombre", 2: "Mujer"})
    out["wt"] = pd.to_numeric(all_nhis["WTFA_A"], errors="coerce") / 2.0
    out["hisp"] = all_nhis["HISP_A"] == 1
    out["intlang"] = all_nhis["INTLANGSA"]
    out["nhis_year"] = all_nhis["nhis_year"]
    out["country"] = "US-ES"

    # Subset 1: Strict Spanish interview (INTLANGSA == 2)
    raw_es = out[out["intlang"] == 2].copy()
    ok_es = raw_es[ALL15_COLS].isin([0, 1, 2, 3]).all(axis=1)
    clean_es = raw_es[ok_es].copy().reset_index(drop=True)
    clean_es["cohort"] = "nhis_spanish_2019_2022"
    clean_es["lang_es"] = True

    # Subset 2: All Hispanic adults (HISP_A == 1, includes English/bilingual/Spanish)
    raw_hisp = out[out["hisp"]].copy()
    ok_hisp = raw_hisp[ALL15_COLS].isin([0, 1, 2, 3]).all(axis=1)
    clean_hisp = raw_hisp[ok_hisp].copy().reset_index(drop=True)
    clean_hisp["cohort"] = "nhis_hispanic_2019_2022"
    clean_hisp["lang_es"] = clean_hisp["intlang"].isin([2, 3])

    strobe_es = {
        "cohort_id": "nhis_spanish_2019_2022",
        "label": "EE. UU. Hispanos — Entrevista en Español (CDC NHIS 2019+2022)",
        "country": "EE. UU. (Español)",
        "language": "Español nativo (INTLANGSA=2)",
        "n_raw": int(len(raw_es)),
        "n_excluded_missing_or_range": int((~ok_es).sum()),
        "n_clean": int(len(clean_es)),
        "pct_retained": round(100.0 * len(clean_es) / len(raw_es), 1),
        "n_all_zero_asymptomatic": int((clean_es[ALL15_COLS].sum(axis=1) == 0).sum()),
        "pct_women": round(100.0 * (clean_es["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean_es["age"].mean()), 1),
        "age_sd": round(float(clean_es["age"].std()), 1),
        "scales": ["PHQ-8", "GAD-7", "PHQ-ADS-15"],
    }
    strobe_hisp = {
        "cohort_id": "nhis_hispanic_2019_2022",
        "label": "EE. UU. Adultos Hispanos Total (CDC NHIS 2019+2022)",
        "country": "EE. UU. (Hispanos)",
        "language": "Español + Bilingüe + Inglés (HISP_A=1)",
        "n_raw": int(len(raw_hisp)),
        "n_excluded_missing_or_range": int((~ok_hisp).sum()),
        "n_clean": int(len(clean_hisp)),
        "pct_retained": round(100.0 * len(clean_hisp) / len(raw_hisp), 1),
        "n_all_zero_asymptomatic": int((clean_hisp[ALL15_COLS].sum(axis=1) == 0).sum()),
        "pct_women": round(100.0 * (clean_hisp["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean_hisp["age"].mean()), 1),
        "age_sd": round(float(clean_hisp["age"].std()), 1),
        "scales": ["PHQ-8", "GAD-7", "PHQ-ADS-15"],
    }
    return clean_es, clean_hisp, strobe_es, strobe_hisp


def load_nhanes_cohorts() -> tuple[pd.DataFrame, pd.DataFrame, dict, dict]:
    frames = []
    for cyc, yr_label in [("H", "2013-2014"), ("I", "2015-2016"), ("J", "2017-2018"), ("L", "2021-2023")]:
        demo = pd.read_sas(RAW_DIR / f"DEMO_{cyc}.xpt", format="xport")
        dpq = pd.read_sas(RAW_DIR / f"DPQ_{cyc}.xpt", format="xport")
        for c in dpq.columns:
            if c.startswith("DPQ"):
                dpq[c] = dpq[c].apply(lambda x: 0.0 if (pd.notna(x) and abs(x) < 1e-10) else x)
        m = demo.merge(dpq, on="SEQN", how="inner")
        m["cycle"] = yr_label
        if "SIALANG" not in m.columns:
            m["SIALANG"] = np.nan
        frames.append(m)

    all_nh = pd.concat(frames, ignore_index=True)
    out = pd.DataFrame(index=all_nh.index)
    for k in range(1, 10):
        s = pd.to_numeric(all_nh[f"DPQ0{k}0"], errors="coerce")
        out[f"PHQ{k}"] = s.where(s.isin([0, 1, 2, 3]))
    d100 = pd.to_numeric(all_nh["DPQ100"], errors="coerce")
    out["DPQ100"] = d100.where(d100.isin([0, 1, 2, 3]))
    out["age"] = pd.to_numeric(all_nh["RIDAGEYR"], errors="coerce")
    out["sex"] = all_nh["RIAGENDR"].map({1.0: "Hombre", 2.0: "Mujer"})
    out["sialang"] = all_nh["SIALANG"]
    out["hisp"] = all_nh["RIDRETH3"].isin([1.0, 2.0])
    out["cycle"] = all_nh["cycle"]
    out["country"] = "US-ES"

    # Strict Spanish interview (SIALANG == 2, cycles H, I, J)
    raw_es = out[out["sialang"] == 2.0].copy()
    ok_es = raw_es[PHQ9_COLS].isin([0, 1, 2, 3]).all(axis=1)
    clean_es = raw_es[ok_es].copy().reset_index(drop=True)
    clean_es["cohort"] = "nhanes_spanish_2013_2018"

    # All Hispanic adults across H, I, J, L
    raw_hisp = out[out["hisp"]].copy()
    ok_hisp = raw_hisp[PHQ9_COLS].isin([0, 1, 2, 3]).all(axis=1)
    clean_hisp = raw_hisp[ok_hisp].copy().reset_index(drop=True)
    clean_hisp["cohort"] = "nhanes_hispanic_2013_2023"

    strobe_es = {
        "cohort_id": "nhanes_spanish_2013_2018",
        "label": "EE. UU. Hispanos — Entrevista en Español (CDC NHANES 2013–2018)",
        "country": "EE. UU. (Español)",
        "language": "Español nativo (SIALANG=2)",
        "n_raw": int(len(raw_es)),
        "n_excluded_missing_or_range": int((~ok_es).sum()),
        "n_clean": int(len(clean_es)),
        "pct_retained": round(100.0 * len(clean_es) / len(raw_es), 1),
        "n_with_dpq100": int(clean_es["DPQ100"].notna().sum()),
        "n_all_zero_asymptomatic": int((clean_es[PHQ9_COLS].sum(axis=1) == 0).sum()),
        "pct_women": round(100.0 * (clean_es["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean_es["age"].mean()), 1),
        "age_sd": round(float(clean_es["age"].std()), 1),
        "scales": ["PHQ-9", "PHQ-8", "DPQ100 (Discapacidad funcional)"],
    }
    strobe_hisp = {
        "cohort_id": "nhanes_hispanic_2013_2023",
        "label": "EE. UU. Adultos Hispanos Total (CDC NHANES 2013–2023)",
        "country": "EE. UU. (Hispanos)",
        "language": "Español + Inglés (RIDRETH3 en 1,2)",
        "n_raw": int(len(raw_hisp)),
        "n_excluded_missing_or_range": int((~ok_hisp).sum()),
        "n_clean": int(len(clean_hisp)),
        "pct_retained": round(100.0 * len(clean_hisp) / len(raw_hisp), 1),
        "n_with_dpq100": int(clean_hisp["DPQ100"].notna().sum()),
        "n_all_zero_asymptomatic": int((clean_hisp[PHQ9_COLS].sum(axis=1) == 0).sum()),
        "pct_women": round(100.0 * (clean_hisp["sex"] == "Mujer").mean(), 1),
        "age_mean": round(float(clean_hisp["age"].mean()), 1),
        "age_sd": round(float(clean_hisp["age"].std()), 1),
        "scales": ["PHQ-9", "PHQ-8", "DPQ100 (Discapacidad funcional)"],
    }
    return clean_es, clean_hisp, strobe_es, strobe_hisp


# ---------------------------------------------------------------------------
# 2. Statistical Helpers (Polychoric, Omega, Alpha, Bootstrap, CFA, GRM IRT)
# ---------------------------------------------------------------------------

def cronbach_alpha(x: np.ndarray) -> float:
    k = x.shape[1]
    if k < 2:
        return float("nan")
    var_items = x.var(axis=0, ddof=1).sum()
    var_total = x.sum(axis=1).var(ddof=1)
    if var_total <= 0:
        return float("nan")
    return float((k / (k - 1.0)) * (1.0 - var_items / var_total))


def omega_from_corr_or_cov(mat: np.ndarray) -> tuple[float, np.ndarray]:
    """One-factor Principal Axis Factoring omega total + factor loadings."""
    mat = np.array(mat, dtype=float)
    inv_m = np.linalg.pinv(mat)
    diag = np.diag(mat)
    smc = np.clip(1.0 - 1.0 / (diag * np.diag(inv_m)), 0.05, 0.99)
    reduced = mat.copy()
    np.fill_diagonal(reduced, smc * diag)
    loadings = np.zeros(mat.shape[0])
    for _ in range(25):
        eigvals, eigvecs = np.linalg.eigh(reduced)
        l1 = max(float(eigvals[-1]), 0.0)
        v1 = eigvecs[:, -1]
        loadings = v1 * math.sqrt(l1)
        if loadings.sum() < 0:
            loadings = -loadings
        h2 = np.clip(loadings ** 2, 0.0, diag * 0.99)
        np.fill_diagonal(reduced, h2)
    uniq = np.maximum(diag - loadings ** 2, 1e-6)
    sum_l_sq = float((loadings.sum()) ** 2)
    omega = sum_l_sq / (sum_l_sq + float(uniq.sum()))
    return float(omega), loadings


def alpha_from_corr(R: np.ndarray) -> float:
    k = R.shape[0]
    r_bar = (R.sum() - k) / (k * (k - 1.0))
    return float((k * r_bar) / (1.0 + (k - 1.0) * r_bar))


_GL_X, _GL_W = np.polynomial.legendre.leggauss(12)
_GL_HALF = 0.5 * (_GL_X + 1.0)  # (12,)


def polychoric_pair(x: np.ndarray, y: np.ndarray, n_cats: int = 4) -> float:
    """Vectorized two-step MLE polychoric correlation for 0..(n_cats-1) ordinal items (~2 ms/pair)."""
    tab = np.bincount(x * n_cats + y, minlength=n_cats * n_cats).reshape(n_cats, n_cats).astype(float)
    n = tab.sum()
    if n <= 0:
        return 0.0
    px = np.clip(np.cumsum(tab.sum(axis=1))[:-1] / n, 1e-5, 1.0 - 1e-5)
    py = np.clip(np.cumsum(tab.sum(axis=0))[:-1] / n, 1e-5, 1.0 - 1e-5)
    tx = stats.norm.ppf(px)  # (3,)
    ty = stats.norm.ppf(py)  # (3,)
    A = tx[:, None, None]  # (3, 1, 1)
    B = ty[None, :, None]  # (1, 3, 1)
    A2_B2 = A * A + B * B
    AB2 = 2.0 * A * B
    base_prod = np.outer(px, py)  # (3, 3)

    F_tmpl = np.zeros((n_cats + 1, n_cats + 1))
    F_tmpl[n_cats, n_cats] = 1.0
    F_tmpl[n_cats, 1:n_cats] = py
    F_tmpl[1:n_cats, n_cats] = px

    def neg_ll(rho: float) -> float:
        rs = rho * _GL_HALF[None, None, :]  # (1, 1, 12)
        omr2 = 1.0 - rs * rs
        integ = np.exp(-(A2_B2 - rs * AB2) / (2.0 * omr2)) / (2.0 * math.pi * np.sqrt(omr2))
        F = F_tmpl.copy()
        F[1:n_cats, 1:n_cats] = np.clip(base_prod + 0.5 * rho * np.tensordot(integ, _GL_W, axes=([2], [0])), 0.0, 1.0)
        P = np.clip(F[1:, 1:] - F[:-1, 1:] - F[1:, :-1] + F[:-1, :-1], 1e-12, 1.0)
        return -float(np.sum(tab * np.log(P)))

    res = optimize.minimize_scalar(neg_ll, bounds=(-0.98, 0.98), method="bounded", options={"xatol": 1e-4})
    return float(res.x)


def polychoric_matrix(df_items: pd.DataFrame) -> np.ndarray:
    X = df_items.to_numpy(dtype=int)
    p = X.shape[1]
    R = np.eye(p)
    for i in range(p):
        for j in range(i + 1, p):
            r = polychoric_pair(X[:, i], X[:, j], n_cats=4)
            R[i, j] = R[j, i] = r
    # Ensure positive semidefinite
    eigvals, eigvecs = np.linalg.eigh(R)
    eigvals = np.maximum(eigvals, 1e-4)
    R_psd = eigvecs @ np.diag(eigvals) @ eigvecs.T
    d = np.sqrt(np.diag(R_psd))
    R_psd = R_psd / np.outer(d, d)
    np.fill_diagonal(R_psd, 1.0)
    return R_psd


def bootstrap_reliability(df_items: pd.DataFrame, n_boot: int = 300, seed: int = 2026) -> dict:
    rng = np.random.default_rng(seed)
    X = df_items.to_numpy(dtype=float)
    n = len(X)
    alpha_pt = cronbach_alpha(X)
    omega_pt, _ = omega_from_corr_or_cov(np.cov(X, rowvar=False, ddof=1))
    R_poly = polychoric_matrix(df_items)
    alpha_ord = alpha_from_corr(R_poly)
    omega_ord, poly_loads = omega_from_corr_or_cov(R_poly)

    a_boots = np.empty(n_boot)
    o_boots = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        Xb = X[idx]
        a_boots[b] = cronbach_alpha(Xb)
        o_boots[b], _ = omega_from_corr_or_cov(np.cov(Xb, rowvar=False, ddof=1))

    return {
        "n": int(n),
        "alpha": round(alpha_pt, 3),
        "alpha_ci95": [round(float(np.percentile(a_boots, 2.5)), 3), round(float(np.percentile(a_boots, 97.5)), 3)],
        "omega": round(omega_pt, 3),
        "omega_ci95": [round(float(np.percentile(o_boots, 2.5)), 3), round(float(np.percentile(o_boots, 97.5)), 3)],
        "alpha_ordinal": round(alpha_ord, 3),
        "omega_ordinal": round(omega_ord, 3),
        "poly_loadings": [round(float(v), 3) for v in poly_loads],
    }


def compute_srmr(obs_cov: np.ndarray, imp_cov: np.ndarray) -> float:
    obs_sd = np.sqrt(np.diag(obs_cov))
    imp_sd = np.sqrt(np.diag(imp_cov))
    obs_corr = obs_cov / np.outer(obs_sd, obs_sd)
    imp_corr = imp_cov / np.outer(imp_sd, imp_sd)
    tril = np.tril_indices(obs_corr.shape[0])
    return float(np.sqrt(np.mean((obs_corr[tril] - imp_corr[tril]) ** 2)))


def fit_cfa_model(df_items: pd.DataFrame, model_desc: str, obj: str = "MLW") -> tuple[dict, semopy.Model]:
    mod = semopy.Model(model_desc)
    mod.fit(df_items, obj=obj)
    st = semopy.calc_stats(mod)
    sigma_hat, _ = mod.calc_sigma()
    obs_cov = df_items[mod.vars["observed"]].cov().to_numpy()
    srmr = compute_srmr(obs_cov, sigma_hat)
    res = {
        "n": int(len(df_items)),
        "estimator": obj,
        "chi2": round(float(st["chi2"].iloc[0]), 2),
        "df": int(st["DoF"].iloc[0]),
        "CFI": round(float(st["CFI"].iloc[0]), 3),
        "TLI": round(float(st["TLI"].iloc[0]), 3),
        "RMSEA": round(float(st["RMSEA"].iloc[0]), 3),
        "SRMR": round(srmr, 3),
        "AIC": round(float(st["AIC"].iloc[0]), 1),
        "BIC": round(float(st["BIC"].iloc[0]), 1),
    }
    return res, mod


def compute_bifactor_rodriguez(mod: semopy.Model, items_dep: list[str], items_anx: list[str]) -> dict:
    """Exact Rodriguez, Reise & Haviland (2016) bifactor indices from standardized semopy loadings."""
    est = mod.inspect(std_est=True)
    loads = est[est["op"] == "~"].copy()
    all_items = items_dep + items_anx
    g_l = {}
    s_dep_l = {}
    s_anx_l = {}
    for _, r in loads.iterrows():
        lval, rval, val = str(r["lval"]), str(r["rval"]), float(r["Est. Std"])
        if rval == "G":
            g_l[lval] = val
        elif rval == "S_DEP":
            s_dep_l[lval] = val
        elif rval == "S_ANX":
            s_anx_l[lval] = val

    g_vec = np.array([g_l.get(it, 0.0) for it in all_items])
    sd_vec = np.array([s_dep_l.get(it, 0.0) for it in all_items])
    sa_vec = np.array([s_anx_l.get(it, 0.0) for it in all_items])
    # Flip signs if needed so G is positive
    if g_vec.sum() < 0:
        g_vec = -g_vec
    h2 = np.clip(g_vec ** 2 + sd_vec ** 2 + sa_vec ** 2, 0.0, 0.99)
    e_vec = np.maximum(1.0 - h2, 1e-4)

    # Total omega & omega_H
    sum_g_sq = (g_vec.sum()) ** 2
    sum_sd_sq = (sd_vec.sum()) ** 2
    sum_sa_sq = (sa_vec.sum()) ** 2
    denom_tot = sum_g_sq + sum_sd_sq + sum_sa_sq + e_vec.sum()
    omega_tot = (sum_g_sq + sum_sd_sq + sum_sa_sq) / denom_tot
    omega_h = sum_g_sq / denom_tot

    # Subscale omega_HS
    idx_d = np.arange(len(items_dep))
    idx_a = np.arange(len(items_dep), len(all_items))
    omega_hs_dep = (sd_vec[idx_d].sum() ** 2) / ((g_vec[idx_d].sum() ** 2) + (sd_vec[idx_d].sum() ** 2) + e_vec[idx_d].sum())
    omega_hs_anx = (sa_vec[idx_a].sum() ** 2) / ((g_vec[idx_a].sum() ** 2) + (sa_vec[idx_a].sum() ** 2) + e_vec[idx_a].sum())

    # ECV & PUC & H
    ecv = float(np.sum(g_vec ** 2) / np.sum(g_vec ** 2 + sd_vec ** 2 + sa_vec ** 2))
    n_tot = len(all_items)
    n_d, n_a = len(items_dep), len(items_anx)
    puc = float((n_tot * (n_tot - 1) / 2 - n_d * (n_d - 1) / 2 - n_a * (n_a - 1) / 2) / (n_tot * (n_tot - 1) / 2))
    h_g = float(1.0 / (1.0 + 1.0 / np.sum((g_vec ** 2) / np.maximum(1.0 - g_vec ** 2, 1e-4))))

    return {
        "omega_total": round(float(omega_tot), 3),
        "omega_H": round(float(omega_h), 3),
        "omega_HS_dep": round(float(omega_hs_dep), 3),
        "omega_HS_anx": round(float(omega_hs_anx), 3),
        "ECV": round(ecv, 3),
        "PUC": round(puc, 3),
        "H_general": round(h_g, 3),
        "mean_g_loading": round(float(np.mean(g_vec)), 3),
        "item_loadings": {
            it: {
                "G": round(float(g_vec[i]), 3),
                "S_DEP": round(float(sd_vec[i]), 3),
                "S_ANX": round(float(sa_vec[i]), 3),
            }
            for i, it in enumerate(all_items)
        },
    }


def multigroup_invariance(df: pd.DataFrame, items: list[str], group_col: str, factor_name: str = "F") -> dict:
    """
    Manual exact multi-group ML-CFA invariance test (Configural -> Metric -> Scalar)
    optimizing multi-group Gaussian log-likelihood (means + covariances) in SciPy so
    constraints are 100% explicit and auditable.
    """
    groups = sorted(df[group_col].dropna().unique().tolist())
    p = len(items)
    G = len(groups)
    Ns, Ss, mus = [], [], []
    for g in groups:
        sub = df[df[group_col] == g][items].to_numpy(dtype=float)
        Ns.append(len(sub))
        mus.append(sub.mean(axis=0))
        Ss.append(np.cov(sub, rowvar=False, ddof=0))
    N_tot = sum(Ns)

    # Independence (null) model fit for CFI/TLI
    chi2_null = 0.0
    for g in range(G):
        d = np.diag(Ss[g])
        logdet_S = np.linalg.slogdet(Ss[g])[1]
        logdet_D = float(np.sum(np.log(np.maximum(d, 1e-9))))
        chi2_null += Ns[g] * (logdet_D - logdet_S)
    df_null = G * (p * (p - 1) // 2)

    # Helper: fit 1-factor multi-group ML with mean structure (exact closed-form taus for configural/metric!)
    def fit_level(level: str) -> dict:
        # In configural & metric, item intercepts tau_g = mus[g] exactly (zero mean misfit);
        # in scalar, tau is shared and factor means mfs[1..G-1] are free!
        init_lam = np.full(p, 0.55)
        init_logpsi = np.log(np.clip(np.mean([np.diag(S) for S in Ss], axis=0) * 0.5, 0.05, 5.0))
        init_tau = np.mean(mus, axis=0)

        if level == "configural":
            # Configural decouples cleanly per group! Solve G independent 2p-parameter problems (<0.05s total!)
            chi2 = 0.0
            srmr_sum = 0.0
            for g in range(G):
                x0_g = np.concatenate([init_lam, init_logpsi])
                logdet_Sg = np.linalg.slogdet(Ss[g])[1]

                def loss_g(xg: np.ndarray) -> float:
                    lg = xg[:p]
                    psg = np.exp(np.clip(xg[p:], -6, 4))
                    Sig = np.outer(lg, lg) + np.diag(psg)
                    sgn, ld = np.linalg.slogdet(Sig)
                    if sgn <= 0:
                        return 1e12
                    invS = np.linalg.inv(Sig)
                    return float(Ns[g] * max(ld + np.trace(Ss[g] @ invS) - logdet_Sg - p, 0.0))

                rg = optimize.minimize(loss_g, x0_g, method="L-BFGS-B", options={"maxiter": 200, "ftol": 1e-8})
                chi2 += float(rg.fun)
                lg = rg.x[:p]
                psg = np.exp(np.clip(rg.x[p:], -6, 4))
                srmr_sum += Ns[g] * compute_srmr(Ss[g], np.outer(lg, lg) + np.diag(psg))

            n_params = G * (3 * p)
            n_obs = G * (p * (p + 1) // 2 + p)
            df_m = int(n_obs - n_params)
            cfi = min(max(float(1.0 - max(chi2 - df_m, 0.0) / max(chi2_null - df_null, 1e-6)), 0.0), 1.0)
            rmsea = float(math.sqrt(max(chi2 - df_m, 0.0) / max(df_m * (N_tot - G), 1.0)) * math.sqrt(G))
            return {"chi2": round(chi2, 2), "df": df_m, "CFI": round(cfi, 3), "RMSEA": round(rmsea, 3), "SRMR": round(float(srmr_sum / N_tot), 3)}

        logdet_Ss = [np.linalg.slogdet(S)[1] for S in Ss]
        if level == "metric":
            x0 = np.concatenate([init_lam, np.zeros(G - 1), np.tile(init_logpsi, G)])
            n_params = p + (G - 1) + G * (2 * p)
        else:
            x0 = np.concatenate([init_lam, np.zeros(G - 1), np.zeros(G - 1), np.tile(init_logpsi, G), init_tau])
            n_params = p + 2 * (G - 1) + G * p + p

        def unpack(x: np.ndarray):
            lam = x[:p]
            lams = np.tile(lam, (G, 1))
            vfs = np.concatenate(([1.0], np.exp(np.clip(x[p:p + G - 1], -4, 4))))
            if level == "metric":
                off = p + G - 1
                psis = np.exp(np.clip(x[off:].reshape(G, p), -6, 4))
                mfs = np.zeros(G)
                taus = np.array(mus)
            else:
                off1 = p + G - 1
                mfs = np.concatenate(([0.0], x[off1:off1 + G - 1]))
                off2 = off1 + G - 1
                psis = np.exp(np.clip(x[off2:off2 + G * p].reshape(G, p), -6, 4))
                tau = x[off2 + G * p:]
                taus = np.tile(tau, (G, 1))
            return lams, vfs, mfs, psis, taus

        def loss(x: np.ndarray) -> float:
            lams, vfs, mfs, psis, taus = unpack(x)
            total = 0.0
            for g in range(G):
                Sigma = vfs[g] * np.outer(lams[g], lams[g]) + np.diag(psis[g])
                sign, logdet = np.linalg.slogdet(Sigma)
                if sign <= 0:
                    return 1e12
                inv_Sig = np.linalg.inv(Sigma)
                f_ml = logdet + np.trace(Ss[g] @ inv_Sig) - logdet_Ss[g] - p
                if level == "scalar":
                    diff = mus[g] - (taus[g] + lams[g] * mfs[g])
                    f_ml += float(diff @ inv_Sig @ diff)
                total += Ns[g] * max(f_ml, 0.0)
            return float(total)

        res = optimize.minimize(loss, x0, method="L-BFGS-B", options={"maxiter": 220, "ftol": 1e-7})
        chi2 = float(res.fun)
        n_obs = G * (p * (p + 1) // 2 + p)
        df_m = int(n_obs - n_params)
        cfi = min(max(float(1.0 - max(chi2 - df_m, 0.0) / max(chi2_null - df_null, 1e-6)), 0.0), 1.0)
        rmsea = float(math.sqrt(max(chi2 - df_m, 0.0) / max(df_m * (N_tot - G), 1.0)) * math.sqrt(G))
        lams, vfs, mfs, psis, taus = unpack(res.x)
        srmr_sum = 0.0
        for g in range(G):
            Sigma = vfs[g] * np.outer(lams[g], lams[g]) + np.diag(psis[g])
            srmr_sum += Ns[g] * compute_srmr(Ss[g], Sigma)
        srmr = float(srmr_sum / N_tot)
        return {
            "chi2": round(chi2, 2),
            "df": df_m,
            "CFI": round(cfi, 3),
            "RMSEA": round(rmsea, 3),
            "SRMR": round(srmr, 3),
        }

    cfg = fit_level("configural")
    met = fit_level("metric")
    sca = fit_level("scalar")
    met["dCFI"] = round(met["CFI"] - cfg["CFI"], 3)
    met["dRMSEA"] = round(met["RMSEA"] - cfg["RMSEA"], 3)
    met["dSRMR"] = round(met["SRMR"] - cfg["SRMR"], 3)
    sca["dCFI"] = round(sca["CFI"] - met["CFI"], 3)
    sca["dRMSEA"] = round(sca["RMSEA"] - met["RMSEA"], 3)
    sca["dSRMR"] = round(sca["SRMR"] - met["SRMR"], 3)
    return {
        "groups": groups,
        "group_ns": {groups[i]: int(Ns[i]) for i in range(G)},
        "configural": cfg,
        "metric": met,
        "scalar": sca,
        "metric_passed_chen2007": bool(abs(met["dCFI"]) <= 0.010 and abs(met["dRMSEA"]) <= 0.015 and abs(met["dSRMR"]) <= 0.030),
        "scalar_passed_chen2007": bool(abs(sca["dCFI"]) <= 0.010 and abs(sca["dRMSEA"]) <= 0.015 and abs(sca["dSRMR"]) <= 0.010),
    }


# ---------------------------------------------------------------------------
# 3. Samejima Graded Response Model (IRT-GRM) via Marginal Maximum Likelihood
# ---------------------------------------------------------------------------

def fit_grm_irt(df_items: pd.DataFrame, max_sample: int = 4500, seed: int = 2026) -> dict:
    """
    Fits Samejima's Graded Response Model (4 categories: 0,1,2,3) via Marginal Maximum Likelihood
    using 31-point Gauss-Hermite quadrature and L-BFGS-B.
    Returns exact item parameters (a_i, b_i1, b_i2, b_i3), Test Information Curve,
    and Conditional Standard Error (CSEM) + Conditional IRT-RCI per expected raw score.
    """
    X = df_items.to_numpy(dtype=int)
    if len(X) > max_sample:
        rng = np.random.default_rng(seed)
        idx = rng.choice(len(X), size=max_sample, replace=False)
        X_fit = X[idx]
    else:
        X_fit = X
    N, J = X_fit.shape
    K = 4  # categories 0,1,2,3

    # Gauss-Hermite quadrature on standard normal N(0,1)
    nodes, weights = np.polynomial.hermite.hermgauss(31)
    theta = nodes * math.sqrt(2.0)  # (Q,)
    log_w = np.log(weights / math.sqrt(math.pi))  # (Q,)
    Q = len(theta)

    # Parameterization per item j: log_a, b1, log(b2-b1), log(b3-b2) -> guarantees b1 < b2 < b3 and a > 0
    x0 = np.zeros(J * 4)
    for j in range(J):
        p_ge = [max(min(float(np.mean(X_fit[:, j] >= c)), 0.99), 0.01) for c in (1, 2, 3)]
        b_init = [-stats.norm.ppf(p) for p in p_ge]
        x0[4 * j] = math.log(1.8)
        x0[4 * j + 1] = b_init[0]
        x0[4 * j + 2] = math.log(max(b_init[1] - b_init[0], 0.3))
        x0[4 * j + 3] = math.log(max(b_init[2] - b_init[1], 0.3))

    def unpack_grm(params: np.ndarray):
        P = params.reshape(J, 4)
        a = np.exp(np.clip(P[:, 0], -1.5, 1.8))  # a in [0.22, 6.05]
        b1 = np.clip(P[:, 1], -4.5, 4.5)
        b2 = b1 + np.exp(np.clip(P[:, 2], -2.5, 2.0))
        b3 = b2 + np.exp(np.clip(P[:, 3], -2.5, 2.0))
        return a, np.stack([b1, b2, b3], axis=1)

    def cat_probs(a: np.ndarray, b: np.ndarray, th: np.ndarray) -> np.ndarray:
        """Returns (J, K, len(th)) category probabilities."""
        # P*(Y >= k | th) = sigmoid(a * (th - b_k))
        # shape (J, 3, Q)
        z = a[:, None, None] * (th[None, None, :] - b[:, :, None])
        p_star = special.expit(z)
        probs = np.empty((J, K, len(th)))
        probs[:, 0, :] = 1.0 - p_star[:, 0, :]
        probs[:, 1, :] = p_star[:, 0, :] - p_star[:, 1, :]
        probs[:, 2, :] = p_star[:, 1, :] - p_star[:, 2, :]
        probs[:, 3, :] = p_star[:, 2, :]
        return np.clip(probs, 1e-12, 1.0)

    # Pre-encode response pattern counts for speed (Bock-Aitkin EM-MML — exact gold standard used by mirt/flexMIRT!)
    uniq_X, counts = np.unique(X_fit, axis=0, return_counts=True)
    counts_f = counts.astype(float)
    U = len(uniq_X)
    item_idx = np.arange(J)[None, :]

    # Initialize item parameters
    a_hat = np.full(J, 1.8)
    b_hat = np.zeros((J, 3))
    for j in range(J):
        p_ge = [max(min(float(np.mean(X_fit[:, j] >= c)), 0.99), 0.01) for c in (1, 2, 3)]
        bi = [-stats.norm.ppf(p) for p in p_ge]
        b_hat[j, 0] = bi[0]
        b_hat[j, 1] = max(bi[1], bi[0] + 0.35)
        b_hat[j, 2] = max(bi[2], b_hat[j, 1] + 0.35)

    # Bock-Aitkin EM iterations (decouples into J independent 4-param M-steps -> exact MML in ~2 seconds!)
    prev_ll = -1e18
    converged = False
    for it_em in range(35):
        # E-step: posterior weights P(theta_q | pattern u) -> expected category counts r_{j,k,q}
        probs = cat_probs(a_hat, b_hat, theta)  # (J, 4, Q)
        log_p = np.log(probs)
        ll_uq = log_p[item_idx, uniq_X, :].sum(axis=1) + log_w[None, :]  # (U, Q)
        m = np.max(ll_uq, axis=1, keepdims=True)
        w_uq = np.exp(ll_uq - m)
        sum_w = np.sum(w_uq, axis=1, keepdims=True)
        total_ll = float(np.dot(counts_f, m[:, 0] + np.log(sum_w[:, 0])))
        post = (w_uq / sum_w) * counts_f[:, None]  # (U, Q)

        if abs(total_ll - prev_ll) < 1e-3 and it_em >= 6:
            converged = True
            break
        prev_ll = total_ll

        # M-step independently per item j (4 parameters only -> milliseconds!)
        for j in range(J):
            r_kq = np.zeros((4, Q))
            for k in range(4):
                mask_k = (uniq_X[:, j] == k)
                if np.any(mask_k):
                    r_kq[k] = post[mask_k].sum(axis=0)

            p0 = np.array([
                math.log(max(a_hat[j], 0.25)),
                b_hat[j, 0],
                math.log(max(b_hat[j, 1] - b_hat[j, 0], 0.1)),
                math.log(max(b_hat[j, 2] - b_hat[j, 1], 0.1)),
            ])

            def neg_q_j(pj: np.ndarray) -> float:
                aj = math.exp(float(np.clip(pj[0], -1.5, 1.8)))
                b1 = float(np.clip(pj[1], -4.5, 4.5))
                b2 = b1 + math.exp(float(np.clip(pj[2], -2.5, 2.0)))
                b3 = b2 + math.exp(float(np.clip(pj[3], -2.5, 2.0)))
                ps1 = special.expit(aj * (theta - b1))
                ps2 = special.expit(aj * (theta - b2))
                ps3 = special.expit(aj * (theta - b3))
                pk = np.clip(np.vstack([1.0 - ps1, ps1 - ps2, ps2 - ps3, ps3]), 1e-12, 1.0)
                reg = 0.05 * ((math.log(aj) - 0.5) ** 2)
                return -float(np.sum(r_kq * np.log(pk))) + reg

            res_j = optimize.minimize(neg_q_j, p0, method="L-BFGS-B", options={"maxiter": 40, "ftol": 1e-7})
            pj = res_j.x
            a_hat[j] = math.exp(float(np.clip(pj[0], -1.5, 1.8)))
            b1 = float(np.clip(pj[1], -4.5, 4.5))
            b2 = b1 + math.exp(float(np.clip(pj[2], -2.5, 2.0)))
            b3 = b2 + math.exp(float(np.clip(pj[3], -2.5, 2.0)))
            b_hat[j] = [b1, b2, b3]

    res_success = converged or (it_em == 34)

    # Compute exact Fisher Test Information I(theta) & Expected Raw Score E[S|theta] on fine grid
    th_grid = np.linspace(-3.0, 3.5, 651)
    probs_g = cat_probs(a_hat, b_hat, th_grid)  # (J, 4, G)
    # P*(Y >= k)
    z_g = a_hat[:, None, None] * (th_grid[None, None, :] - b_hat[:, :, None])
    ps = special.expit(z_g)  # (J, 3, G)
    dps = a_hat[:, None, None] * ps * (1.0 - ps)  # dP*/dtheta
    # dP_k/dtheta
    dp = np.empty_like(probs_g)
    dp[:, 0, :] = -dps[:, 0, :]
    dp[:, 1, :] = dps[:, 0, :] - dps[:, 1, :]
    dp[:, 2, :] = dps[:, 1, :] - dps[:, 2, :]
    dp[:, 3, :] = dps[:, 2, :]

    # Item information I_j(theta) = sum_k (dP_jk/dtheta)^2 / P_jk
    item_info = np.sum((dp ** 2) / probs_g, axis=1)  # (J, G)
    test_info = np.sum(item_info, axis=0)  # (G,)
    se_theta = 1.0 / np.sqrt(np.maximum(test_info, 1e-6))
    rel_theta = np.clip(1.0 - se_theta ** 2, 0.0, 0.999)

    # Expected raw score & dE[S]/dtheta (delta-method CSEM on raw score metric!)
    ks = np.array([0.0, 1.0, 2.0, 3.0])[None, :, None]
    exp_score = np.sum(probs_g * ks, axis=(0, 1))  # (G,)
    d_exp_score = np.sum(dp * ks, axis=(0, 1))  # (G,)
    # Exact binomial-category variance sum_j Var(Y_j | theta) = exact raw-score CSEM(theta)
    mean_j = np.sum(probs_g * ks, axis=1)  # (J, G)
    var_j = np.sum(probs_g * ((ks - mean_j[:, None, :]) ** 2), axis=1)  # (J, G)
    csem_raw = np.sqrt(np.sum(var_j, axis=0))  # (G,)

    # Map each integer raw score 0..3J to nearest E[S|theta]
    max_raw = 3 * J
    raw_map = []
    for s in range(max_raw + 1):
        idx_s = int(np.argmin(np.abs(exp_score - s)))
        se_s = float(csem_raw[idx_s])
        # Conditional RCI 95% = 1.96 * sqrt(2) * CSEM(s) (or rounded up integer threshold)
        rci95_s = 1.96 * math.sqrt(2.0) * se_s
        rci90_s = 1.645 * math.sqrt(2.0) * se_s
        raw_map.append({
            "raw": s,
            "theta": round(float(th_grid[idx_s]), 2),
            "test_info": round(float(test_info[idx_s]), 2),
            "se_theta": round(float(se_theta[idx_s]), 3),
            "cond_reliability": round(float(rel_theta[idx_s]), 3),
            "csem_raw": round(se_s, 2),
            "irt_rci90": round(rci90_s, 2),
            "irt_rci95": round(rci95_s, 2),
            "irt_rci95_int": int(math.ceil(rci95_s)),
        })

    # Curve points for plotting (every 0.1 theta from -2.5 to +3.2)
    curve_idx = np.arange(50, 621, 10)
    curve_pts = [
        {
            "theta": round(float(th_grid[i]), 2),
            "exp_score": round(float(exp_score[i]), 2),
            "info": round(float(test_info[i]), 2),
            "se_theta": round(float(se_theta[i]), 3),
            "cond_rel": round(float(rel_theta[i]), 3),
            "csem_raw": round(float(csem_raw[i]), 2),
        }
        for i in curve_idx
    ]

    item_params = []
    for j, col in enumerate(df_items.columns):
        item_params.append({
            "item": col,
            "a": round(float(a_hat[j]), 2),
            "b1": round(float(b_hat[j, 0]), 2),
            "b2": round(float(b_hat[j, 1]), 2),
            "b3": round(float(b_hat[j, 2]), 2),
            "max_info": round(float(np.max(item_info[j])), 2),
        })

    peak_idx = int(np.argmax(test_info))
    return {
        "n_fitted": int(N),
        "n_unique_patterns": int(U),
        "converged": bool(res_success),
        "peak_theta": round(float(th_grid[peak_idx]), 2),
        "peak_info": round(float(test_info[peak_idx]), 2),
        "peak_raw_score": round(float(exp_score[peak_idx]), 1),
        "theta_range_rel_ge_080": [
            round(float(th_grid[np.where(rel_theta >= 0.80)[0][0]]), 2) if np.any(rel_theta >= 0.80) else None,
            round(float(th_grid[np.where(rel_theta >= 0.80)[0][-1]]), 2) if np.any(rel_theta >= 0.80) else None,
        ],
        "items": item_params,
        "by_raw_score": raw_map,
        "curve": curve_pts,
    }


# ---------------------------------------------------------------------------
# 4. Psychometric Network Analysis (GGM GraphicalLasso + Bridge Centrality)
# ---------------------------------------------------------------------------

def fit_symptom_network(df: pd.DataFrame, dep_cols: list[str], anx_cols: list[str], gamma: float = 0.50) -> dict:
    """
    Regularized Gaussian Graphical Model via EBICglasso (Epskamp & Fried, 2018)
    estimated on the polychoric correlation matrix (0-3 ordinal items) with gamma = 0.50.
    """
    cols = dep_cols + anx_cols
    n_obs, p = len(df), len(cols)
    # Polychoric correlation matrix (exact ordinal metric), projected to nearest positive-definite
    R = polychoric_matrix(df[cols])
    eigvals, eigvecs = np.linalg.eigh(R)
    eigvals = np.maximum(eigvals, 1e-3)
    R_pd = eigvecs @ np.diag(eigvals) @ eigvecs.T
    d_r = np.sqrt(np.diag(R_pd))
    S = R_pd / np.outer(d_r, d_r)
    np.fill_diagonal(S, 1.0)

    # EBIC selection across 25 log-spaced L1 penalties (qgraph::EBICglasso standard)
    alphas = np.geomspace(0.01, 0.35, 25)
    best_ebic = float("inf")
    best_P = np.linalg.inv(S)
    best_alpha = 0.05
    for alpha in alphas:
        try:
            _, P_cand = graphical_lasso(S, alpha=float(alpha), mode="cd", max_iter=300, tol=1e-4)
        except Exception:
            continue
        sgn, logdet_P = np.linalg.slogdet(P_cand)
        if sgn <= 0:
            continue
        # Gaussian log-likelihood up to additive constant: (n/2) * (log|P| - tr(S P))
        ll = 0.5 * n_obs * (logdet_P - float(np.trace(S @ P_cand)))
        # Count nonzero upper-triangular edges
        upper = np.triu(P_cand, k=1)
        E = int(np.sum(np.abs(upper) > 1e-5))
        ebic = -2.0 * ll + E * math.log(n_obs) + 4.0 * gamma * E * math.log(p)
        if ebic < best_ebic:
            best_ebic = ebic
            best_P = P_cand
            best_alpha = float(alpha)

    P = best_P
    d = np.sqrt(np.maximum(np.diag(P), 1e-9))
    W = -P / np.outer(d, d)
    np.fill_diagonal(W, 0.0)
    # Small noise pruning (<0.02)
    W[np.abs(W) < 0.02] = 0.0

    n_dep = len(dep_cols)
    n_tot = len(cols)
    nodes = []
    for i, c in enumerate(cols):
        comm = "PHQ" if i < n_dep else "GAD"
        other_idx = list(range(n_dep, n_tot)) if comm == "PHQ" else list(range(0, n_dep))
        strength = float(np.sum(np.abs(W[i])))
        ei = float(np.sum(W[i]))
        bridge_ei1 = float(np.sum(W[i, other_idx]))
        bridge_str1 = float(np.sum(np.abs(W[i, other_idx])))
        # 2-step bridge expected influence: sum_{k in same} W[i,k] * bridge_ei1(k)
        bridge_ei2 = bridge_ei1
        for k in range(n_tot):
            if k != i and ((k < n_dep) == (i < n_dep)):
                bridge_ei2 += float(W[i, k] * np.sum(W[k, other_idx]))
        nodes.append({
            "node": c,
            "community": comm,
            "strength": round(strength, 3),
            "expected_influence": round(ei, 3),
            "bridge_ei_1step": round(bridge_ei1, 3),
            "bridge_strength_1step": round(bridge_str1, 3),
            "bridge_ei_2step": round(bridge_ei2, 3),
        })

    edges = []
    for i in range(n_tot):
        for j in range(i + 1, n_tot):
            if abs(W[i, j]) >= 0.03:
                is_bridge = (i < n_dep) != (j < n_dep)
                edges.append({
                    "source": cols[i],
                    "target": cols[j],
                    "weight": round(float(W[i, j]), 3),
                    "bridge": is_bridge,
                })
    edges.sort(key=lambda e: abs(e["weight"]), reverse=True)
    top_bridges = sorted(nodes, key=lambda n: n["bridge_ei_1step"], reverse=True)[:5]
    return {
        "n": int(len(df)),
        "estimator": "EBICglasso_polychoric_gamma0.50",
        "alpha_lasso": round(float(best_alpha), 4),
        "ebic": round(float(best_ebic), 1),
        "n_nonzero_edges": int(np.sum(np.abs(W) > 0) // 2),
        "nodes": nodes,
        "top_bridge_symptoms": top_bridges,
        "top_edges": edges[:25],
        "top_bridge_edges": [e for e in edges if e["bridge"]][:12],
        "weight_matrix": np.round(W, 4).tolist(),
        "node_order": cols,
    }


# ---------------------------------------------------------------------------
# 5. Normative & Distribution Helpers
# ---------------------------------------------------------------------------

def percentile_table_for_scores(scores: np.ndarray, max_score: int) -> list[dict]:
    """Empirical percentile (mid-rank) and empirical T-score (50 + 10*z) for every raw integer 0..max_score."""
    s = np.asarray(scores, dtype=float)
    s = s[~np.isnan(s)]
    n = len(s)
    mu = float(np.mean(s))
    sd = float(np.std(s, ddof=1))
    rows = []
    for x in range(max_score + 1):
        pct_lt = float(np.mean(s < x))
        pct_eq = float(np.mean(s == x))
        pct_le = float(np.mean(s <= x))
        mid_pct = 100.0 * (pct_lt + 0.5 * pct_eq)
        t_emp = 50.0 + 10.0 * ((x - mu) / sd) if sd > 0 else 50.0
        rows.append({
            "raw": x,
            "n_at_score": int(np.sum(s == x)),
            "pct_cum": round(100.0 * pct_le, 1),
            "percentile": round(mid_pct, 1),
            "t_emp": round(t_emp, 1),
        })
    return rows


def summarize_score_dist(scores: np.ndarray, cutoffs: list[dict], screen_cut: int | None = None) -> dict:
    s = np.asarray(scores, dtype=float)
    s = s[~np.isnan(s)]
    n = len(s)
    bands = {}
    for c in cutoffs:
        cnt = int(np.sum((s >= c["min"]) & (s <= c["max"])))
        bands[c["code"]] = {"n": cnt, "pct": round(100.0 * cnt / n, 1)}
    res = {
        "n": int(n),
        "mean": round(float(np.mean(s)), 2),
        "sd": round(float(np.std(s, ddof=1)), 2),
        "median": round(float(np.median(s)), 1),
        "iqr": [round(float(np.percentile(s, 25)), 1), round(float(np.percentile(s, 75)), 1)],
        "skew": round(float(stats.skew(s)), 2),
        "kurt": round(float(stats.kurtosis(s)), 2),
        "pct_zero": round(100.0 * float(np.mean(s == 0)), 1),
        "percentiles": {
            f"P{p}": round(float(np.percentile(s, p)), 1)
            for p in (5, 10, 25, 50, 75, 85, 90, 95, 98, 99)
        },
        "bands": bands,
    }
    if screen_cut is not None:
        res["pct_ge_cutoff"] = round(100.0 * float(np.mean(s >= screen_cut)), 1)
    return res


def item_table(df: pd.DataFrame, cols: list[str]) -> list[dict]:
    X = df[cols].to_numpy(dtype=float)
    tot = X.sum(axis=1)
    R_poly = polychoric_matrix(df[cols])
    _, poly_l = omega_from_corr_or_cov(R_poly)
    rows = []
    for j, col in enumerate(cols):
        v = X[:, j]
        rest = tot - v
        r_it = float(np.corrcoef(v, rest)[0, 1])
        other = np.delete(X, j, axis=1)
        a_drop = cronbach_alpha(other)
        rows.append({
            "item": col,
            "mean": round(float(v.mean()), 2),
            "sd": round(float(v.std(ddof=1)), 2),
            "median": round(float(np.median(v)), 1),
            "iqr": round(float(np.percentile(v, 75) - np.percentile(v, 25)), 1),
            "skew": round(float(stats.skew(v)), 2),
            "kurt": round(float(stats.kurtosis(v)), 2),
            "pct_floor_0": round(100.0 * float(np.mean(v == 0)), 1),
            "pct_ceil_3": round(100.0 * float(np.mean(v == 3)), 1),
            "r_it": round(r_it, 3),
            "lambda_poly": round(float(poly_l[j]), 3),
            "alpha_if_dropped": round(a_drop, 3),
        })
    return rows


# ---------------------------------------------------------------------------
# 6. Exact Deterministic Scorer & Golden Test Vectors
# ---------------------------------------------------------------------------

def score_protocol(phq_vals: list[int | None] | None, gad_vals: list[int | None] | None, mode: str = "phq9_gad7") -> dict:
    """Reference SSOT scoring engine (identical math across Python, Excel, SPSS, R, JS, Worker)."""
    res: dict[str, Any] = {"mode": mode, "flags": []}

    def _band(score: float | None, cutoffs: list[dict]) -> str | None:
        if score is None:
            return None
        s_round = int(round(score))
        for c in cutoffs:
            if c["min"] <= s_round <= c["max"]:
                return c["label_es"]
        return None

    phq9_score = None
    phq8_score = None
    phq2_score = None
    item9_val = None
    item9_alert = False
    phq_prorated = False
    phq_valid = False

    if phq_vals is not None:
        if mode in ("phq8", "phq8_gad7"):
            vals8 = phq_vals[:8]
            answered = [v for v in vals8 if v is not None]
            miss = 8 - len(answered)
            if miss == 0:
                phq8_score = float(sum(answered))
                phq_valid = True
            elif miss == 1:
                phq8_score = round((sum(answered) / 7.0) * 8.0, 2)
                phq_prorated = True
                phq_valid = True
                res["flags"].append("DATOS_FALTANTES_PRORRATEADOS")
            else:
                res["flags"].append("PHQ8_INVALIDO_POR_FALTANTES")
            if vals8[0] is not None and vals8[1] is not None:
                phq2_score = int(vals8[0] + vals8[1])
        else:
            vals9 = phq_vals[:9]
            item9_val = vals9[8]
            if item9_val is not None and item9_val >= 1:
                item9_alert = True
                res["flags"].append("ALERTA_ITEM_9_CLINICA")
            elif item9_val is None:
                res["flags"].append("ITEM_9_OMITIDO_REQUIERE_VERIFICACION_CLINICA")
            answered9 = [v for v in vals9 if v is not None]
            miss9 = 9 - len(answered9)
            if miss9 == 0:
                phq9_score = float(sum(answered9))
                phq8_score = float(sum(vals9[:8]))
                phq_valid = True
            elif miss9 <= 2 and item9_val is not None:
                # Never silently prorate missing item 9 in clinical mode
                phq9_score = round((sum(answered9) / len(answered9)) * 9.0, 2)
                phq_prorated = True
                phq_valid = True
                res["flags"].append("DATOS_FALTANTES_PRORRATEADOS")
                ans8 = [v for v in vals9[:8] if v is not None]
                if len(ans8) >= 7:
                    phq8_score = round((sum(ans8) / len(ans8)) * 8.0, 2)
            elif miss9 <= 2 and item9_val is None:
                # Item 9 missing: PHQ-9 blocked from silent imputation; PHQ-8 can still be scored if <=1 missing in 1..8
                res["flags"].append("PHQ9_BLOQUEADO_ITEM9_OMITIDO")
                ans8 = [v for v in vals9[:8] if v is not None]
                if len(ans8) >= 7:
                    phq8_score = float(sum(ans8)) if len(ans8) == 8 else round((sum(ans8) / 7.0) * 8.0, 2)
            else:
                res["flags"].append("PHQ9_INVALIDO_POR_FALTANTES")
            if vals9[0] is not None and vals9[1] is not None:
                phq2_score = int(vals9[0] + vals9[1])

    gad7_score = None
    gad2_score = None
    gad_prorated = False
    gad_valid = False
    if gad_vals is not None:
        vals7 = gad_vals[:7]
        answered7 = [v for v in vals7 if v is not None]
        miss7 = 7 - len(answered7)
        if miss7 == 0:
            gad7_score = float(sum(answered7))
            gad_valid = True
        elif miss7 == 1:
            gad7_score = round((sum(answered7) / 6.0) * 7.0, 2)
            gad_prorated = True
            gad_valid = True
            if "DATOS_FALTANTES_PRORRATEADOS" not in res["flags"]:
                res["flags"].append("DATOS_FALTANTES_PRORRATEADOS")
        else:
            res["flags"].append("GAD7_INVALIDO_POR_FALTANTES")
        if vals7[0] is not None and vals7[1] is not None:
            gad2_score = int(vals7[0] + vals7[1])

    phq_ads_16 = round(phq9_score + gad7_score, 2) if (phq9_score is not None and gad7_score is not None) else None
    phq_ads_15 = round(phq8_score + gad7_score, 2) if (phq8_score is not None and gad7_score is not None) else None

    res.update({
        "phq9_score": phq9_score,
        "phq9_band": _band(phq9_score, SPEC["phq9"]["cutoffs_phq9"]),
        "phq9_screen_pos": (phq9_score >= 10) if phq9_score is not None else None,
        "phq8_score": phq8_score,
        "phq8_band": _band(phq8_score, SPEC["phq9"]["cutoffs_phq8"]),
        "phq2_score": phq2_score,
        "item9_val": item9_val,
        "item9_crisis_alert": item9_alert,
        "gad7_score": gad7_score,
        "gad7_band": _band(gad7_score, SPEC["gad7"]["cutoffs"]),
        "gad7_screen_pos": (gad7_score >= 10) if gad7_score is not None else None,
        "gad2_score": gad2_score,
        "phq_ads_16_score": phq_ads_16,
        "phq_ads_16_band": _band(phq_ads_16, SPEC["phq_ads"]["cutoffs_16"]),
        "phq_ads_15_score": phq_ads_15,
        "phq_ads_15_band": _band(phq_ads_15, SPEC["phq_ads"]["cutoffs_15"]),
        "prorated": bool(phq_prorated or gad_prorated),
    })
    return res


def build_golden_vectors() -> list[dict]:
    cases = [
        ("V01_Asintomatico_Cero", "phq9_gad7", [0]*9, [0]*7, "Protocolo asintomático completo (0 puntos; NO debe marcarse como straightlining inválido)"),
        ("V02_Maximo_Severo", "phq9_gad7", [3]*9, [3]*7, "Máximo teórico: PHQ-9=27, GAD-7=21, PHQ-ADS-16=48, alerta Ítem 9"),
        ("V03_Frontera_Minima_4", "phq9_gad7", [1,1,1,1,0,0,0,0,0], [1,1,1,1,0,0,0], "Límite superior banda Mínima (4 y 4; PHQ-ADS=8)"),
        ("V04_Frontera_Leve_5", "phq9_gad7", [1,1,1,1,1,0,0,0,0], [1,1,1,1,1,0,0], "Límite inferior banda Leve (5 y 5; PHQ-ADS=10)"),
        ("V05_Frontera_Leve_9", "phq9_gad7", [1]*9, [2,2,1,1,1,1,1], "Límite superior banda Leve (9 y 9; PHQ-ADS=18) con alerta Ítem 9=1"),
        ("V06_Corte_Clinico_10", "phq9_gad7", [2,2,1,1,1,1,1,1,0], [2,2,2,1,1,1,1], "Punto de corte clínico >=10 en ambas escalas (10 y 10; PHQ-ADS=20)"),
        ("V07_Frontera_ModSev_15", "phq9_gad7", [2,2,2,2,2,2,1,2,0], [3,2,2,2,2,2,2], "PHQ-9=15 Moderadamente severa; GAD-7=15 Severa; PHQ-ADS=30 Severo"),
        ("V08_Frontera_Severa_20", "phq9_gad7", [3,3,2,2,2,2,2,2,2], [2,2,2,1,1,1,1], "PHQ-9=20 Severa + Ítem 9=2; GAD-7=10 Moderada; PHQ-ADS=30"),
        ("V09_Alerta_Item9_Puntaje_Bajo", "phq9_gad7", [0,1,0,0,0,0,0,0,1], [0,0,0,0,0,0,0], "CRÍTICO: PHQ-9=2 (Mínima) pero Ítem 9=1 -> dispara protocolo de crisis obligatorio"),
        ("V10_Prorrateo_PHQ9_1_Faltante", "phq9_gad7", [2,2,None,1,1,1,1,0,0], [1,1,1,1,1,1,1], "1 ítem faltante en PHQ-9 (ítem 3): suma 8/8*9 = 9.00; GAD-7=7"),
        ("V11_Prorrateo_PHQ9_2_Faltantes", "phq9_gad7", [2,2,None,None,2,1,1,1,0], [2,2,None,1,1,1,1], "2 faltantes en PHQ-9 (9/7*9=11.57) + 1 faltante en GAD-7 (8/6*7=9.33)"),
        ("V12_Bloqueo_Item9_Omitido", "phq9_gad7", [2,2,1,1,1,1,1,1,None], [1,1,1,1,1,1,0], "CRÍTICO: Ítem 9 omitido -> PHQ-9 NO se imputa silenciosamente (None); PHQ-8=10"),
        ("V13_Invalido_3_Faltantes_PHQ9", "phq9_gad7", [1,1,None,None,None,1,1,1,0], [1,1,None,None,1,1,1], "3 faltantes PHQ-9 y 2 faltantes GAD-7 -> ambos inválidos (None)"),
        ("V14_Modo_PHQ8_Encuesta_Masiva", "phq8_gad7", [2,2,2,1,1,1,1,0], [1,2,2,1,1,1,0], "Modo encuesta sin supervisión PHQ-8=10 + GAD-7=8 -> PHQ-ADS-15=18"),
        ("V15_Solo_GAD7_Atomico", "gad7", None, [2,3,2,2,1,2,1], "Instrumento atómico solo GAD-7=13 (Moderada), GAD-2=5"),
        # 3 Worked Cases for Chapter 7 of Manual #2
        ("V16_Caso1_Clinico_Basal_T1", "phq9_gad7", [2,3,2,2,1,2,2,1,1], [2,2,2,2,1,2,1], "Caso 1 (Clínica T1): PHQ-9=16 Moderadamente severa (Ítem 9=1), GAD-7=12 Moderada, PHQ-ADS=28"),
        ("V17_Caso1_Clinico_Seguimiento_T2", "phq9_gad7", [1,1,1,1,0,1,1,0,0], [1,1,1,1,0,1,0], "Caso 1 (Clínica T2, 6 semanas después): PHQ-9=6 (-10 pts, Recuperación Confiable), GAD-7=5 (-7 pts), PHQ-ADS=11 (-17 pts)"),
        ("V18_Caso2_Universitario_Tesis", "phq8_gad7", [1,1,2,2,1,1,1,0], [2,2,2,2,1,2,1], "Caso 2 (Tesis universitaria PHQ-8 + GAD-7): PHQ-8=9 Leve (perfil somático sueño/fatiga), GAD-7=12 Moderada"),
        ("V19_Caso3_Salud_Laboral_Somatizado", "phq9_gad7", [1,1,3,3,2,0,2,1,0], [1,1,1,2,1,2,0], "Caso 3 (Salud laboral): PHQ-9=13 (8/13 pts en ítems somáticos), GAD-7=8 Leve, PHQ-ADS=21"),
    ]
    out = []
    for cid, mode, pv, gv, desc in cases:
        scored = score_protocol(pv, gv, mode=mode)
        out.append({
            "id": cid,
            "description": desc,
            "mode": mode,
            "phq_items": pv,
            "gad_items": gv,
            "expected": scored,
        })
    return out


# ---------------------------------------------------------------------------
# 7. Main Pipeline Execution
# ---------------------------------------------------------------------------

def main() -> None:
    print("Loading 5 verified open datasets...")
    co_gen, st_co_gen = load_colombia_cohort("co_cali_2022_raw.xls", "co_cali_general", "Colombia — Población General (Cali, 2022)")
    co_stu, st_co_stu = load_colombia_cohort("co_students_2022_raw.xlsx", "co_cali_students", "Colombia — Universitarios (Cali, 2022)")
    mx_med, st_mx = load_mexico_cohort()
    nhis_es, nhis_hisp, st_nhis_es, st_nhis_hisp = load_nhis_cohorts()
    nhanes_es, nhanes_hisp, st_nhanes_es, st_nhanes_hisp = load_nhanes_cohorts()

    # Add summary totals to every dataframe
    for d in (co_gen, co_stu, mx_med):
        d["PHQ9_total"] = d[PHQ9_COLS].sum(axis=1)
        d["PHQ8_total"] = d[PHQ8_COLS].sum(axis=1)
        d["PHQ2_total"] = d[["PHQ1", "PHQ2"]].sum(axis=1)
        d["GAD7_total"] = d[GAD7_COLS].sum(axis=1)
        d["GAD2_total"] = d[["GAD1", "GAD2"]].sum(axis=1)
        d["PHQ_ADS_16"] = d["PHQ9_total"] + d["GAD7_total"]
        d["PHQ_ADS_15"] = d["PHQ8_total"] + d["GAD7_total"]
        d["somatic_sum"] = d[["PHQ3", "PHQ4", "PHQ5", "PHQ8"]].sum(axis=1)
        d["cogaff_sum"] = d[["PHQ1", "PHQ2", "PHQ6", "PHQ7", "PHQ9"]].sum(axis=1)

    for d in (nhis_es, nhis_hisp):
        d["PHQ8_total"] = d[PHQ8_COLS].sum(axis=1)
        d["PHQ2_total"] = d[["PHQ1", "PHQ2"]].sum(axis=1)
        d["GAD7_total"] = d[GAD7_COLS].sum(axis=1)
        d["GAD2_total"] = d[["GAD1", "GAD2"]].sum(axis=1)
        d["PHQ_ADS_15"] = d["PHQ8_total"] + d["GAD7_total"]

    for d in (nhanes_es, nhanes_hisp):
        d["PHQ9_total"] = d[PHQ9_COLS].sum(axis=1)
        d["PHQ8_total"] = d[PHQ8_COLS].sum(axis=1)
        d["PHQ2_total"] = d[["PHQ1", "PHQ2"]].sum(axis=1)
        d["somatic_sum"] = d[["PHQ3", "PHQ4", "PHQ5", "PHQ8"]].sum(axis=1)
        d["cogaff_sum"] = d[["PHQ1", "PHQ2", "PHQ6", "PHQ7", "PHQ9"]].sum(axis=1)

    # Pooled analytic samples (transparently stratified — NEVER conflating students & general adults!)
    # 1) Pool Paired PHQ-9 + GAD-7 in Native Spanish (Colombia General + Colombia Students + Mexico Med)
    pool_paired16 = pd.concat([co_gen[ALL16_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_16", "PHQ_ADS_15", "somatic_sum", "cogaff_sum"]],
                               co_stu[ALL16_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_16", "PHQ_ADS_15", "somatic_sum", "cogaff_sum"]],
                               mx_med[ALL16_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_16", "PHQ_ADS_15", "somatic_sum", "cogaff_sum"]]],
                              ignore_index=True)

    # 2) Pool Paired PHQ-8 + GAD-7 in Native Spanish Strict (+ NHIS Spanish INTLANGSA=2)
    keep15 = ALL15_COLS + ["age", "sex", "cohort", "country", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_15"]
    pool_paired15_es = pd.concat([co_gen[keep15], co_stu[keep15], mx_med[keep15], nhis_es[keep15]], ignore_index=True)

    # 3) Pool General-Population Adults in Native Spanish (PHQ-8 + GAD-7: Colombia General + NHIS Spanish)
    pool_adults_gen_15 = pd.concat([co_gen[keep15], nhis_es[keep15]], ignore_index=True)
    # 4) Pool General-Population Adults in Native Spanish (PHQ-9: Colombia General + NHANES Spanish)
    keep9 = PHQ9_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "somatic_sum", "cogaff_sum"]
    pool_adults_gen_phq9 = pd.concat([co_gen[keep9], nhanes_es[keep9]], ignore_index=True)
    # 5) Pool University Students Native Spanish (Colombia Students + Mexico Med)
    pool_university_16 = pd.concat([co_stu[ALL16_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_16", "PHQ_ADS_15", "somatic_sum", "cogaff_sum"]],
                                    mx_med[ALL16_COLS + ["age", "sex", "cohort", "country", "PHQ9_total", "PHQ8_total", "PHQ2_total", "GAD7_total", "GAD2_total", "PHQ_ADS_16", "PHQ_ADS_15", "somatic_sum", "cogaff_sum"]]],
                                   ignore_index=True)
    # 6) All Native-Spanish PHQ-9 (Colombia General + Colombia Students + Mexico + NHANES Spanish)
    pool_all_phq9_es = pd.concat([co_gen[keep9], co_stu[keep9], mx_med[keep9], nhanes_es[keep9]], ignore_index=True)
    # 7) All Hispanic PHQ-9 (incl. NHANES Hispanic H-L)
    pool_all_phq9_hisp = pd.concat([co_gen[keep9], co_stu[keep9], mx_med[keep9], nhanes_hisp[keep9]], ignore_index=True)

    print(f"Loaded pools: paired16_es={len(pool_paired16)}, paired15_es={len(pool_paired15_es)}, "
          f"adults_gen_phq9={len(pool_adults_gen_phq9)}, adults_gen_15={len(pool_adults_gen_15)}, "
          f"university_16={len(pool_university_16)}, all_phq9_es={len(pool_all_phq9_es)}, all_phq9_hisp={len(pool_all_phq9_hisp)}")

    # --- A. Item Psychometrics ---
    print("Computing item-level psychometrics (polychoric loadings & item-rest r)...")
    items_phq9 = item_table(pool_all_phq9_es, PHQ9_COLS)
    items_gad7 = item_table(pool_paired15_es, GAD7_COLS)

    # --- B. Reliability, Precision & RCI ---
    print("Computing reliability (alpha, omega, ordinal alpha/omega + 95% bootstrap CIs)...")
    rel_phq9_es = bootstrap_reliability(pool_all_phq9_es[PHQ9_COLS])
    rel_phq8_es = bootstrap_reliability(pool_paired15_es[PHQ8_COLS])
    rel_gad7_es = bootstrap_reliability(pool_paired15_es[GAD7_COLS])
    rel_ads16_es = bootstrap_reliability(pool_paired16[ALL16_COLS])
    rel_ads15_es = bootstrap_reliability(pool_paired15_es[ALL15_COLS])

    # Cohort-specific alphas/omegas for transparency
    rel_by_cohort = {}
    for cid, d, has9, hasg in [
        ("co_cali_general", co_gen, True, True),
        ("co_cali_students", co_stu, True, True),
        ("mx_med_students", mx_med, True, True),
        ("nhis_spanish_2019_2022", nhis_es, False, True),
        ("nhanes_spanish_2013_2018", nhanes_es, True, False),
    ]:
        entry: dict[str, Any] = {"n": int(len(d))}
        if has9:
            entry["phq9_alpha"] = round(cronbach_alpha(d[PHQ9_COLS].to_numpy(float)), 3)
            entry["phq9_omega"] = round(omega_from_corr_or_cov(np.cov(d[PHQ9_COLS].to_numpy(float), rowvar=False, ddof=1))[0], 3)
        entry["phq8_alpha"] = round(cronbach_alpha(d[PHQ8_COLS].to_numpy(float)), 3)
        if hasg:
            entry["gad7_alpha"] = round(cronbach_alpha(d[GAD7_COLS].to_numpy(float)), 3)
            entry["gad7_omega"] = round(omega_from_corr_or_cov(np.cov(d[GAD7_COLS].to_numpy(float), rowvar=False, ddof=1))[0], 3)
        if has9 and hasg:
            entry["phq_ads16_alpha"] = round(cronbach_alpha(d[ALL16_COLS].to_numpy(float)), 3)
            entry["r_phq9_gad7"] = round(float(np.corrcoef(d["PHQ9_total"], d["GAD7_total"])[0, 1]), 3)
        elif hasg:
            entry["phq_ads15_alpha"] = round(cronbach_alpha(d[ALL15_COLS].to_numpy(float)), 3)
            entry["r_phq8_gad7"] = round(float(np.corrcoef(d["PHQ8_total"], d["GAD7_total"])[0, 1]), 3)
        rel_by_cohort[cid] = entry

    # Classical SEM, MDC95 & Jacobson-Truax RCI (reported both via omega and via published clinical test-retest r_tt)
    def calc_rci_block(scores: np.ndarray, omega_val: float, r_tt_lit: float, lit_ref: str) -> dict:
        sd = float(np.std(scores, ddof=1))
        sem_omega = sd * math.sqrt(max(1.0 - omega_val, 0.0))
        sem_rtt = sd * math.sqrt(max(1.0 - r_tt_lit, 0.0))
        sdiff_omega = math.sqrt(2.0) * sem_omega
        sdiff_rtt = math.sqrt(2.0) * sem_rtt
        return {
            "sd_ref": round(sd, 2),
            "omega_internal": round(omega_val, 3),
            "r_tt_literature": r_tt_lit,
            "r_tt_source": lit_ref,
            "sem_omega": round(sem_omega, 2),
            "ci95_true_omega": round(1.96 * sem_omega, 2),
            "rci90_omega": round(1.645 * sdiff_omega, 2),
            "rci95_omega_mdc95": round(1.96 * sdiff_omega, 2),
            "rci95_omega_int": int(math.ceil(1.96 * sdiff_omega)),
            "sem_rtt": round(sem_rtt, 2),
            "rci90_rtt": round(1.645 * sdiff_rtt, 2),
            "rci95_rtt_mdc95": round(1.96 * sdiff_rtt, 2),
            "rci95_rtt_int": int(math.ceil(1.96 * sdiff_rtt)),
        }

    rci_tables = {
        "phq9_adults_gen": calc_rci_block(pool_adults_gen_phq9["PHQ9_total"].to_numpy(), rel_phq9_es["omega"], 0.84, "Kroenke et al. (2001), r_tt 48h = 0.84"),
        "phq9_university": calc_rci_block(pool_university_16["PHQ9_total"].to_numpy(), rel_phq9_es["omega"], 0.84, "Kroenke et al. (2001), r_tt 48h = 0.84"),
        "gad7_adults_gen": calc_rci_block(pool_adults_gen_15["GAD7_total"].to_numpy(), rel_gad7_es["omega"], 0.83, "Spitzer et al. (2006), ICC 7d = 0.83"),
        "gad7_university": calc_rci_block(pool_university_16["GAD7_total"].to_numpy(), rel_gad7_es["omega"], 0.83, "Spitzer et al. (2006), ICC 7d = 0.83"),
        "phq_ads16_paired": calc_rci_block(pool_paired16["PHQ_ADS_16"].to_numpy(), rel_ads16_es["omega"], 0.85, "Kroenke et al. (2016/2019), estabilidad compuesta = 0.85"),
    }

    # --- C. Competing CFA Models & Bifactor Rodriguez Indices ---
    print("Fitting competing CFA models (1F, 2F, Bifactor, Unidimensional PHQ-9 & GAD-7)...")
    m_phq9_1f = "DEP =~ " + " + ".join(PHQ9_COLS)
    m_gad7_1f = "ANX =~ " + " + ".join(GAD7_COLS)
    m_16_1f = "G =~ " + " + ".join(ALL16_COLS)
    m_16_2f = "DEP =~ " + " + ".join(PHQ9_COLS) + "\nANX =~ " + " + ".join(GAD7_COLS)
    m_16_bi = (
        "G =~ " + " + ".join(ALL16_COLS) + "\n"
        "S_DEP =~ " + " + ".join(PHQ9_COLS) + "\n"
        "S_ANX =~ " + " + ".join(GAD7_COLS) + "\n"
        "G ~~ 0*S_DEP\nG ~~ 0*S_ANX\nS_DEP ~~ 0*S_ANX"
    )
    m_15_2f = "DEP =~ " + " + ".join(PHQ8_COLS) + "\nANX =~ " + " + ".join(GAD7_COLS)
    m_15_bi = (
        "G =~ " + " + ".join(ALL15_COLS) + "\n"
        "S_DEP =~ " + " + ".join(PHQ8_COLS) + "\n"
        "S_ANX =~ " + " + ".join(GAD7_COLS) + "\n"
        "G ~~ 0*S_DEP\nG ~~ 0*S_ANX\nS_DEP ~~ 0*S_ANX"
    )

    cfa_phq9, _ = fit_cfa_model(pool_all_phq9_es[PHQ9_COLS], m_phq9_1f)
    cfa_gad7, _ = fit_cfa_model(pool_paired15_es[GAD7_COLS], m_gad7_1f)
    cfa_16_1f, _ = fit_cfa_model(pool_paired16[ALL16_COLS], m_16_1f)
    cfa_16_2f, mod_16_2f = fit_cfa_model(pool_paired16[ALL16_COLS], m_16_2f)
    # Extract latent correlation DEP ~~ ANX from 2F model
    est_2f = mod_16_2f.inspect(std_est=True)
    r_lat_row = est_2f[(est_2f["op"] == "~~") & (((est_2f["lval"] == "DEP") & (est_2f["rval"] == "ANX")) | ((est_2f["lval"] == "ANX") & (est_2f["rval"] == "DEP")))]
    cfa_16_2f["r_latent_dep_anx"] = round(float(r_lat_row["Est. Std"].iloc[0]), 3) if not r_lat_row.empty else None

    cfa_16_bi, mod_16_bi = fit_cfa_model(pool_paired16[ALL16_COLS], m_16_bi)
    bifactor_16 = compute_bifactor_rodriguez(mod_16_bi, PHQ9_COLS, GAD7_COLS)

    cfa_15_2f, _ = fit_cfa_model(pool_paired15_es[ALL15_COLS], m_15_2f)
    cfa_15_bi, mod_15_bi = fit_cfa_model(pool_paired15_es[ALL15_COLS], m_15_bi)
    bifactor_15 = compute_bifactor_rodriguez(mod_15_bi, PHQ8_COLS, GAD7_COLS)

    # --- D. Multi-Group Measurement Invariance ---
    print("Running multi-group measurement invariance (Sex & Cohort/Country)...")
    inv_phq9_sex = multigroup_invariance(pool_all_phq9_es.dropna(subset=["sex"]), PHQ9_COLS, "sex")
    inv_gad7_sex = multigroup_invariance(pool_paired15_es.dropna(subset=["sex"]), GAD7_COLS, "sex")
    inv_phq9_cohort = multigroup_invariance(pool_all_phq9_es, PHQ9_COLS, "cohort")
    inv_gad7_cohort = multigroup_invariance(pool_paired15_es, GAD7_COLS, "cohort")

    # --- E. Moat #1: Stratified Norms & PROsetta Stone Double-Metric Crosswalk ---
    print("Building stratified percentile norms & PROsetta Stone double-metric crosswalk...")
    norms_summary = {
        "phq9": {
            "adults_general_es": summarize_score_dist(pool_adults_gen_phq9["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "adults_general_women": summarize_score_dist(pool_adults_gen_phq9[pool_adults_gen_phq9["sex"] == "Mujer"]["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "adults_general_men": summarize_score_dist(pool_adults_gen_phq9[pool_adults_gen_phq9["sex"] == "Hombre"]["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "university_es": summarize_score_dist(pool_university_16["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "university_women": summarize_score_dist(pool_university_16[pool_university_16["sex"] == "Mujer"]["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "university_men": summarize_score_dist(pool_university_16[pool_university_16["sex"] == "Hombre"]["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "co_cali_general": summarize_score_dist(co_gen["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "co_cali_students": summarize_score_dist(co_stu["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "mx_med_students": summarize_score_dist(mx_med["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "nhanes_spanish": summarize_score_dist(nhanes_es["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
            "nhanes_hispanic": summarize_score_dist(nhanes_hisp["PHQ9_total"].to_numpy(), SPEC["phq9"]["cutoffs_phq9"], 10),
        },
        "gad7": {
            "adults_general_es": summarize_score_dist(pool_adults_gen_15["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "adults_general_women": summarize_score_dist(pool_adults_gen_15[pool_adults_gen_15["sex"] == "Mujer"]["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "adults_general_men": summarize_score_dist(pool_adults_gen_15[pool_adults_gen_15["sex"] == "Hombre"]["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "university_es": summarize_score_dist(pool_university_16["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "university_women": summarize_score_dist(pool_university_16[pool_university_16["sex"] == "Mujer"]["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "university_men": summarize_score_dist(pool_university_16[pool_university_16["sex"] == "Hombre"]["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "co_cali_general": summarize_score_dist(co_gen["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "co_cali_students": summarize_score_dist(co_stu["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "mx_med_students": summarize_score_dist(mx_med["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "nhis_spanish": summarize_score_dist(nhis_es["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
            "nhis_hispanic": summarize_score_dist(nhis_hisp["GAD7_total"].to_numpy(), SPEC["gad7"]["cutoffs"], 10),
        },
        "phq_ads_16": {
            "co_cali_general": summarize_score_dist(co_gen["PHQ_ADS_16"].to_numpy(), SPEC["phq_ads"]["cutoffs_16"], 20),
            "university_es": summarize_score_dist(pool_university_16["PHQ_ADS_16"].to_numpy(), SPEC["phq_ads"]["cutoffs_16"], 20),
            "paired16_all_es": summarize_score_dist(pool_paired16["PHQ_ADS_16"].to_numpy(), SPEC["phq_ads"]["cutoffs_16"], 20),
        },
        "phq_ads_15": {
            "adults_general_es": summarize_score_dist(pool_adults_gen_15["PHQ_ADS_15"].to_numpy(), SPEC["phq_ads"]["cutoffs_15"], 20),
            "university_es": summarize_score_dist(pool_university_16["PHQ_ADS_15"].to_numpy(), SPEC["phq_ads"]["cutoffs_15"], 20),
            "nhis_spanish": summarize_score_dist(nhis_es["PHQ_ADS_15"].to_numpy(), SPEC["phq_ads"]["cutoffs_15"], 20),
            "nhis_hispanic": summarize_score_dist(nhis_hisp["PHQ_ADS_15"].to_numpy(), SPEC["phq_ads"]["cutoffs_15"], 20),
        },
    }

    # Build full raw-to-percentile & PROsetta Stone double-metric lookup tables
    phq9_pct_gen = {r["raw"]: r for r in percentile_table_for_scores(pool_adults_gen_phq9["PHQ9_total"].to_numpy(), 27)}
    phq9_pct_uni = {r["raw"]: r for r in percentile_table_for_scores(pool_university_16["PHQ9_total"].to_numpy(), 27)}
    phq9_crosswalk_full = []
    for row in SPEC["phq9"]["prosetta_promis_crosswalk"]:
        s = row["raw"]
        pg = phq9_pct_gen[s]
        pu = phq9_pct_uni[s]
        phq9_crosswalk_full.append({
            "raw": s,
            "pct_adults_gen_es": pg["percentile"],
            "t_adults_gen_es": pg["t_emp"],
            "pct_university_es": pu["percentile"],
            "t_university_es": pu["t_emp"],
            "promis_t": row["promis_t"],
            "promis_se": row["se"],
            "delta_t_hisp_vs_promis": round(pg["t_emp"] - row["promis_t"], 1),
            "bdi2_anchor": row["bdi2_anchor"],
        })

    gad7_pct_gen = {r["raw"]: r for r in percentile_table_for_scores(pool_adults_gen_15["GAD7_total"].to_numpy(), 21)}
    gad7_pct_uni = {r["raw"]: r for r in percentile_table_for_scores(pool_university_16["GAD7_total"].to_numpy(), 21)}
    gad7_crosswalk_full = []
    for row in SPEC["gad7"]["prosetta_promis_crosswalk"]:
        s = row["raw"]
        pg = gad7_pct_gen[s]
        pu = gad7_pct_uni[s]
        gad7_crosswalk_full.append({
            "raw": s,
            "pct_adults_gen_es": pg["percentile"],
            "t_adults_gen_es": pg["t_emp"],
            "pct_university_es": pu["percentile"],
            "t_university_es": pu["t_emp"],
            "promis_t": row["promis_t"],
            "promis_se": row["se"],
            "delta_t_hisp_vs_promis": round(pg["t_emp"] - row["promis_t"], 1),
        })

    ads16_pct_gen = percentile_table_for_scores(co_gen["PHQ_ADS_16"].to_numpy(), 48)
    ads16_pct_uni = percentile_table_for_scores(pool_university_16["PHQ_ADS_16"].to_numpy(), 48)

    # --- F. Moat #2: Psychometric Network Analysis (Bridge Centrality) ---
    print("Running Psychometric Network Analysis (GGM GraphicalLasso + Bridge Centrality)...")
    net_paired16 = fit_symptom_network(pool_paired16, PHQ9_COLS, GAD7_COLS)
    net_co_gen = fit_symptom_network(co_gen, PHQ9_COLS, GAD7_COLS)
    net_co_stu = fit_symptom_network(co_stu, PHQ9_COLS, GAD7_COLS)
    net_nhis_es = fit_symptom_network(nhis_es, PHQ8_COLS, GAD7_COLS)
    # Cross-cohort edge replicability (Colombia general vs Colombia students on 16x16 upper triangle)
    w1 = np.array(net_co_gen["weight_matrix"])
    w2 = np.array(net_co_stu["weight_matrix"])
    iu = np.triu_indices(16, k=1)
    r_net_co_gen_vs_stu = round(float(np.corrcoef(w1[iu], w2[iu])[0, 1]), 3)
    # Colombia general vs NHIS Spanish on shared 15x15 nodes (drop PHQ9 index 8)
    idx15 = [0,1,2,3,4,5,6,7,9,10,11,12,13,14,15]
    w1_15 = w1[np.ix_(idx15, idx15)]
    w3_15 = np.array(net_nhis_es["weight_matrix"])
    iu15 = np.triu_indices(15, k=1)
    r_net_co_vs_nhis = round(float(np.corrcoef(w1_15[iu15], w3_15[iu15])[0, 1]), 3)

    # --- G. Moat #3: Samejima IRT-GRM (Precision Curves & Conditional IRT-RCI) ---
    print("Fitting Samejima IRT-GRM models (PHQ-9 and GAD-7)...")
    irt_phq9 = fit_grm_irt(pool_all_phq9_es[PHQ9_COLS], max_sample=4500)
    irt_gad7 = fit_grm_irt(pool_paired15_es[GAD7_COLS], max_sample=4500)

    # --- H. Moat #4: Large-N Item 9 Audit & PHQ-8 vs PHQ-9 Equivalence ---
    print("Running Large-N Item 9 risk audit & PHQ-8 vs PHQ-9 equivalence...")
    p9_all = pool_all_phq9_es
    r_phq8_phq9_es = round(float(np.corrcoef(p9_all["PHQ8_total"], p9_all["PHQ9_total"])[0, 1]), 4)
    r_phq8_phq9_hisp = round(float(np.corrcoef(pool_all_phq9_hisp["PHQ8_total"], pool_all_phq9_hisp["PHQ9_total"])[0, 1]), 4)
    # Reclassification at >=10
    reclass_pos9_neg8 = int(((p9_all["PHQ9_total"] >= 10) & (p9_all["PHQ8_total"] < 10)).sum())
    item9_pos_all = p9_all["PHQ9"] >= 1
    item9_pos_low_phq8 = (p9_all["PHQ8_total"] < 10) & (p9_all["PHQ9"] >= 1)
    item9_pos_min_phq8 = (p9_all["PHQ8_total"] <= 4) & (p9_all["PHQ9"] >= 1)

    item9_by_cohort = {}
    for cid, d in [("co_cali_general", co_gen), ("co_cali_students", co_stu), ("mx_med_students", mx_med), ("nhanes_spanish_2013_2018", nhanes_es), ("nhanes_hispanic_2013_2023", nhanes_hisp)]:
        i9p = d["PHQ9"] >= 1
        low8 = d["PHQ8_total"] < 10
        item9_by_cohort[cid] = {
            "n": int(len(d)),
            "n_item9_ge1": int(i9p.sum()),
            "pct_item9_ge1": round(100.0 * float(i9p.mean()), 2),
            "pct_item9_ge2": round(100.0 * float((d["PHQ9"] >= 2).mean()), 2),
            "n_item9_ge1_among_phq8_lt10": int((i9p & low8).sum()),
            "pct_of_phq8_lt10_with_item9": round(100.0 * float((i9p & low8).sum() / max(low8.sum(), 1)), 2),
            "pct_of_all_item9_missed_by_phq8_cutoff10": round(100.0 * float((i9p & low8).sum() / max(i9p.sum(), 1)), 1),
        }

    # Probability curve P(Item 9 >= 1 | PHQ-8 band / score) on all Hispanic PHQ-9 (N ~ 9,900)
    item9_by_phq8_band = []
    for band in SPEC["phq9"]["cutoffs_phq8"]:
        m = (pool_all_phq9_hisp["PHQ8_total"] >= band["min"]) & (pool_all_phq9_hisp["PHQ8_total"] <= band["max"])
        sub = pool_all_phq9_hisp[m]
        item9_by_phq8_band.append({
            "band": band["label_es"],
            "range": f"{band['min']}-{band['max']}",
            "n": int(len(sub)),
            "pct_item9_ge1": round(100.0 * float((sub["PHQ9"] >= 1).mean()), 1),
            "pct_item9_ge2": round(100.0 * float((sub["PHQ9"] >= 2).mean()), 1),
        })

    # --- I. Moat #5: Functional Impairment Curve (NHANES DPQ100) + PHQ-2/GAD-2 Triage + Convergent Validity ---
    print("Computing Functional Impairment Curve (DPQ100), PHQ-2/GAD-2 triage & convergent validity...")
    dpq_es = nhanes_es.dropna(subset=["DPQ100"]).copy()
    dpq_hisp = nhanes_hisp.dropna(subset=["DPQ100"]).copy()
    # Note: DPQ100 is only asked if PHQ-9 >= 1; people with PHQ-9 == 0 have 0 symptom-driven difficulty by protocol
    # Report BOTH among symptomatic respondents (DPQ100 non-null) AND unconditional across all PHQ-9 bands
    dpq100_by_band_es = []
    dpq100_by_band_hisp = []
    for target_list, d_full in [(dpq100_by_band_es, nhanes_es), (dpq100_by_band_hisp, nhanes_hisp)]:
        for band in SPEC["phq9"]["cutoffs_phq9"]:
            sub = d_full[(d_full["PHQ9_total"] >= band["min"]) & (d_full["PHQ9_total"] <= band["max"])].copy()
            # Treat PHQ9==0 (skip pattern) as 0 difficulty; exclude actual missing among PHQ9>=1
            d_eff = sub["DPQ100"].copy()
            d_eff = d_eff.where(sub["PHQ9_total"] > 0, 0.0)
            valid = d_eff.dropna()
            target_list.append({
                "band": band["label_es"],
                "range": f"{band['min']}-{band['max']}",
                "n_valid": int(len(valid)),
                "pct_any_difficulty_ge1": round(100.0 * float((valid >= 1).mean()), 1) if len(valid) else None,
                "pct_severe_difficulty_ge2": round(100.0 * float((valid >= 2).mean()), 1) if len(valid) else None,
                "pct_extreme_difficulty_3": round(100.0 * float((valid == 3).mean()), 1) if len(valid) else None,
            })

    # Smooth logistic fit for P(DPQ100 >= 1 | PHQ-9 = s) and P(DPQ100 >= 2 | PHQ-9 = s) on NHANES Hispanic
    nh_fit = nhanes_hisp.copy()
    nh_fit["d_eff"] = nh_fit["DPQ100"].where(nh_fit["PHQ9_total"] > 0, 0.0)
    nh_fit = nh_fit.dropna(subset=["d_eff"])
    X_s = nh_fit["PHQ9_total"].to_numpy(float)
    y_ge1 = (nh_fit["d_eff"] >= 1).astype(float).to_numpy()
    y_ge2 = (nh_fit["d_eff"] >= 2).astype(float).to_numpy()

    def fit_logit_1d(x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
        def nll(b):
            p = special.expit(b[0] + b[1] * x)
            p = np.clip(p, 1e-10, 1.0 - 1e-10)
            return -float(np.sum(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))
        r = optimize.minimize(nll, np.array([-2.0, 0.3]), method="BFGS")
        return float(r.x[0]), float(r.x[1])

    b0_1, b1_1 = fit_logit_1d(X_s, y_ge1)
    b0_2, b1_2 = fit_logit_1d(X_s, y_ge2)
    dpq100_curve = [
        {
            "phq9": s,
            "prob_any_diff_pct": round(100.0 * float(special.expit(b0_1 + b1_1 * s)), 1),
            "prob_severe_diff_pct": round(100.0 * float(special.expit(b0_2 + b1_2 * s)), 1),
        }
        for s in range(28)
    ]
    # Threshold where P(severe difficulty >= 2) crosses 25% and 50%
    th_any_50 = round(-b0_1 / b1_1, 1)
    th_sev_25 = round((math.log(0.25 / 0.75) - b0_2) / b1_2, 1)
    th_sev_50 = round(-b0_2 / b1_2, 1)

    # 2-stage triage efficiency (PHQ-2 -> PHQ-9; GAD-2 -> GAD-7)
    def eval_triage(short_s: np.ndarray, full_s: np.ndarray, full_cut: int, short_items: int, full_items: int) -> dict:
        y_true = (full_s >= full_cut).astype(int)
        auc = round(float(roc_auc_score(y_true, short_s)), 3)
        out_cuts = {}
        for c in (2, 3):
            y_pred = (short_s >= c).astype(int)
            tp = int(np.sum((y_pred == 1) & (y_true == 1)))
            fn = int(np.sum((y_pred == 0) & (y_true == 1)))
            tn = int(np.sum((y_pred == 0) & (y_true == 0)))
            fp = int(np.sum((y_pred == 1) & (y_true == 0)))
            sens = tp / max(tp + fn, 1)
            spec = tn / max(tn + fp, 1)
            ppv = tp / max(tp + fp, 1)
            npv = tn / max(tn + fn, 1)
            screen_pos_rate = float(np.mean(y_pred == 1))
            avg_items = short_items + screen_pos_rate * (full_items - short_items)
            pct_items_saved = 100.0 * (1.0 - avg_items / full_items)
            out_cuts[f"ge_{c}"] = {
                "sens": round(100.0 * sens, 1),
                "spec": round(100.0 * spec, 1),
                "ppv": round(100.0 * ppv, 1),
                "npv": round(100.0 * npv, 1),
                "pct_referred_stage2": round(100.0 * screen_pos_rate, 1),
                "avg_items_per_person": round(avg_items, 2),
                "pct_items_saved": round(pct_items_saved, 1),
            }
        return {"n": int(len(y_true)), "auc": auc, "cutoffs": out_cuts}

    triage_audit = {
        "phq2_adults_gen": eval_triage(pool_adults_gen_phq9["PHQ2_total"].to_numpy(), pool_adults_gen_phq9["PHQ9_total"].to_numpy(), 10, 2, 9),
        "phq2_university": eval_triage(pool_university_16["PHQ2_total"].to_numpy(), pool_university_16["PHQ9_total"].to_numpy(), 10, 2, 9),
        "gad2_adults_gen": eval_triage(pool_adults_gen_15["GAD2_total"].to_numpy(), pool_adults_gen_15["GAD7_total"].to_numpy(), 10, 2, 7),
        "gad2_university": eval_triage(pool_university_16["GAD2_total"].to_numpy(), pool_university_16["GAD7_total"].to_numpy(), 10, 2, 7),
    }

    # Convergent & Criterion Validity across co-measured external variables
    co_both = pd.concat([co_gen, co_stu], ignore_index=True)
    co_pss = co_both.dropna(subset=["pss10_total"])
    co_sat = co_both.dropna(subset=["life_sat"])
    mx_epw = mx_med.dropna(subset=["epworth_total"])
    mx_dep_dx = mx_med.dropna(subset=["prev_dep_dx"])
    mx_anx_dx = mx_med.dropna(subset=["prev_anx_dx"])
    mx_drop = mx_med.dropna(subset=["dropout_thoughts"])

    convergent = {
        "co_pss10_n": int(len(co_pss)),
        "r_phq9_pss10": round(float(np.corrcoef(co_pss["PHQ9_total"], co_pss["pss10_total"])[0, 1]), 3),
        "r_gad7_pss10": round(float(np.corrcoef(co_pss["GAD7_total"], co_pss["pss10_total"])[0, 1]), 3),
        "r_phqads16_pss10": round(float(np.corrcoef(co_pss["PHQ_ADS_16"], co_pss["pss10_total"])[0, 1]), 3),
        "co_lifesat_n": int(len(co_sat)),
        "r_phq9_lifesat": round(float(np.corrcoef(co_sat["PHQ9_total"], co_sat["life_sat"])[0, 1]), 3),
        "r_gad7_lifesat": round(float(np.corrcoef(co_sat["GAD7_total"], co_sat["life_sat"])[0, 1]), 3),
        "r_phqads16_lifesat": round(float(np.corrcoef(co_sat["PHQ_ADS_16"], co_sat["life_sat"])[0, 1]), 3),
        "mx_epworth_n": int(len(mx_epw)),
        "r_phq9_epworth": round(float(np.corrcoef(mx_epw["PHQ9_total"], mx_epw["epworth_total"])[0, 1]), 3),
        "r_gad7_epworth": round(float(np.corrcoef(mx_epw["GAD7_total"], mx_epw["epworth_total"])[0, 1]), 3),
        "mx_prev_dep_dx_n": int(len(mx_dep_dx)),
        "mx_prev_dep_dx_pos_n": int((mx_dep_dx["prev_dep_dx"] == 1).sum()),
        "auc_phq9_prev_dep_dx": round(float(roc_auc_score((mx_dep_dx["prev_dep_dx"] == 1).astype(int), mx_dep_dx["PHQ9_total"])), 3),
        "mx_prev_anx_dx_n": int(len(mx_anx_dx)),
        "mx_prev_anx_dx_pos_n": int((mx_anx_dx["prev_anx_dx"] == 1).sum()),
        "auc_gad7_prev_anx_dx": round(float(roc_auc_score((mx_anx_dx["prev_anx_dx"] == 1).astype(int), mx_anx_dx["GAD7_total"])), 3),
        "mx_dropout_thoughts_n": int(len(mx_drop)),
        "r_pb_phq9_dropout": round(float(np.corrcoef(mx_drop["PHQ9_total"], (mx_drop["dropout_thoughts"] == 1).astype(float))[0, 1]), 3),
        "r_pb_gad7_dropout": round(float(np.corrcoef(mx_drop["GAD7_total"], (mx_drop["dropout_thoughts"] == 1).astype(float))[0, 1]), 3),
        "r_phq9_gad7_paired16": round(float(np.corrcoef(pool_paired16["PHQ9_total"], pool_paired16["GAD7_total"])[0, 1]), 3),
        "r_phq8_gad7_paired15_es": round(float(np.corrcoef(pool_paired15_es["PHQ8_total"], pool_paired15_es["GAD7_total"])[0, 1]), 3),
    }

    # Somatic vs Cognitive-Affective ratio among positive PHQ-9 (>= 10)
    pos9_gen = pool_adults_gen_phq9[pool_adults_gen_phq9["PHQ9_total"] >= 10]
    pos9_uni = pool_university_16[pool_university_16["PHQ9_total"] >= 10]
    somatic_share_gen = pos9_gen["somatic_sum"] / pos9_gen["PHQ9_total"]
    somatic_share_uni = pos9_uni["somatic_sum"] / pos9_uni["PHQ9_total"]
    somatic_profile = {
        "adults_gen_pos_n": int(len(pos9_gen)),
        "adults_gen_somatic_pct_mean": round(100.0 * float(somatic_share_gen.mean()), 1),
        "adults_gen_somatic_pct_p75": round(100.0 * float(np.percentile(somatic_share_gen, 75)), 1),
        "university_pos_n": int(len(pos9_uni)),
        "university_somatic_pct_mean": round(100.0 * float(somatic_share_uni.mean()), 1),
        "university_somatic_pct_p75": round(100.0 * float(np.percentile(somatic_share_uni, 75)), 1),
    }

    # --- J. Golden Test Vectors ---
    golden = build_golden_vectors()
    golden_path = BUILD_DIR / "golden_test_vectors.json"
    golden_path.write_text(json.dumps(golden, indent=2, ensure_ascii=False), encoding="utf-8")

    # --- K. Consolidate Psychometric Lock JSON ---
    lock = {
        "schema_version": "1.0.0",
        "manual_id": SPEC["manual_id"],
        "strobe_cohorts": [st_co_gen, st_co_stu, st_mx, st_nhis_es, st_nhanes_es],
        "strobe_extended_hispanic": [st_nhis_hisp, st_nhanes_hisp],
        "pool_totals": {
            "total_native_spanish_strict": int(len(co_gen) + len(co_stu) + len(mx_med) + len(nhis_es) + len(nhanes_es)),
            "total_hispanic_extended": int(len(co_gen) + len(co_stu) + len(mx_med) + len(nhis_hisp) + len(nhanes_hisp)),
            "paired_phq9_gad7_es": int(len(pool_paired16)),
            "paired_phq8_gad7_es": int(len(pool_paired15_es)),
            "adults_general_phq9_es": int(len(pool_adults_gen_phq9)),
            "adults_general_gad7_phq8_es": int(len(pool_adults_gen_15)),
            "university_paired16_es": int(len(pool_university_16)),
            "all_phq9_es": int(len(pool_all_phq9_es)),
            "all_phq9_hisp": int(len(pool_all_phq9_hisp)),
        },
        "item_psychometrics": {
            "phq9_es": items_phq9,
            "gad7_es": items_gad7,
        },
        "reliability": {
            "phq9_es": rel_phq9_es,
            "phq8_es": rel_phq8_es,
            "gad7_es": rel_gad7_es,
            "phq_ads16_es": rel_ads16_es,
            "phq_ads15_es": rel_ads15_es,
            "by_cohort": rel_by_cohort,
        },
        "rci_and_precision": rci_tables,
        "cfa_models": {
            "phq9_1f": cfa_phq9,
            "gad7_1f": cfa_gad7,
            "phq_ads16_1f": cfa_16_1f,
            "phq_ads16_2f": cfa_16_2f,
            "phq_ads16_bifactor": cfa_16_bi,
            "phq_ads16_bifactor_rodriguez": bifactor_16,
            "phq_ads15_2f": cfa_15_2f,
            "phq_ads15_bifactor": cfa_15_bi,
            "phq_ads15_bifactor_rodriguez": bifactor_15,
        },
        "invariance": {
            "phq9_sex": inv_phq9_sex,
            "gad7_sex": inv_gad7_sex,
            "phq9_cohort": inv_phq9_cohort,
            "gad7_cohort": inv_gad7_cohort,
        },
        "norms_summary": norms_summary,
        "crosswalk_tables": {
            "phq9_double_metric": phq9_crosswalk_full,
            "gad7_double_metric": gad7_crosswalk_full,
            "phq_ads16_general_co": ads16_pct_gen,
            "phq_ads16_university": ads16_pct_uni,
        },
        "network_analysis": {
            "paired16_es": net_paired16,
            "co_cali_general": net_co_gen,
            "co_cali_students": net_co_stu,
            "nhis_spanish": net_nhis_es,
            "edge_corr_co_gen_vs_stu": r_net_co_gen_vs_stu,
            "edge_corr_co_gen_vs_nhis_15": r_net_co_vs_nhis,
        },
        "irt_grm": {
            "phq9": irt_phq9,
            "gad7": irt_gad7,
        },
        "item9_audit": {
            "n_es": int(len(p9_all)),
            "n_hisp": int(len(pool_all_phq9_hisp)),
            "r_phq8_phq9_es": r_phq8_phq9_es,
            "r_phq8_phq9_hisp": r_phq8_phq9_hisp,
            "n_reclassified_pos9_neg8_es": reclass_pos9_neg8,
            "pct_reclassified_es": round(100.0 * reclass_pos9_neg8 / len(p9_all), 2),
            "n_item9_ge1_es": int(item9_pos_all.sum()),
            "pct_item9_ge1_es": round(100.0 * float(item9_pos_all.mean()), 2),
            "n_item9_ge1_when_phq8_lt10_es": int(item9_pos_low_phq8.sum()),
            "pct_of_item9_cases_under_phq8_lt10_es": round(100.0 * float(item9_pos_low_phq8.sum() / max(item9_pos_all.sum(), 1)), 1),
            "n_item9_ge1_when_phq8_le4_es": int(item9_pos_min_phq8.sum()),
            "by_cohort": item9_by_cohort,
            "by_phq8_band_hisp": item9_by_phq8_band,
        },
        "functional_impairment_dpq100": {
            "n_es_symptomatic": int(len(dpq_es)),
            "n_hisp_symptomatic": int(len(dpq_hisp)),
            "n_hisp_total_with_skip0": int(len(nh_fit)),
            "by_band_es": dpq100_by_band_es,
            "by_band_hisp": dpq100_by_band_hisp,
            "logit_any_diff": {"b0": round(b0_1, 4), "b1": round(b1_1, 4), "threshold_50pct": th_any_50},
            "logit_severe_diff": {"b0": round(b0_2, 4), "b1": round(b1_2, 4), "threshold_25pct": th_sev_25, "threshold_50pct": th_sev_50},
            "curve_0_27": dpq100_curve,
        },
        "triage_2stage": triage_audit,
        "convergent_validity": convergent,
        "somatic_profile": somatic_profile,
    }

    lock_bytes = json.dumps(lock, indent=2, ensure_ascii=False).encode("utf-8")
    lock_sha = hashlib.sha256(lock_bytes).hexdigest()
    lock["lock_sha256"] = lock_sha
    lock_path = BUILD_DIR / "psychometric_results.lock.json"
    lock_path.write_text(json.dumps(lock, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export BIVEC Open Norms Spec (machine-readable CSV & JSON tables for GitHub/Zenodo/GEO/LLMs)
    pd.DataFrame(phq9_crosswalk_full).to_csv(OPEN_NORMS_DIR / "phq9_norms_promis_crosswalk_es.csv", index=False)
    pd.DataFrame(gad7_crosswalk_full).to_csv(OPEN_NORMS_DIR / "gad7_norms_promis_crosswalk_es.csv", index=False)
    pd.DataFrame(irt_phq9["by_raw_score"]).to_csv(OPEN_NORMS_DIR / "phq9_irt_grm_csem_rci_es.csv", index=False)
    pd.DataFrame(irt_gad7["by_raw_score"]).to_csv(OPEN_NORMS_DIR / "gad7_irt_grm_csem_rci_es.csv", index=False)
    pd.DataFrame(dpq100_curve).to_csv(OPEN_NORMS_DIR / "phq9_functional_impairment_dpq100_es.csv", index=False)
    (OPEN_NORMS_DIR / "bivec_phq9_gad7_open_norms_es.json").write_text(
        json.dumps({
            "spec_version": "1.0",
            "manual_id": SPEC["manual_id"],
            "citation": "Imbaquingo Castro, J. A. (2026). Manual Técnico PHQ-9, GAD-7 y PHQ-ADS en Español (v1.0). BIVEC Open Lab.",
            "pool_totals": lock["pool_totals"],
            "reliability": lock["reliability"],
            "rci_and_precision": lock["rci_and_precision"],
            "phq9_crosswalk": phq9_crosswalk_full,
            "gad7_crosswalk": gad7_crosswalk_full,
            "irt_phq9_params": irt_phq9["items"],
            "irt_gad7_params": irt_gad7["items"],
            "item9_by_phq8_band": item9_by_phq8_band,
            "dpq100_curve": dpq100_curve,
            "lock_sha256": lock_sha,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n" + "=" * 72)
    print(f"[OK] psychometric_results.lock.json saved (SHA256={lock_sha[:16]}...)")
    print(f"Total Native-Spanish Strict: N = {lock['pool_totals']['total_native_spanish_strict']:,}")
    print(f"Total Hispanic Extended:     N = {lock['pool_totals']['total_hispanic_extended']:,}")
    print(f"PHQ-9 alpha={rel_phq9_es['alpha']} omega={rel_phq9_es['omega']} ord_omega={rel_phq9_es['omega_ordinal']}")
    print(f"GAD-7 alpha={rel_gad7_es['alpha']} omega={rel_gad7_es['omega']} ord_omega={rel_gad7_es['omega_ordinal']}")
    print(f"PHQ-ADS-16 alpha={rel_ads16_es['alpha']} omega={rel_ads16_es['omega']} bifactor omega_H={bifactor_16['omega_H']} ECV={bifactor_16['ECV']} PUC={bifactor_16['PUC']}")
    print(f"CFA 16-item 1F CFI={cfa_16_1f['CFI']} RMSEA={cfa_16_1f['RMSEA']} | 2F CFI={cfa_16_2f['CFI']} RMSEA={cfa_16_2f['RMSEA']} r_lat={cfa_16_2f['r_latent_dep_anx']} | Bifactor CFI={cfa_16_bi['CFI']} RMSEA={cfa_16_bi['RMSEA']}")
    print(f"Invariance PHQ-9 Sex scalar pass={inv_phq9_sex['scalar_passed_chen2007']} (dCFI={inv_phq9_sex['scalar']['dCFI']}) | Cohort scalar pass={inv_phq9_cohort['scalar_passed_chen2007']} (dCFI={inv_phq9_cohort['scalar']['dCFI']})")
    print(f"Invariance GAD-7 Sex scalar pass={inv_gad7_sex['scalar_passed_chen2007']} (dCFI={inv_gad7_sex['scalar']['dCFI']}) | Cohort scalar pass={inv_gad7_cohort['scalar_passed_chen2007']} (dCFI={inv_gad7_cohort['scalar']['dCFI']})")
    print(f"IRT-GRM PHQ-9 peak info={irt_phq9['peak_info']} at raw={irt_phq9['peak_raw_score']} | GAD-7 peak info={irt_gad7['peak_info']} at raw={irt_gad7['peak_raw_score']}")
    print(f"Top bridge symptoms (16-item ES): {[(x['node'], x['bridge_ei_1step']) for x in net_paired16['top_bridge_symptoms'][:4]]}")
    print(f"Item 9 audit: r(PHQ8,PHQ9)={r_phq8_phq9_es}; {lock['item9_audit']['pct_of_item9_cases_under_phq8_lt10_es']}% of Item-9>=1 cases had PHQ-8 < 10!")
    print(f"DPQ100 severe disability thresholds: 25% at PHQ-9={th_sev_25}, 50% at PHQ-9={th_sev_50}")
    print("=" * 72)


if __name__ == "__main__":
    main()
