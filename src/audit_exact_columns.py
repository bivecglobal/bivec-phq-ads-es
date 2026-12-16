"""Audit exact column names, labels, value ranges, and sample sizes across all 5 dataset families."""
from __future__ import annotations

import zipfile
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

print("=== 1. CO CALI 2022 (.xls) ===")
xl_c = pd.ExcelFile(RAW / "co_cali_2022_raw.xls")
print("Sheets:", xl_c.sheet_names)
df_c = xl_c.parse(xl_c.sheet_names[0])
print("Shape:", df_c.shape)
for i, col in enumerate(df_c.columns):
    v0 = str(df_c.iloc[0, i]).replace("\n", " ").replace("\t", " ")[:85]
    u = pd.to_numeric(df_c.iloc[1:, i], errors="coerce").dropna().unique()
    print(f"  [{i:02d}] {str(col)[:24]:24s} | r0={v0:60s} | vals={sorted(u)[:6]}")

print("\n=== 2. CO STUDENTS 2022 (.xlsx) ===")
df_s = pd.read_excel(RAW / "co_students_2022_raw.xlsx")
print("Shape:", df_s.shape)
for i, col in enumerate(df_s.columns):
    v0 = str(df_s.iloc[0, i]).replace("\n", " ").replace("\t", " ")[:88]
    u = pd.to_numeric(df_s.iloc[1:, i], errors="coerce").dropna().unique()
    print(f"  [{i:02d}] {v0:88s} | vals={sorted(u)[:6]}")

print("\n=== 3. MEXICO MED STUDENTS (.csv) ===")
df_m = pd.read_csv(RAW / "mx_med_students_raw.csv")
print("Shape:", df_m.shape)
print("gender:", df_m["gender"].value_counts(dropna=False).to_dict())
print("age describe:", df_m["age"].describe().to_dict())
for c in ["phq1", "phq9", "gad1", "gad7", "epw1"]:
    print(f"  {c}:", df_m[c].value_counts(dropna=False).to_dict())

print("\n=== 4. NHIS 2019 & 2022 PARADATA INTLANGSA ===")
for yr in ("19", "22"):
    with zipfile.ZipFile(RAW / f"adult{yr}csv.zip") as za, zipfile.ZipFile(RAW / f"paradata{yr}csv.zip") as zp:
        aname = [n for n in za.namelist() if n.endswith(".csv")][0]
        pname = [n for n in zp.namelist() if n.endswith(".csv")][0]
        da = pd.read_csv(za.open(aname), usecols=["HHX", "HISP_A", "SEX_A", "AGEP_A", "WTFA_A"] + [f"PHQ8{k}_A" for k in range(1,9)] + [f"GAD7{k}_A" for k in range(1,8)], low_memory=False)
        dp = pd.read_csv(zp.open(pname), usecols=["HHX", "INTLANGSA", "LANG1R", "LANG2R"], low_memory=False)
    m = da.merge(dp.drop_duplicates("HHX"), on="HHX", how="left")
    phq_ok = m[[f"PHQ8{k}_A" for k in range(1,9)]].isin([1,2,3,4]).all(axis=1)
    gad_ok = m[[f"GAD7{k}_A" for k in range(1,8)]].isin([1,2,3,4]).all(axis=1)
    both_ok = phq_ok & gad_ok
    print(f"NHIS 20{yr}: total={len(m)}, both_ok={int(both_ok.sum())}")
    print("  INTLANGSA (all):", m["INTLANGSA"].value_counts(dropna=False).to_dict())
    print("  INTLANGSA among HISP_A==1 & both_ok:", m[(m["HISP_A"] == 1) & both_ok]["INTLANGSA"].value_counts(dropna=False).to_dict())
    print("  INTLANGSA==2 (Spanish) & both_ok:", int(((m["INTLANGSA"] == 2) & both_ok).sum()))
    print("  INTLANGSA==3 (English+Spanish) & both_ok:", int(((m["INTLANGSA"] == 3) & both_ok).sum()))

print("\n=== 5. NHANES FIXED FLOAT ZERO + CYCLE L ===")
for cyc in ("H", "I", "J", "L"):
    demo = pd.read_sas(RAW / f"DEMO_{cyc}.xpt", format="xport")
    dpq = pd.read_sas(RAW / f"DPQ_{cyc}.xpt", format="xport")
    for c in dpq.columns:
        if c.startswith("DPQ"):
            dpq[c] = dpq[c].apply(lambda x: 0.0 if (pd.notna(x) and abs(x) < 1e-10) else x)
    m = demo.merge(dpq, on="SEQN", how="inner")
    phq_cols = [f"DPQ0{k}0" for k in range(1, 10)]
    ok9 = m[phq_cols].apply(lambda s: s.isin([0, 1, 2, 3])).all(axis=1)
    sialang_col = "SIALANG" if "SIALANG" in m.columns else None
    es_n = int((ok9 & (m["SIALANG"] == 2)).sum()) if sialang_col else 0
    hisp_n = int((ok9 & m["RIDRETH3"].isin([1, 2])).sum())
    dpq100_es = int((ok9 & (m["SIALANG"] == 2) & m["DPQ100"].isin([0, 1, 2, 3])).sum()) if sialang_col else 0
    dpq100_hisp = int((ok9 & m["RIDRETH3"].isin([1, 2]) & m["DPQ100"].isin([0, 1, 2, 3])).sum())
    lang_cols = [c for c in demo.columns if "LANG" in c]
    print(f"Cycle {cyc}: ok9_total={int(ok9.sum())}, SIALANG==2 complete={es_n} (w/DPQ100={dpq100_es}), HISP complete={hisp_n} (w/DPQ100={dpq100_hisp}), lang_cols={lang_cols}")
