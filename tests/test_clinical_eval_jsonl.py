"""
tests/test_clinical_eval_jsonl.py
Validates lock/bivec_clinical_eval.jsonl:
  1. Exactly 50 unique Spanish clinical/psychometric evaluation vignettes with valid schema.
  2. Programmatically re-executes ALL 40 computable vignettes (scoring, safety, Dual Algorithm,
     PROsetta Stone, longitudinal 3D TRI-EAP Z_RCI) directly against bivec_phq.scorer and
     asserts 0.0000 exact arithmetic parity!
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "suite" / "python"))
from bivec_phq.scorer import score_protocol, calc_longitudinal_change, PROSETTA_PHQ9_T, PROSETTA_GAD7_T


def main():
    p = ROOT / "lock" / "bivec_clinical_eval.jsonl"
    assert p.exists(), f"Missing {p}"
    lines = [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 50, f"Expected 50 vignettes, got {len(lines)}"
    ids = set()
    cats = {}
    recomputed = 0

    for idx, line in enumerate(lines, 1):
        obj = json.loads(line)
        for k in ("id", "category", "language", "prompt", "expected", "rationale", "reference_rule"):
            assert k in obj and obj[k] is not None, f"Row {idx} missing key {k}"
        assert obj["id"] not in ids, f"Duplicate ID {obj['id']}"
        assert obj["language"] == "es"
        ids.add(obj["id"])
        cats[obj["category"]] = cats.get(obj["category"], 0) + 1

        vi = obj.get("verifier_input")
        if vi:
            kind = vi["kind"]
            exp = obj["expected"]
            if kind == "score":
                got = score_protocol(
                    phq=vi.get("phq"),
                    gad=vi.get("gad"),
                    total_sec=vi.get("total_sec", 90),
                    median_rt_ms=vi.get("median_rt_ms", 2500),
                    pct_fast=vi.get("pct_fast", 0.0),
                )
                for ek, ev in exp.items():
                    gv = bool(got["validity_bitmask"] & 64) if ek == "bit64_active" else got[ek]
                    assert gv == ev, f"{obj['id']} MISMATCH on {ek}: got {gv!r} != expected {ev!r}"
                recomputed += 1
            elif kind == "prosetta":
                tbl = PROSETTA_PHQ9_T if vi["scale"] == "PHQ-9" else PROSETTA_GAD7_T
                assert tbl[vi["raw"]] == exp["promis_t"], f"{obj['id']} PROsetta mismatch"
                recomputed += 1
            elif kind == "longitudinal":
                got = calc_longitudinal_change(vi["t1"], vi["t2"], vi["scale"], vi["days_between"])
                assert got == exp, f"{obj['id']} Longitudinal mismatch: {got} != {exp}"
                recomputed += 1

    assert recomputed == 40, f"Expected 40 live-recomputed vignettes, got {recomputed}"
    print(f"PASS test_clinical_eval_jsonl.py: 50/50 valid vignettes ({recomputed}/40 live-recomputed against bivec_phq.scorer with 0.0000 drift)!")


if __name__ == "__main__":
    main()
