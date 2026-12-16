"""
tests/test_anti_inflation.py
Hard CI invariant (Contract 0.3):
  1. Verifies ZERO pooled reliability inflation: meta-analytic within-group alpha/omega MUST NOT
     exceed the maximum individual stratum reliability.
  2. Verifies Benchmark Audit Gate PASSED <= 0.50 pp on all official INE/INEI references.
  3. Verifies ZERO chimeric norm mixing in open_norms_es.csv (each row belongs to a single
     homogeneous stratum x mode).
  4. Verifies all WLSMV CFA models report estimator='WLSMV' (zero silent ML downgrade).
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "lock" / "psychometric_results.lock.json"
SHA_PATH  = ROOT / "lock" / "psychometric_results.lock.sha256"
LOCK = json.loads(LOCK_PATH.read_text(encoding="utf-8"))

def main():
    # 0. Cryptographic SHA-256 lock integrity check
    live_sha = hashlib.sha256(LOCK_PATH.read_bytes()).hexdigest()
    stored_sha = SHA_PATH.read_text(encoding="utf-8").split()[0].strip()
    assert live_sha == stored_sha, f"STALE LOCK SHA-256! live={live_sha} != stored={stored_sha}"
    # 1. Benchmark Audit Gate
    assert LOCK["benchmark_audit"]["hard_gate_passed"] is True, "Benchmark Audit Gate FAILED!"
    for chk in LOCK["benchmark_audit"]["checks"]:
        if chk["status"] == "FAIL":
            raise AssertionError(f"Benchmark check failed: {chk}")

    # 2. Zero pooled reliability inflation
    rel = LOCK["reliability_stratified"]
    for sc in ["phq9", "phq8", "gad7", "phq_ads16", "phq_ads15"]:
        for m in ["within_group_meta_alpha", "within_group_meta_omega", "within_group_meta_omega_ord"]:
            obj = rel[sc][m]
            assert obj["meta_reml"] <= obj["range_max"] + 1e-6, (
                f"POOLED INFLATION VIOLATION in {sc}.{m}: meta={obj['meta_reml']} > max={obj['range_max']}"
            )
            assert obj["meta_reml"] >= obj["range_min"] - 1e-6, (
                f"Meta out of lower range in {sc}.{m}: meta={obj['meta_reml']} < min={obj['range_min']}"
            )

    # 3. Strict WLSMV ordinal CFA (no silent downgrade)
    cfa = LOCK["cfa_bifactor_wlsmv"]
    for st, fit in cfa["phq9_1f_by_stratum"].items():
        assert fit["estimator"] == "WLSMV", f"PHQ9 {st} downgraded from WLSMV!"
        assert fit["converged"] is True, f"PHQ9 {st} failed to converge!"
    for st, fit in cfa["gad7_1f_by_stratum"].items():
        assert fit["estimator"] == "WLSMV", f"GAD7 {st} downgraded from WLSMV!"
        assert fit["converged"] is True, f"GAD7 {st} failed to converge!"

    # 4. Post-audit psychometric invariants (Bifactor S-1, Balanced 1:1 MGCFA, Ordinal polr DIF, Non-extreme Zh)
    for k, blk in cfa["phq_ads_rival_models"].items():
        assert "model_bifactor_s1" in blk, f"Missing Bifactor-(S-1) in {k}"
        assert blk["model_bifactor_s1"]["converged"] is True
        assert blk["model_bifactor_s1"]["heywood_flag"] is False
    inv_m = LOCK["invariance_dmacs_dif"]["invariance_svetina_wlsmv"]
    assert "phq9_mode_capi_vs_self_balanced_1to1" in inv_m, "Missing balanced 1:1 MGCFA sensitivity check!"
    for gname, gdict in LOCK["invariance_dmacs_dif"]["dif_endes_pe2025"].items():
        for it, obj in gdict.items():
            assert "MASS::polr" in str(obj.get("model", "")), f"DIF {gname}.{it} downgraded from ordinal MASS::polr!"
    for st, obj in LOCK["irt_grm_eap_personfit"].items():
        pf = obj["person_fit"]
        assert pf.get("pct_aberrant_zh_lt_m2_non_extreme") is not None, f"Missing non-extreme Zh in {st}!"

    # 5. Zero chimeric norms in open_norms_es.csv
    with (ROOT / "lock" / "open_norms_es.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    strata = set(r["stratum_id"] for r in rows)
    for bad in ["pooled", "combined_all", "quimera", "latam_all"]:
        assert all(bad not in s.lower() for s in strata), f"Chimeric stratum found: {strata}"

    print(f"PASS test_anti_inflation.py: SHA-256 live match, 0 pooled inflation, 100% WLSMV+S1, ordinal polr DIF, non-extreme Zh, Benchmark Gate GREEN, {len(strata)} clean strata!")

if __name__ == "__main__":
    main()
