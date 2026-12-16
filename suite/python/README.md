# `bivec-phq` — Deterministic Spanish Scoring Engine for PHQ-9, PHQ-8, GAD-7 & PHQ-ADS

Official Python package of **BIVEC Open Lab** (`https://somosbivec.com/phq-gad/`).

- **Deterministic `ROUND_HALF_UP`** (`Decimal(..., ROUND_HALF_UP)`) — zero banker's-rounding divergence across Python, R, JavaScript, SPSS, Jamovi, and Excel.
- **Clinical Safety Guard:** Missing Item 9 blocks silent PHQ-9 proration (forces PHQ-8 mode + `Bit 32`), and validity flags (`Bits 1–4`) NEVER suppress an Item 9 alert (`Bit 16`).
- **Dual Algorithm BIVEC:** Distinguishes `PHQ-9 >= 10` with DSM-5 nuclear symptoms (`PHQ1 >= 2` or `PHQ2 >= 2`) from somatic-only profiles (`Bit 64`).
- **Equivalence & Precision:** PROsetta Stone PROMIS T (Choi et al., 2014; Schalet et al., 2014), Hispanic IRT-EAP (`ENDES Peru 2025` & `NHIS US-ES`), individualized `Z_RCI`, and `MCID >= 20%` (Kounali et al., 2022).
- **License:** MIT (code); underlying PHQ-9/GAD-7 items remain public domain per Pfizer Inc. (July 21, 2010).
