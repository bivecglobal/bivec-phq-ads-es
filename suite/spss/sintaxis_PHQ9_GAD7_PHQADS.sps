* ==============================================================================.
* BIVEC Open Lab — Sintaxis SPSS Oficial PHQ-9, PHQ-8, GAD-7 y PHQ-ADS (v1.0).
* Autor: Jaime Alexander Imbaquingo Castro (ORCID: 0009-0001-3526-946X).
* Licencia del código: MIT | Reactivos: Dominio público (Pfizer Inc., 21/07/2010).
* Regla de paridad determinista: ROUND_HALF_UP exacto = TRUNC(x + 0.5 + 1E-12).
* Variables de entrada esperadas (escala 0..3): PHQ1..PHQ9 y GAD1..GAD7.
* ==============================================================================.

* 1. Validación estricta de rango (0..3); cualquier valor fuera de rango pasa a SYSMIS.
DO REPEAT v = PHQ1 TO PHQ9 GAD1 TO GAD7.
  IF (v < 0 OR v > 3 OR v <> TRUNC(v)) v = $SYSMIS.
END REPEAT.

* 2. Conteo de válidos y prorrateo determinista ROUND_HALF_UP (NUNCA imputar Ítem 9).
COMPUTE n_valid_phq8 = NVALID(PHQ1 TO PHQ8).
COMPUTE n_valid_phq9 = NVALID(PHQ1 TO PHQ9).
COMPUTE n_valid_gad7 = NVALID(GAD1 TO GAD7).

COMPUTE PHQ8_SCORE = $SYSMIS.
IF (n_valid_phq8 = 8) PHQ8_SCORE = SUM(PHQ1 TO PHQ8).
IF (n_valid_phq8 = 7) PHQ8_SCORE = TRUNC((SUM(PHQ1 TO PHQ8) * 8 / 7) + 0.5 + 1E-12).

COMPUTE ITEM9_MISSING_BLOCKED = MISSING(PHQ9) AND (n_valid_phq8 >= 7).
COMPUTE PHQ9_PRORATED = 0.
COMPUTE PHQ9_SCORE = $SYSMIS.
* Bloqueo de seguridad clínica: solo se calcula PHQ-9 si Ítem 9 está presente.
IF (NOT MISSING(PHQ9) AND n_valid_phq9 = 9) PHQ9_SCORE = SUM(PHQ1 TO PHQ9).
IF (NOT MISSING(PHQ9) AND (n_valid_phq9 = 7 OR n_valid_phq9 = 8)) PHQ9_SCORE = TRUNC((SUM(PHQ1 TO PHQ9) * 9 / n_valid_phq9) + 0.5 + 1E-12).
IF (NOT MISSING(PHQ9) AND (n_valid_phq9 = 7 OR n_valid_phq9 = 8)) PHQ9_PRORATED = 1.

COMPUTE GAD7_PRORATED = 0.
COMPUTE GAD7_SCORE = $SYSMIS.
IF (n_valid_gad7 = 7) GAD7_SCORE = SUM(GAD1 TO GAD7).
IF (n_valid_gad7 = 6) GAD7_SCORE = TRUNC((SUM(GAD1 TO GAD7) * 7 / 6) + 0.5 + 1E-12).
IF (n_valid_gad7 = 6) GAD7_PRORATED = 1.

COMPUTE PHQ2_SCORE = PHQ1 + PHQ2.
COMPUTE GAD2_SCORE = GAD1 + GAD2.
COMPUTE PHQ_ADS16_SCORE = PHQ9_SCORE + GAD7_SCORE.
COMPUTE PHQ_ADS15_SCORE = PHQ8_SCORE + GAD7_SCORE.

* 3. Bandas clínicas oficiales (Kroenke 2001/2016; Spitzer 2006).
RECODE PHQ9_SCORE (0 THRU 4=1) (5 THRU 9=2) (10 THRU 14=3) (15 THRU 19=4) (20 THRU 27=5) INTO PHQ9_BAND.
VALUE LABELS PHQ9_BAND 1 'Mínima o ausente' 2 'Leve' 3 'Moderada' 4 'Moderadamente severa' 5 'Severa'.

RECODE GAD7_SCORE (0 THRU 4=1) (5 THRU 9=2) (10 THRU 14=3) (15 THRU 21=4) INTO GAD7_BAND.
VALUE LABELS GAD7_BAND 1 'Mínima' 2 'Leve' 3 'Moderada' 4 'Severa'.

RECODE PHQ_ADS16_SCORE (0 THRU 9=1) (10 THRU 19=2) (20 THRU 29=3) (30 THRU 48=4) INTO PHQ_ADS16_BAND.
VALUE LABELS PHQ_ADS16_BAND 1 'Mínimo' 2 'Leve' 3 'Moderado' 4 'Severo'.

* 4. Algoritmo Dual BIVEC (Suma >= 10 + Criterio nuclear DSM-5 PHQ1>=2 o PHQ2>=2) y Alerta Ítem 9.
COMPUTE ITEM9_ALERT = (PHQ9 >= 1).
COMPUTE DSM_NUCLEAR = (PHQ1 >= 2 OR PHQ2 >= 2).
COUNT n_dsm_sym8 = PHQ1 TO PHQ8 (2, 3).
COMPUTE DSM_MDS_ALGO = (PHQ9_SCORE >= 10) AND (DSM_NUCLEAR = 1) AND ((n_dsm_sym8 + (PHQ9 >= 1)) >= 5).
COMPUTE DSM_SOMATIC_ONLY = (PHQ9_SCORE >= 10) AND (DSM_NUCLEAR = 0).

* 5. Cuadrantes clínicos PHQ x GAD (Q1..Q4).
COMPUTE QUADRANT = $SYSMIS.
IF (PHQ9_SCORE < 10 AND GAD7_SCORE < 10) QUADRANT = 1.
IF (PHQ9_SCORE >= 10 AND GAD7_SCORE < 10) QUADRANT = 2.
IF (PHQ9_SCORE < 10 AND GAD7_SCORE >= 10) QUADRANT = 3.
IF (PHQ9_SCORE >= 10 AND GAD7_SCORE >= 10) QUADRANT = 4.
VALUE LABELS QUADRANT 1 'Q1 Sin malestar significativo' 2 'Q2 Depresión pura' 3 'Q3 Ansiedad pura' 4 'Q4 Comorbilidad mixta'.

* 6. Máscara de Validez (Bits 1..64; Bit 16 NUNCA se suprime; todos-0 NUNCA se penaliza).
COMPUTE BIT4_INCONS = ((ABS(PHQ1 - PHQ2) >= 3) OR (ABS(GAD2 - GAD3) >= 3)).
COMPUTE BIT8_PRORAT = (PHQ9_PRORATED = 1 OR GAD7_PRORATED = 1).
COMPUTE VALIDITY_BITMASK = (BIT4_INCONS * 4) + (BIT8_PRORAT * 8) + (ITEM9_ALERT * 16) + (ITEM9_MISSING_BLOCKED * 32) + (DSM_SOMATIC_ONLY * 64).

* 7. Equivalencia PROMIS T Internacional (PROsetta Stone: Choi 2014 [13->63.5, 14->64.7]; Schalet 2014).
RECODE PHQ9_SCORE
  (0=37.4) (1=42.7) (2=45.9) (3=48.3) (4=50.5) (5=52.5) (6=54.2) (7=55.8) (8=57.2) (9=58.6)
  (10=59.9) (11=61.1) (12=62.3) (13=63.5) (14=64.7) (15=65.8) (16=66.9) (17=68.0) (18=69.2)
  (19=70.3) (20=71.5) (21=72.7) (22=74.0) (23=75.3) (24=76.7) (25=78.3) (26=80.0) (27=82.3)
  INTO PROMIS_T_PHQ9.

RECODE GAD7_SCORE
  (0=38.5) (1=44.5) (2=47.9) (3=50.4) (4=52.6) (5=54.6) (6=56.3) (7=57.9) (8=59.4) (9=60.9)
  (10=62.3) (11=63.7) (12=65.0) (13=66.4) (14=67.7) (15=69.0) (16=70.4) (17=71.9) (18=73.5)
  (19=75.3) (20=77.2) (21=80.1)
  INTO PROMIS_T_GAD7.

* 8. Puntuación TRI-EAP Hispana (ENDES Perú 2025 PHQ-9 / NHIS Español GAD-7).
RECODE PHQ9_SCORE
  (0=-0.7331) (1=0.0590) (2=0.3636) (3=0.5403) (4=0.7159) (5=0.8559) (6=0.9764) (7=1.0851)
  (8=1.1852) (9=1.2789) (10=1.3677) (11=1.4526) (12=1.5345) (13=1.6142) (14=1.6923) (15=1.7695)
  (16=1.8465) (17=1.9239) (18=2.0026) (19=2.0833) (20=2.1673) (21=2.2556) (22=2.3509) (23=2.4527)
  (24=2.5694) (25=2.7079) (26=2.8185) (27=3.1159)
  INTO EAP_THETA_PHQ9.

RECODE GAD7_SCORE
  (0=-0.5253) (1=0.3911) (2=0.7324) (3=0.9044) (4=1.0906) (5=1.2312) (6=1.3499) (7=1.4569)
  (8=1.5562) (9=1.6499) (10=1.7396) (11=1.8268) (12=1.9123) (13=1.9970) (14=2.0829) (15=2.1709)
  (16=2.2633) (17=2.3652) (18=2.4718) (19=2.6175) (20=2.7268) (21=3.0184)
  INTO EAP_THETA_GAD7.

VARIABLE LABELS
  PHQ9_SCORE 'Puntuación total PHQ-9 (0-27, ROUND_HALF_UP, bloqueo Ítem 9)'
  PHQ8_SCORE 'Puntuación total PHQ-8 (0-24, ROUND_HALF_UP)'
  GAD7_SCORE 'Puntuación total GAD-7 (0-21, ROUND_HALF_UP)'
  PHQ_ADS16_SCORE 'Puntuación combinada PHQ-ADS-16 (0-48)'
  ITEM9_ALERT 'Alerta Clínica Ítem 9 (>=1, nunca suprimida)'
  DSM_SOMATIC_ONLY 'Algoritmo Dual: PHQ-9>=10 sin síntoma nuclear DSM-5 (Bit 64)'
  PROMIS_T_PHQ9 'Equivalencia PROMIS Depresión T (Choi et al., 2014)'
  PROMIS_T_GAD7 'Equivalencia PROMIS Ansiedad T (Schalet et al., 2014)'
  EAP_THETA_PHQ9 'Rasgo latente TRI-EAP PHQ-9 (ENDES Perú 2025)'
  EAP_THETA_GAD7 'Rasgo latente TRI-EAP GAD-7 (NHIS EE. UU. Español)'.
EXECUTE.
