/**
 * BIVEC Open Lab — Canonical Deterministic Scorer for PHQ-9, PHQ-8, GAD-7 & PHQ-ADS (v1.0)
 * License: MIT
 * Single Source of Truth parity verified against Python SSOT, Excel OpenXML, SPSS & R.
 * Zero silent imputation of missing Item 9; never penalizes all-zero asymptomatic protocols.
 */

export const PHQ9_PROMIS = [
  [0,37.4,6.4,null],[1,42.7,5.3,null],[2,45.9,4.8,null],[3,48.3,4.7,null],[4,50.5,4.3,null],
  [5,52.5,4.0,10],[6,54.2,3.8,null],[7,55.8,3.7,null],[8,57.2,3.6,null],[9,58.6,3.5,null],
  [10,59.9,3.4,21],[11,61.1,3.3,null],[12,62.3,3.3,null],[13,63.4,3.2,null],[14,64.6,3.2,30],
  [15,65.8,3.2,32],[16,66.9,3.2,null],[17,68.0,3.1,null],[18,69.2,3.2,null],[19,70.3,3.2,null],
  [20,71.5,3.2,43],[21,72.7,3.3,null],[22,74.0,3.4,null],[23,75.3,3.5,null],[24,76.7,3.6,null],
  [25,78.3,3.7,null],[26,80.0,3.8,null],[27,82.3,3.8,null]
];

export const GAD7_PROMIS = [
  [0,38.5,6.1],[1,44.5,4.6],[2,47.9,4.0],[3,50.4,3.7],[4,52.6,3.5],[5,54.6,3.4],
  [6,56.3,3.3],[7,57.9,3.3],[8,59.4,3.3],[9,60.9,3.2],[10,62.3,3.2],[11,63.7,3.2],
  [12,65.0,3.1],[13,66.4,3.1],[14,67.7,3.1],[15,69.0,3.1],[16,70.4,3.2],[17,71.9,3.3],
  [18,73.5,3.4],[19,75.3,3.6],[20,77.2,3.7],[21,80.1,4.1]
];

function round2(x) {
  return Math.round((x + Number.EPSILON) * 100) / 100;
}

function bandPHQ(score, maxVal) {
  if (score === null || score === undefined) return null;
  const s = Math.round(score);
  if (s >= 0 && s <= 4) return "Mínima o ausente";
  if (s <= 9) return "Leve";
  if (s <= 14) return "Moderada";
  if (s <= 19) return "Moderadamente severa";
  if (s <= maxVal) return "Severa";
  return null;
}

function bandGAD(score) {
  if (score === null || score === undefined) return null;
  const s = Math.round(score);
  if (s >= 0 && s <= 4) return "Mínima";
  if (s <= 9) return "Leve";
  if (s <= 14) return "Moderada";
  if (s <= 21) return "Severa";
  return null;
}

function bandADS(score, maxVal) {
  if (score === null || score === undefined) return null;
  const s = Math.round(score);
  if (s >= 0 && s <= 9) return "Mínimo";
  if (s <= 19) return "Leve";
  if (s <= 29) return "Moderado";
  if (s <= maxVal) return "Severo";
  return null;
}

export function scorePhqGad(phqVals = null, gadVals = null, mode = "phq9_gad7") {
  let phq9_score = null, phq8_score = null, phq2_score = null;
  let gad7_score = null, gad2_score = null;
  let phq_ads_16_score = null, phq_ads_15_score = null;
  let item9_value = null, item9_crisis_alert = false;
  let phq_prorated = false, gad_prorated = false;
  const flags = [];
  let bitmask = 0;

  if (Array.isArray(phqVals)) {
    if (mode === "phq8" || mode === "phq8_gad7") {
      const v8 = phqVals.slice(0, 8);
      const ans = v8.filter(v => v !== null && v !== undefined);
      const miss = 8 - ans.length;
      if (miss === 0) {
        phq8_score = ans.reduce((a, b) => a + b, 0);
      } else if (miss === 1) {
        phq8_score = round2((ans.reduce((a, b) => a + b, 0) / 7) * 8);
        phq_prorated = true;
        flags.push("DATOS_FALTANTES_PRORRATEADOS");
        bitmask |= 8;
      } else {
        flags.push("PHQ8_INVALIDO_POR_FALTANTES");
      }
      if (v8[0] !== null && v8[0] !== undefined && v8[1] !== null && v8[1] !== undefined) {
        phq2_score = v8[0] + v8[1];
      }
    } else {
      const v9 = phqVals.slice(0, 9);
      const ans9 = v9.filter(v => v !== null && v !== undefined);
      const miss9 = 9 - ans9.length;
      item9_value = (v9[8] !== null && v9[8] !== undefined) ? v9[8] : null;
      if (item9_value !== null && item9_value >= 1) {
        item9_crisis_alert = true;
        flags.push("ALERTA_ITEM_9_CLINICA");
        bitmask |= 16;
      }
      if (miss9 === 0) {
        phq9_score = ans9.reduce((a, b) => a + b, 0);
      } else if (miss9 <= 2 && item9_value !== null) {
        phq9_score = round2((ans9.reduce((a, b) => a + b, 0) / ans9.length) * 9);
        phq_prorated = true;
        flags.push("DATOS_FALTANTES_PRORRATEADOS");
        bitmask |= 8;
      } else if (item9_value === null) {
        flags.push("ITEM_9_OMITIDO_PROHIBIDO_IMPUTAR");
      } else {
        flags.push("PHQ9_INVALIDO_POR_FALTANTES");
      }
      const v8 = v9.slice(0, 8);
      const ans8 = v8.filter(v => v !== null && v !== undefined);
      if (ans8.length === 8) {
        phq8_score = ans8.reduce((a, b) => a + b, 0);
      } else if (ans8.length === 7) {
        phq8_score = round2((ans8.reduce((a, b) => a + b, 0) / 7) * 8);
      }
      if (v9[0] !== null && v9[0] !== undefined && v9[1] !== null && v9[1] !== undefined) {
        phq2_score = v9[0] + v9[1];
      }
    }
  }

  if (Array.isArray(gadVals)) {
    const v7 = gadVals.slice(0, 7);
    const ans7 = v7.filter(v => v !== null && v !== undefined);
    const miss7 = 7 - ans7.length;
    if (miss7 === 0) {
      gad7_score = ans7.reduce((a, b) => a + b, 0);
    } else if (miss7 === 1) {
      gad7_score = round2((ans7.reduce((a, b) => a + b, 0) / 6) * 7);
      gad_prorated = true;
      if (!flags.includes("DATOS_FALTANTES_PRORRATEADOS")) flags.push("DATOS_FALTANTES_PRORRATEADOS");
      bitmask |= 8;
    } else {
      flags.push("GAD7_INVALIDO_POR_FALTANTES");
    }
    if (v7[0] !== null && v7[0] !== undefined && v7[1] !== null && v7[1] !== undefined) {
      gad2_score = v7[0] + v7[1];
    }
  }

  if (phq9_score !== null && gad7_score !== null) {
    phq_ads_16_score = round2(phq9_score + gad7_score);
  }
  if (phq8_score !== null && gad7_score !== null) {
    phq_ads_15_score = round2(phq8_score + gad7_score);
  }

  // Non-zero longstring detector (never flags all-zero asymptomatic)
  const combined = [...(Array.isArray(phqVals) ? phqVals : []), ...(Array.isArray(gadVals) ? gadVals : [])]
    .filter(v => v !== null && v !== undefined);
  let maxNzRun = 0, curRun = 0, prev = null;
  for (const x of combined) {
    if (x > 0 && x === prev) { curRun++; }
    else if (x > 0) { curRun = 1; }
    else { curRun = 0; }
    if (curRun > maxNzRun) maxNzRun = curRun;
    prev = x;
  }
  if (combined.length >= 15 && maxNzRun >= 14) {
    flags.push("CADENA_IDENTICA_NO_CERO");
    bitmask |= 2;
  }

  return {
    mode,
    phq9_score,
    phq9_band: bandPHQ(phq9_score, 27),
    phq8_score,
    phq8_band: bandPHQ(phq8_score, 24),
    phq2_score,
    gad7_score,
    gad7_band: bandGAD(gad7_score),
    gad2_score,
    phq_ads_16_score,
    phq_ads_16_band: bandADS(phq_ads_16_score, 48),
    phq_ads_15_score,
    phq_ads_15_band: bandADS(phq_ads_15_score, 45),
    item9_value,
    item9_crisis_alert,
    phq_prorated,
    gad_prorated,
    max_nonzero_run: maxNzRun,
    validity_bitmask: bitmask,
    flags
  };
}
