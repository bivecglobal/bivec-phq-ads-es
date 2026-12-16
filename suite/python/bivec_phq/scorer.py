"""
bivec_phq/scorer.py — BIVEC Open Lab Deterministic Scoring Engine (MIT License)
Implements exact ROUND_HALF_UP proration, Item-9 non-imputation safety guard,
DSM-5 Dual Algorithm, PROsetta Stone PROMIS T (Choi 2014; Schalet 2014),
Hispanic IRT-EAP (ENDES Peru 2025 & NHIS US-ES), individualized Z_RCI + MCID (20%),
and validity Bitmask (Bits 1-64, where Bit 16 Item-9 alert is NEVER silenced).
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import math
from typing import Optional, Sequence, Dict, Any

PROSETTA_PHQ9_T: Dict[int, float] = {
    0: 37.4, 1: 42.7, 2: 45.9, 3: 48.3, 4: 50.5, 5: 52.5, 6: 54.2, 7: 55.8,
    8: 57.2, 9: 58.6, 10: 59.9, 11: 61.1, 12: 62.3, 13: 63.5, 14: 64.7, 15: 65.8,
    16: 66.9, 17: 68.0, 18: 69.2, 19: 70.3, 20: 71.5, 21: 72.7, 22: 74.0, 23: 75.3,
    24: 76.7, 25: 78.3, 26: 80.0, 27: 82.3,
}

PROSETTA_GAD7_T: Dict[int, float] = {
    0: 38.5, 1: 44.5, 2: 47.9, 3: 50.4, 4: 52.6, 5: 54.6, 6: 56.3, 7: 57.9,
    8: 59.4, 9: 60.9, 10: 62.3, 11: 63.7, 12: 65.0, 13: 66.4, 14: 67.7, 15: 69.0,
    16: 70.4, 17: 71.9, 18: 73.5, 19: 75.3, 20: 77.2, 21: 80.1,
}

# Verified Samejima GRM Sum-Score -> EAP(theta), SE(theta) from lock/psychometric_results.lock.json
EAP_PHQ9_PE25: Dict[int, tuple[float, float]] = {
    0: (-0.7331, 0.6745), 1: (0.0590, 0.4064), 2: (0.3636, 0.3449), 3: (0.5403, 0.3416),
    4: (0.7159, 0.2947), 5: (0.8559, 0.2738), 6: (0.9764, 0.2619), 7: (1.0851, 0.2526),
    8: (1.1852, 0.2455), 9: (1.2789, 0.2398), 10: (1.3677, 0.2351), 11: (1.4526, 0.2312),
    12: (1.5345, 0.2281), 13: (1.6142, 0.2257), 14: (1.6923, 0.2241), 15: (1.7695, 0.2234),
    16: (1.8465, 0.2236), 17: (1.9239, 0.2249), 18: (2.0026, 0.2274), 19: (2.0833, 0.2312),
    20: (2.1673, 0.2367), 21: (2.2556, 0.2442), 22: (2.3509, 0.2548), 23: (2.4527, 0.2668),
    24: (2.5694, 0.2870), 25: (2.7079, 0.3122), 26: (2.8185, 0.3203), 27: (3.1159, 0.4035),
}

EAP_GAD7_NHIS: Dict[int, tuple[float, float]] = {
    0: (-0.5253, 0.7302), 1: (0.3911, 0.4239), 2: (0.7324, 0.3346), 3: (0.9044, 0.3418),
    4: (1.0906, 0.2763), 5: (1.2312, 0.2542), 6: (1.3499, 0.2435), 7: (1.4569, 0.2354),
    8: (1.5562, 0.2294), 9: (1.6499, 0.2247), 10: (1.7396, 0.2210), 11: (1.8268, 0.2180),
    12: (1.9123, 0.2164), 13: (1.9970, 0.2163), 14: (2.0829, 0.2180), 15: (2.1709, 0.2225),
    16: (2.2633, 0.2299), 17: (2.3652, 0.2425), 18: (2.4718, 0.2582), 19: (2.6175, 0.2911),
    20: (2.7268, 0.3014), 21: (3.0184, 0.3923),
}


def round_half_up(numerator: int, denominator: int, multiplier: int) -> int:
    """Exact decimal ROUND_HALF_UP for proration: (numerator / denominator) * multiplier."""
    val = (Decimal(numerator) * Decimal(multiplier)) / Decimal(denominator)
    return int(val.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _band_phq(s: Optional[int]) -> Optional[str]:
    if s is None:
        return None
    if s <= 4:
        return "Mínima o ausente"
    if s <= 9:
        return "Leve"
    if s <= 14:
        return "Moderada"
    if s <= 19:
        return "Moderadamente severa"
    return "Severa"


def _band_gad(s: Optional[int]) -> Optional[str]:
    if s is None:
        return None
    if s <= 4:
        return "Mínima"
    if s <= 9:
        return "Leve"
    if s <= 14:
        return "Moderada"
    return "Severa"


def _band_ads(s: Optional[int]) -> Optional[str]:
    if s is None:
        return None
    if s <= 9:
        return "Mínimo"
    if s <= 19:
        return "Leve"
    if s <= 29:
        return "Moderado"
    return "Severo"


def round_half_up_float(x: float, decimals: int) -> float:
    q = Decimal(10) ** (-decimals)
    return float(Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP))


def calc_longitudinal_change(
    t1: int, t2: int, scale: str = "phq9", days_between: int = 28
) -> Dict[str, Any]:
    eap_map = EAP_PHQ9_PE25 if scale == "phq9" else EAP_GAD7_NHIS
    th1, se1 = eap_map[t1]
    th2, se2 = eap_map[t2]
    z_irt = round_half_up_float((th2 - th1) / math.sqrt(se1 * se1 + se2 * se2), 3)
    pct_chg = float((Decimal(100 * (t1 - t2)) / Decimal(t1)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)) if t1 > 0 else None
    return {
        "t1": int(t1),
        "t2": int(t2),
        "delta_raw": int(t2 - t1),
        "pct_reduction": pct_chg,
        "mcid_20pct_met": bool(pct_chg is not None and pct_chg >= 20.0),
        "response_50pct_met": bool(pct_chg is not None and pct_chg >= 50.0),
        "remission_lt10_met": bool(t1 >= 10 and t2 < 10),
        "z_rci_irt": z_irt,
        "irt_rci95_improved": bool(z_irt <= -1.96),
        "irt_rci95_deteriorated": bool(z_irt >= 1.96),
        "shrout_initial_elevation_warning": bool(days_between <= 7),
    }


def score_protocol(
    phq: Optional[Sequence[Optional[int]]] = None,
    gad: Optional[Sequence[Optional[int]]] = None,
    total_sec: float = 90.0,
    median_rt_ms: float = 2500.0,
    pct_fast: float = 0.0,
    phq_t1: Optional[int] = None,
    days_between: int = 28,
) -> Dict[str, Any]:
    # Strict range validation
    if phq is not None:
        if len(phq) not in (8, 9):
            raise ValueError("phq must have length 8 (PHQ-8) or 9 (PHQ-9)")
        for x in phq:
            if x is not None and (not isinstance(x, int) or isinstance(x, bool) or x < 0 or x > 3):
                return {"status": "INVALID_OUT_OF_RANGE"}
    if gad is not None:
        if len(gad) != 7:
            raise ValueError("gad must have length 7")
        for x in gad:
            if x is not None and (not isinstance(x, int) or isinstance(x, bool) or x < 0 or x > 3):
                return {"status": "INVALID_OUT_OF_RANGE"}

    phq9_score: Optional[int] = None
    phq8_score: Optional[int] = None
    phq2_score: Optional[int] = None
    phq9_prorated = False
    phq8_prorated = False
    item9_alert = False
    item9_missing_blocked = False
    dsm_nuclear = False
    dsm_mds_algo = False
    dsm_somatic_only_flag = False
    bitmask = 0

    if phq is not None:
        is_phq9 = len(phq) == 9
        p8 = list(phq[:8])
        miss8 = sum(1 for x in p8 if x is None)
        if miss8 == 0:
            phq8_score = sum(x for x in p8 if x is not None)
        elif miss8 == 1:
            phq8_score = round_half_up(sum(x for x in p8 if x is not None), 7, 8)
            phq8_prorated = True
        if phq[0] is not None and phq[1] is not None:
            phq2_score = phq[0] + phq[1]

        if is_phq9:
            i9 = phq[8]
            if i9 is not None and i9 >= 1:
                item9_alert = True
                bitmask |= 16
            if i9 is None:
                item9_missing_blocked = True
            else:
                miss9 = sum(1 for x in phq if x is None)
                if miss9 == 0:
                    phq9_score = sum(x for x in phq if x is not None)
                elif miss9 <= 2:
                    phq9_score = round_half_up(sum(x for x in phq if x is not None), 9 - miss9, 9)
                    phq9_prorated = True
                    bitmask |= 8

            p1 = phq[0] if phq[0] is not None else 0
            p2 = phq[1] if phq[1] is not None else 0
            dsm_nuclear = (p1 >= 2) or (p2 >= 2)
            if phq9_score is not None and phq9_score >= 10:
                if not dsm_nuclear:
                    dsm_somatic_only_flag = True
                n_sym = sum(1 for x in p8 if x is not None and x >= 2) + (1 if (i9 is not None and i9 >= 1) else 0)
                dsm_mds_algo = dsm_nuclear and (n_sym >= 5)
        elif phq8_prorated:
            bitmask |= 8

    gad7_score: Optional[int] = None
    gad2_score: Optional[int] = None
    gad7_prorated = False
    if gad is not None:
        missg = sum(1 for x in gad if x is None)
        if missg == 0:
            gad7_score = sum(x for x in gad if x is not None)
        elif missg == 1:
            gad7_score = round_half_up(sum(x for x in gad if x is not None), 6, 7)
            gad7_prorated = True
            bitmask |= 8
        if gad[0] is not None and gad[1] is not None:
            gad2_score = gad[0] + gad[1]

    ads16 = (phq9_score + gad7_score) if (phq9_score is not None and gad7_score is not None) else None
    ads15 = (phq8_score + gad7_score) if (phq8_score is not None and gad7_score is not None) else None

    # Validity Bitmask (Bits 1, 2, 4, 8, 16, 32, 64) - Bit 16 NEVER suppressed!
    k_total = (len(phq) if phq is not None else 0) + (len(gad) if gad is not None else 0)
    min_sec = 25 if k_total >= 15 else (14 if k_total == 9 else 11)
    if total_sec < min_sec or median_rt_ms < 1100 or pct_fast > 0.45:
        bitmask |= 1

    all_vals = [x for x in (list(phq or []) + list(gad or [])) if x is not None]
    max_nz_run = 0
    cur_run = 0
    prev_v = -1
    for v in all_vals:
        if v > 0 and v == prev_v:
            cur_run += 1
        elif v > 0:
            cur_run = 1
        else:
            cur_run = 0
        prev_v = v
        if cur_run > max_nz_run:
            max_nz_run = cur_run
    nz_thresh = 14 if k_total >= 15 else k_total
    if len(all_vals) >= nz_thresh and max_nz_run >= nz_thresh:
        bitmask |= 2

    inc = False
    if phq is not None and phq[0] is not None and phq[1] is not None and abs(phq[0] - phq[1]) >= 3:
        inc = True
    if gad is not None and gad[1] is not None and gad[2] is not None and abs(gad[1] - gad[2]) >= 3:
        inc = True
    if inc:
        bitmask |= 4

    if item9_missing_blocked:
        bitmask |= 32
    if dsm_somatic_only_flag:
        bitmask |= 64

    p_ref = phq9_score if phq9_score is not None else phq8_score
    quad = None
    if p_ref is not None and gad7_score is not None:
        if p_ref < 10 and gad7_score < 10:
            quad = "Q1_Sin_malestar"
        elif p_ref >= 10 and gad7_score < 10:
            quad = "Q2_Depresion_pura"
        elif p_ref < 10 and gad7_score >= 10:
            quad = "Q3_Ansiedad_pura"
        else:
            quad = "Q4_Comorbilidad_mixta"

    long_phq = calc_longitudinal_change(phq_t1, phq9_score, "phq9", days_between) if (phq_t1 is not None and phq9_score is not None) else None

    return {
        "status": "OK",
        "phq9_score": phq9_score,
        "phq9_band": _band_phq(phq9_score),
        "phq9_prorated": phq9_prorated,
        "phq8_score": phq8_score,
        "phq8_band": _band_phq(phq8_score),
        "phq8_prorated": phq8_prorated,
        "phq2_score": phq2_score,
        "gad7_score": gad7_score,
        "gad7_band": _band_gad(gad7_score),
        "gad7_prorated": gad7_prorated,
        "gad2_score": gad2_score,
        "phq_ads16_score": ads16,
        "phq_ads16_band": _band_ads(ads16),
        "phq_ads15_score": ads15,
        "phq_ads15_band": _band_ads(ads15),
        "quadrant": quad,
        "item9_alert": item9_alert,
        "item9_missing_blocked": item9_missing_blocked,
        "dsm_nuclear_present": dsm_nuclear,
        "dsm_mds_algorithm": dsm_mds_algo,
        "dsm_somatic_only_flag": dsm_somatic_only_flag,
        "validity_bitmask": bitmask,
        "promis_t_phq9": PROSETTA_PHQ9_T.get(phq9_score) if phq9_score is not None else None,
        "promis_t_gad7": PROSETTA_GAD7_T.get(gad7_score) if gad7_score is not None else None,
        "eap_theta_phq9_pe25": EAP_PHQ9_PE25[phq9_score][0] if phq9_score is not None else None,
        "eap_se_phq9_pe25": EAP_PHQ9_PE25[phq9_score][1] if phq9_score is not None else None,
        "eap_theta_gad7_nhis": EAP_GAD7_NHIS[gad7_score][0] if gad7_score is not None else None,
        "eap_se_gad7_nhis": EAP_GAD7_NHIS[gad7_score][1] if gad7_score is not None else None,
        "longitudinal_phq9": long_phq,
    }
