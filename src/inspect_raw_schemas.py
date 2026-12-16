"""Inspect exact column names, value distributions, and sample sizes of all 15 raw datasets."""
from __future__ import annotations

import zipfile
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"

def sep(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)

# 1. Colombia Cali 2022 (.xls)
sep("1. Colombia Cali 2022 (co_cali_2022_raw.xls)")
try:
    df = pd.read_excel(RAW / "co_cali_2022_raw.xls")
    print("Shape:", df.shape)
    print("Cols:", list(df.columns))
    phq_cols = [c for c in df.columns if "phq" in str(c).lower() or "dep" in str(c).lower() or "gad" in str(c).lower() or "ans" in str(c).lower() or "pss" in str(c).lower()]
    print("Matched cols:", phq_cols[:40])
    print(df.head(2).T.head(35))
except Exception as e:
    print("ERR reading .xls:", e)

# 2. Colombia Students 2022 (.xlsx)
sep("2. Colombia Students 2022 (co_students_2022_raw.xlsx)")
try:
    xl = pd.ExcelFile(RAW / "co_students_2022_raw.xlsx")
    print("Sheets:", xl.sheet_names)
    df = xl.parse(xl.sheet_names[0])
    print("Shape:", df.shape)
    print("Cols:", list(df.columns))
    print(df.head(2).T.head(35))
except Exception as e:
    print("ERR reading .xlsx:", e)

# 3. Mexico Medical Students (.csv)
sep("3. Mexico Medical Students (mx_med_students_raw.csv)")
df = pd.read_csv(RAW / "mx_med_students_raw.csv")
print("Shape:", df.shape)
print("Cols:", list(df.columns))
print(df.head(2).T.head(35))

# 4. CDC NHIS 2019 & 2022
for yr in ("19", "22"):
    sep(f"4. CDC NHIS 20{yr} (adult{yr}csv.zip + paradata{yr}csv.zip)")
    with zipfile.ZipFile(RAW / f"adult{yr}csv.zip") as zf:
        cname = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
        df_a = pd.read_csv(zf.open(cname), low_memory=False)
    print("Adult shape:", df_a.shape)
    phq = [c for c in df_a.columns if c.startswith("PHQ")]
    gad = [c for c in df_a.columns if c.startswith("GAD")]
    demo = [c for c in df_a.columns if c in ("HHX", "SEX_A", "AGEP_A", "HISP_A", "HISPALLP_A", "HISDETP_A", "WTFA_A", "PSU", "PSTRAT")]
    print("PHQ cols:", phq)
    print("GAD cols:", gad)
    print("Demo cols:", demo)
    if "HISP_A" in df_a.columns:
        print("HISP_A value_counts:\n", df_a["HISP_A"].value_counts(dropna=False).head(6).to_dict())
    if phq:
        print("Sample PHQ81_A value_counts:", df_a[phq[0]].value_counts(dropna=False).head(8).to_dict())
    if gad:
        print("Sample GAD71_A value_counts:", df_a[gad[0]].value_counts(dropna=False).head(8).to_dict())
    with zipfile.ZipFile(RAW / f"paradata{yr}csv.zip") as zf:
        pname = [n for n in zf.namelist() if n.lower().endswith(".csv")][0]
        df_p = pd.read_csv(zf.open(pname), low_memory=False)
    lang_cols = [c for c in df_p.columns if "LANG" in c.upper() or c == "HHX"]
    print("Paradata shape:", df_p.shape, "Lang cols:", lang_cols[:15])
    for lc in lang_cols:
        if lc != "HHX":
            print(f"  {lc}:", df_p[lc].value_counts(dropna=False).head(6).to_dict())
            break

# 5. CDC NHANES 2013-2023
sep("5. CDC NHANES 2013-2023 (H, I, J, L)")
for cyc in ("H", "I", "J", "L"):
    demo = pd.read_sas(RAW / f"DEMO_{cyc}.xpt", format="xport")
    dpq = pd.read_sas(RAW / f"DPQ_{cyc}.xpt", format="xport")
    m = demo.merge(dpq, on="SEQN", how="inner")
    es = m[m["SIALANG"] == 2]
    hisp = m[m["RIDRETH3"].isin([1, 2])]
    dpq_cols = [c for c in dpq.columns if c.startswith("DPQ")]
    valid_es = es[dpq_cols[:9]].apply(lambda s: s.isin([0, 1, 2, 3])).all(axis=1).sum()
    valid_hisp = hisp[dpq_cols[:9]].apply(lambda s: s.isin([0, 1, 2, 3])).all(axis=1).sum()
    print(f"Cycle {cyc}: merged={len(m)}, SIALANG==2: {len(es)} (complete PHQ-9={valid_es}), RIDRETH3 in (1,2): {len(hisp)} (complete PHQ-9={valid_hisp}), DPQ cols={dpq_cols}")
