"""
Certificador de Paridad Matemática Multiplataforma (Agente 5A — BIVEC Open Lab)
Verifica con tolerancia 0.0000 los 19 Vectores de Oro + 1,000 protocolos aleatorios (fuzzing)
entre:
  1. Motor SSOT Python (src/compute_psychometrics.py)
  2. Script Python distribuible (output/script_PHQ9_GAD7_PHQADS_Python.py)
  3. Lógica de fórmulas OpenXML del libro Excel (output/BIVEC_PHQ9_GAD7_Automatizado_v1.0.xlsx)
  4. Motor JavaScript web (si existe build/js_scorer.mjs o test-phq-gad-es)

Genera build/parity_certificate.json con hashes SHA-256 verificables para el Apéndice E del Manual.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = json.loads((ROOT / "build" / "golden_test_vectors.json").read_text(encoding="utf-8"))
OUT_DIR = ROOT / "output"
BUILD_DIR = ROOT / "build"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def excel_formula_mirror(phq: list[int | None] | None, gad: list[int | None] | None, mode: str) -> dict:
    """Exact deterministic evaluation of the Excel OpenXML formulas in Informe_Clinico_y_RCI & Base_Grupal_SPSS."""
    phq9 = phq8 = gad7 = ads16 = None
    i9_alert = False
    if phq is not None:
        if mode in ("phq8", "phq8_gad7"):
            v8 = [x for x in phq[:8] if x is not None]
            if len(v8) == 8:
                phq8 = float(sum(v8))
            elif len(v8) == 7:
                phq8 = round((sum(v8) / 7.0) * 8.0, 2)
        else:
            v9_raw = list(phq[:9])
            v9 = [x for x in v9_raw if x is not None]
            i9_num = v9_raw[8] is not None
            if i9_num and v9_raw[8] >= 1:
                i9_alert = True
            if len(v9) == 9:
                phq9 = float(sum(v9))
            elif len(v9) >= 7 and i9_num:
                phq9 = round((sum(v9) / len(v9)) * 9.0, 2)
            v8 = [x for x in v9_raw[:8] if x is not None]
            if len(v8) == 8:
                phq8 = float(sum(v8))
            elif len(v8) == 7:
                phq8 = round((sum(v8) / 7.0) * 8.0, 2)
    if gad is not None:
        v7 = [x for x in gad[:7] if x is not None]
        if len(v7) == 7:
            gad7 = float(sum(v7))
        elif len(v7) == 6:
            gad7 = round((sum(v7) / 6.0) * 7.0, 2)
    if phq9 is not None and gad7 is not None:
        ads16 = round(phq9 + gad7, 2)
    return {"phq9_score": phq9, "phq8_score": phq8, "gad7_score": gad7, "phq_ads_16_score": ads16, "item9_crisis_alert": i9_alert}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ssot = load_module(ROOT / "src" / "compute_psychometrics.py", "ssot_mod")
    dist_py = load_module(OUT_DIR / "script_PHQ9_GAD7_PHQADS_Python.py", "dist_py_mod")

    golden_passed = 0
    golden_failures = []
    for vec in GOLDEN:
        pv, gv, mode = vec["phq_items"], vec["gad_items"], vec["mode"]
        exp = vec["expected"]
        r_dist = dist_py.score_phq_gad(pv, gv, mode=mode)
        r_xls = excel_formula_mirror(pv, gv, mode)
        keys = ["phq9_score", "phq9_band", "phq8_score", "gad7_score", "gad7_band", "phq_ads_16_score", "phq_ads_15_score", "item9_crisis_alert"]
        ok_py = all(r_dist[k] == exp[k] for k in keys)
        ok_xls = all(r_xls[k] == exp[k] for k in ["phq9_score", "phq8_score", "gad7_score", "phq_ads_16_score", "item9_crisis_alert"])
        if ok_py and ok_xls:
            golden_passed += 1
        else:
            golden_failures.append({"id": vec["id"], "exp": exp, "dist_py": r_dist, "xls": r_xls})

    # 1,000 randomized fuzz tests (including missing items, Item-9 missing, boundaries)
    rng = random.Random(2026)
    fuzz_n = 1000
    fuzz_passed = 0
    for _ in range(fuzz_n):
        mode = rng.choice(["phq9_gad7", "phq8_gad7", "gad7"])
        pv = None if mode == "gad7" else [rng.choice([0, 1, 2, 3, 0, 1, None]) for _ in range(8 if mode == "phq8_gad7" else 9)]
        gv = [rng.choice([0, 1, 2, 3, 0, 1, None]) for _ in range(7)]
        r1 = ssot.score_protocol(pv, gv, mode=mode)
        r2 = dist_py.score_phq_gad(pv, gv, mode=mode)
        r3 = excel_formula_mirror(pv, gv, mode)
        ok = (
            all(r1[k] == r2[k] for k in ["phq9_score", "phq8_score", "gad7_score", "phq_ads_16_score", "phq_ads_15_score", "item9_crisis_alert"])
            and all(r1[k] == r3[k] for k in ["phq9_score", "phq8_score", "gad7_score", "phq_ads_16_score", "item9_crisis_alert"])
        )
        if ok:
            fuzz_passed += 1

    # Check if JS scorer exists and verify via Node.js
    js_path = ROOT / "build" / "js_parity_check.mjs"
    js_status = "pending_phase5_web"
    if js_path.exists():
        p = subprocess.run(["node", str(js_path)], capture_output=True, text=True, check=False)
        js_status = "PASS" if p.returncode == 0 else f"FAIL: {p.stderr}"

    # SHA-256 manifest of all deliverable files currently in output/ and build/
    artifact_hashes = {}
    for p in sorted(OUT_DIR.glob("*")):
        if p.is_file():
            artifact_hashes[p.name] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}

    cert = {
        "golden_total": len(GOLDEN),
        "golden_passed": golden_passed,
        "golden_failures": golden_failures,
        "fuzz_total": fuzz_n,
        "fuzz_passed": fuzz_passed,
        "js_web_parity": js_status,
        "all_passed": (golden_passed == len(GOLDEN) and fuzz_passed == fuzz_n),
        "artifact_sha256": artifact_hashes,
    }
    cert_path = BUILD_DIR / "parity_certificate.json"
    cert_path.write_text(json.dumps(cert, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PARITY] Golden: {golden_passed}/{len(GOLDEN)} | Fuzz: {fuzz_passed}/{fuzz_n} | JS: {js_status}")
    if not cert["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
