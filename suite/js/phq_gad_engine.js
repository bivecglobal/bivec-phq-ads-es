/**
 * suite/js/phq_gad_engine.js — BIVEC Open Lab Deterministic Scoring Engine (MIT License)
 * Exact ROUND_HALF_UP parity (0.0000 tolerance) with Python (bivec-phq), R (bivecphq),
 * Jamovi, SPSS, and Excel. Includes immediate onItem9Change clinical alert trigger &
 * dynamic 14-day local calendar recall anchor.
 */
(function (root, factory) {
  if (typeof module === "object" && module.exports) {
    module.exports = factory();
  } else {
    root.BivecPhqGadEngine = factory();
  }
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const PROSETTA_PHQ9_T = [
    37.4, 42.7, 45.9, 48.3, 50.5, 52.5, 54.2, 55.8, 57.2, 58.6,
    59.9, 61.1, 62.3, 63.5, 64.7, 65.8, 66.9, 68.0, 69.2, 70.3,
    71.5, 72.7, 74.0, 75.3, 76.7, 78.3, 80.0, 82.3
  ];

  const PROSETTA_GAD7_T = [
    38.5, 44.5, 47.9, 50.4, 52.6, 54.6, 56.3, 57.9, 59.4, 60.9,
    62.3, 63.7, 65.0, 66.4, 67.7, 69.0, 70.4, 71.9, 73.5, 75.3,
    77.2, 80.1
  ];

  const EAP_PHQ9_PE25 = [
    [-0.7331, 0.6745], [0.0590, 0.4064], [0.3636, 0.3449], [0.5403, 0.3416],
    [0.7159, 0.2947], [0.8559, 0.2738], [0.9764, 0.2619], [1.0851, 0.2526],
    [1.1852, 0.2455], [1.2789, 0.2398], [1.3677, 0.2351], [1.4526, 0.2312],
    [1.5345, 0.2281], [1.6142, 0.2257], [1.6923, 0.2241], [1.7695, 0.2234],
    [1.8465, 0.2236], [1.9239, 0.2249], [2.0026, 0.2274], [2.0833, 0.2312],
    [2.1673, 0.2367], [2.2556, 0.2442], [2.3509, 0.2548], [2.4527, 0.2668],
    [2.5694, 0.2870], [2.7079, 0.3122], [2.8185, 0.3203], [3.1159, 0.4035]
  ];

  const EAP_GAD7_NHIS = [
    [-0.5253, 0.7302], [0.3911, 0.4239], [0.7324, 0.3346], [0.9044, 0.3418],
    [1.0906, 0.2763], [1.2312, 0.2542], [1.3499, 0.2435], [1.4569, 0.2354],
    [1.5562, 0.2294], [1.6499, 0.2247], [1.7396, 0.2210], [1.8268, 0.2180],
    [1.9123, 0.2164], [1.9970, 0.2163], [2.0829, 0.2180], [2.1709, 0.2225],
    [2.2633, 0.2299], [2.3652, 0.2425], [2.4718, 0.2582], [2.6175, 0.2911],
    [2.7268, 0.3014], [3.0184, 0.3923]
  ];

  function roundHalfUp(numerator, denominator, multiplier) {
    return Math.floor((numerator * multiplier) / denominator + 0.5 + 1e-12);
  }

  function format14DayAnchorEs(referenceDate) {
    const end = referenceDate ? new Date(referenceDate) : new Date();
    const start = new Date(end.getTime() - 14 * 24 * 60 * 60 * 1000);
    const fmt = new Intl.DateTimeFormat("es", { day: "numeric", month: "long", year: "numeric" });
    return `Desde el ${fmt.format(start)} hasta hoy (${fmt.format(end)})`;
  }

  function checkItem9ImmediateAlert(item9Value) {
    if (item9Value !== null && item9Value !== undefined && Number(item9Value) >= 1) {
      return {
        alert: true,
        level: Number(item9Value) >= 2 ? "ALTA" : "ACTIVA",
        message_es: "Se ha marcado presencia de pensamientos de muerte o autolesión en el Ítem 9. Active de inmediato la entrevista de evaluación de seguridad (p. ej., C-SSRS) y facilite las líneas de apoyo gratuitas 24/7.",
        silencing_prohibited: true
      };
    }
    return { alert: false, level: "NINGUNA", message_es: null, silencing_prohibited: true };
  }

  function bandPhq(s) {
    if (s === null) return null;
    if (s <= 4) return "Mínima o ausente";
    if (s <= 9) return "Leve";
    if (s <= 14) return "Moderada";
    if (s <= 19) return "Moderadamente severa";
    return "Severa";
  }

  function bandGad(s) {
    if (s === null) return null;
    if (s <= 4) return "Mínima";
    if (s <= 9) return "Leve";
    if (s <= 14) return "Moderada";
    return "Severa";
  }

  function bandAds(s) {
    if (s === null) return null;
    if (s <= 9) return "Mínimo";
    if (s <= 19) return "Leve";
    if (s <= 29) return "Moderado";
    return "Severo";
  }

  function roundHalfUpDec(x, d) {
    const f = Math.pow(10, d);
    return x >= 0
      ? Math.floor(x * f + 0.5 + 1e-12) / f
      : -Math.floor((-x) * f + 0.5 + 1e-12) / f;
  }

  function calcLongitudinalChange(t1, t2, scale = "phq9", daysBetween = 28) {
    const tbl = scale === "phq9" ? EAP_PHQ9_PE25 : EAP_GAD7_NHIS;
    const [th1, se1] = tbl[t1];
    const [th2, se2] = tbl[t2];
    const zIrt = roundHalfUpDec((th2 - th1) / Math.sqrt(se1 * se1 + se2 * se2), 3);
    const pctChg = t1 > 0 ? roundHalfUpDec((100 * (t1 - t2)) / t1, 1) : null;
    return {
      t1, t2,
      delta_raw: t2 - t1,
      pct_reduction: pctChg,
      mcid_20pct_met: pctChg !== null && pctChg >= 20,
      response_50pct_met: pctChg !== null && pctChg >= 50,
      remission_lt10_met: t1 >= 10 && t2 < 10,
      z_rci_irt: zIrt,
      irt_rci95_improved: zIrt <= -1.96,
      irt_rci95_deteriorated: zIrt >= 1.96,
      shrout_initial_elevation_warning: daysBetween <= 7
    };
  }

  function scoreProtocol(opts) {
    const phq = opts.phq ?? null;
    const gad = opts.gad ?? null;
    const totalSec = opts.total_sec ?? 90;
    const medianRtMs = opts.median_rt_ms ?? 2500;
    const pctFast = opts.pct_fast ?? 0;
    const phqT1 = opts.phq_t1 ?? null;
    const daysBetween = opts.days_between ?? 28;

    const isInvalid = (arr) => arr.some((x) => x !== null && x !== undefined && (!Number.isInteger(x) || x < 0 || x > 3));
    if (phq && isInvalid(phq)) return { status: "INVALID_OUT_OF_RANGE" };
    if (gad && isInvalid(gad)) return { status: "INVALID_OUT_OF_RANGE" };

    let phq9Score = null, phq8Score = null, phq2Score = null;
    let phq9Prorated = false, phq8Prorated = false;
    let item9Alert = false, item9MissingBlocked = false;
    let dsmNuclear = false, dsmMdsAlgo = false, dsmSomaticOnly = false;
    let bitmask = 0;

    if (phq) {
      const isPhq9 = phq.length === 9;
      const p8 = phq.slice(0, 8);
      const valid8 = p8.filter((x) => x !== null && x !== undefined);
      const miss8 = 8 - valid8.length;
      if (miss8 === 0) phq8Score = valid8.reduce((a, b) => a + b, 0);
      else if (miss8 === 1) { phq8Score = roundHalfUp(valid8.reduce((a, b) => a + b, 0), 7, 8); phq8Prorated = true; }
      if (phq[0] !== null && phq[1] !== null && phq[0] !== undefined && phq[1] !== undefined) phq2Score = phq[0] + phq[1];

      if (isPhq9) {
        const i9 = phq[8];
        if (i9 !== null && i9 !== undefined && i9 >= 1) { item9Alert = true; bitmask |= 16; }
        if (i9 === null || i9 === undefined) {
          item9MissingBlocked = true;
        } else {
          const valid9 = phq.filter((x) => x !== null && x !== undefined);
          const miss9 = 9 - valid9.length;
          if (miss9 === 0) phq9Score = valid9.reduce((a, b) => a + b, 0);
          else if (miss9 <= 2) {
            phq9Score = roundHalfUp(valid9.reduce((a, b) => a + b, 0), 9 - miss9, 9);
            phq9Prorated = true;
            bitmask |= 8;
          }
        }
        const p1 = phq[0] ?? 0, p2 = phq[1] ?? 0;
        dsmNuclear = (p1 >= 2) || (p2 >= 2);
        if (phq9Score !== null && phq9Score >= 10) {
          if (!dsmNuclear) dsmSomaticOnly = true;
          const nSym = p8.filter((x) => x !== null && x !== undefined && x >= 2).length + ((i9 !== null && i9 !== undefined && i9 >= 1) ? 1 : 0);
          dsmMdsAlgo = dsmNuclear && nSym >= 5;
        }
      } else if (phq8Prorated) {
        bitmask |= 8;
      }
    }

    let gad7Score = null, gad2Score = null, gad7Prorated = false;
    if (gad) {
      const validG = gad.filter((x) => x !== null && x !== undefined);
      const missG = 7 - validG.length;
      if (missG === 0) gad7Score = validG.reduce((a, b) => a + b, 0);
      else if (missG === 1) {
        gad7Score = roundHalfUp(validG.reduce((a, b) => a + b, 0), 6, 7);
        gad7Prorated = true;
        bitmask |= 8;
      }
      if (gad[0] !== null && gad[1] !== null && gad[0] !== undefined && gad[1] !== undefined) gad2Score = gad[0] + gad[1];
    }

    const ads16 = (phq9Score !== null && gad7Score !== null) ? phq9Score + gad7Score : null;
    const ads15 = (phq8Score !== null && gad7Score !== null) ? phq8Score + gad7Score : null;

    const kTotal = (phq ? phq.length : 0) + (gad ? gad.length : 0);
    const minSec = kTotal >= 15 ? 25 : (kTotal === 9 ? 14 : 11);
    if (totalSec < minSec || medianRtMs < 1100 || pctFast > 0.45) bitmask |= 1;

    const allVals = [...(phq || []), ...(gad || [])].filter((x) => x !== null && x !== undefined);
    let maxNz = 0, cur = 0, prev = -1;
    for (const v of allVals) {
      if (v > 0 && v === prev) cur++;
      else if (v > 0) cur = 1;
      else cur = 0;
      prev = v;
      if (cur > maxNz) maxNz = cur;
    }
    const nzThr = kTotal >= 15 ? 14 : kTotal;
    if (allVals.length >= nzThr && maxNz >= nzThr) bitmask |= 2;

    let inc = false;
    if (phq && phq[0] !== null && phq[1] !== null && Math.abs(phq[0] - phq[1]) >= 3) inc = true;
    if (gad && gad[1] !== null && gad[2] !== null && Math.abs(gad[1] - gad[2]) >= 3) inc = true;
    if (inc) bitmask |= 4;
    if (item9MissingBlocked) bitmask |= 32;
    if (dsmSomaticOnly) bitmask |= 64;

    const pRef = phq9Score !== null ? phq9Score : phq8Score;
    let quad = null;
    if (pRef !== null && gad7Score !== null) {
      if (pRef < 10 && gad7Score < 10) quad = "Q1_Sin_malestar";
      else if (pRef >= 10 && gad7Score < 10) quad = "Q2_Depresion_pura";
      else if (pRef < 10 && gad7Score >= 10) quad = "Q3_Ansiedad_pura";
      else quad = "Q4_Comorbilidad_mixta";
    }

    return {
      status: "OK",
      phq9_score: phq9Score, phq9_band: bandPhq(phq9Score), phq9_prorated: phq9Prorated,
      phq8_score: phq8Score, phq8_band: bandPhq(phq8Score), phq8_prorated: phq8Prorated,
      phq2_score: phq2Score,
      gad7_score: gad7Score, gad7_band: bandGad(gad7Score), gad7_prorated: gad7Prorated,
      gad2_score: gad2Score,
      phq_ads16_score: ads16, phq_ads16_band: bandAds(ads16),
      phq_ads15_score: ads15, phq_ads15_band: bandAds(ads15),
      quadrant: quad,
      item9_alert: item9Alert, item9_missing_blocked: item9MissingBlocked,
      dsm_nuclear_present: dsmNuclear, dsm_mds_algorithm: dsmMdsAlgo,
      dsm_somatic_only_flag: dsmSomaticOnly,
      validity_bitmask: bitmask,
      promis_t_phq9: phq9Score !== null ? PROSETTA_PHQ9_T[phq9Score] : null,
      promis_t_gad7: gad7Score !== null ? PROSETTA_GAD7_T[gad7Score] : null,
      eap_theta_phq9_pe25: phq9Score !== null ? EAP_PHQ9_PE25[phq9Score][0] : null,
      eap_se_phq9_pe25: phq9Score !== null ? EAP_PHQ9_PE25[phq9Score][1] : null,
      eap_theta_gad7_nhis: gad7Score !== null ? EAP_GAD7_NHIS[gad7Score][0] : null,
      eap_se_gad7_nhis: gad7Score !== null ? EAP_GAD7_NHIS[gad7Score][1] : null,
      longitudinal_phq9: (phqT1 !== null && phq9Score !== null) ? calcLongitudinalChange(phqT1, phq9Score, "phq9", daysBetween) : null
    };
  }

  return {
    roundHalfUp,
    scoreProtocol,
    calcLongitudinalChange,
    format14DayAnchorEs,
    checkItem9ImmediateAlert,
    PROSETTA_PHQ9_T,
    PROSETTA_GAD7_T,
    EAP_PHQ9_PE25,
    EAP_GAD7_NHIS
  };
});
