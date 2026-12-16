"""
tests/test_prosetta_reference.py
Verifies 100% of PHQ-9 -> PROMIS Depression T (Choi et al., 2014, Psychological Assessment,
26(2), 513-527, Table 3, including 13 -> 63.5 and 14 -> 64.7) and 100% of GAD-7 -> PROMIS
Anxiety T (Schalet et al., 2014, Journal of Anxiety Disorders, 28(1), 88-96, Table 3).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "spec" / "instrument_spec.json").read_text(encoding="utf-8"))

# Primary verified PROsetta Stone Table 3 (Choi et al., 2014)
CHOI_2014_PHQ9 = {
    0: (37.4, 6.4), 1: (42.7, 5.3), 2: (45.9, 4.8), 3: (48.3, 4.7), 4: (50.5, 4.3),
    5: (52.5, 4.0), 6: (54.2, 3.8), 7: (55.8, 3.7), 8: (57.2, 3.6), 9: (58.6, 3.5),
    10: (59.9, 3.4), 11: (61.1, 3.3), 12: (62.3, 3.3), 13: (63.5, 3.2), 14: (64.7, 3.2),
    15: (65.8, 3.2), 16: (66.9, 3.2), 17: (68.0, 3.1), 18: (69.2, 3.2), 19: (70.3, 3.2),
    20: (71.5, 3.2), 21: (72.7, 3.3), 22: (74.0, 3.4), 23: (75.3, 3.5), 24: (76.7, 3.6),
    25: (78.3, 3.7), 26: (80.0, 3.8), 27: (82.3, 3.8),
}

# Primary verified PROsetta Stone Table 3 (Schalet et al., 2014)
SCHALET_2014_GAD7 = {
    0: (38.5, 6.1), 1: (44.5, 4.6), 2: (47.9, 4.0), 3: (50.4, 3.7), 4: (52.6, 3.5),
    5: (54.6, 3.4), 6: (56.3, 3.3), 7: (57.9, 3.3), 8: (59.4, 3.3), 9: (60.9, 3.2),
    10: (62.3, 3.2), 11: (63.7, 3.2), 12: (65.0, 3.1), 13: (66.4, 3.1), 14: (67.7, 3.1),
    15: (69.0, 3.1), 16: (70.4, 3.2), 17: (71.9, 3.3), 18: (73.5, 3.4), 19: (75.3, 3.6),
    20: (77.2, 3.7), 21: (80.1, 4.1),
}

def main():
    phq_rows = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["phq9"]["prosetta_promis_crosswalk"]}
    gad_rows = {r["raw"]: (r["promis_t"], r["se"]) for r in SPEC["gad7"]["prosetta_promis_crosswalk"]}

    assert len(phq_rows) == 28, f"Expected 28 PHQ-9 rows, got {len(phq_rows)}"
    assert len(gad_rows) == 22, f"Expected 22 GAD-7 rows, got {len(gad_rows)}"

    for raw, exp in CHOI_2014_PHQ9.items():
        got = phq_rows[raw]
        assert got == exp, f"PHQ-9 raw={raw}: expected {exp}, got {got}"

    for raw, exp in SCHALET_2014_GAD7.items():
        got = gad_rows[raw]
        assert got == exp, f"GAD-7 raw={raw}: expected {exp}, got {got}"

    # Verify strict monotonic increase
    phq_ts = [phq_rows[i][0] for i in range(28)]
    gad_ts = [gad_rows[i][0] for i in range(22)]
    assert all(phq_ts[i] < phq_ts[i+1] for i in range(27)), "PHQ-9 PROMIS T must be strictly monotonic"
    assert all(gad_ts[i] < gad_ts[i+1] for i in range(21)), "GAD-7 PROMIS T must be strictly monotonic"
    print("PASS test_prosetta_reference.py: 28/28 PHQ-9 (Choi 2014) + 22/22 GAD-7 (Schalet 2014) verified 100%!")

if __name__ == "__main__":
    main()
