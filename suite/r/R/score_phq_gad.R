# ==============================================================================
# suite/r/R/score_phq_gad.R — Package bivecphq (MIT License)
# Deterministic ROUND_HALF_UP scorer with exact 0.0000 parity against Python,
# JavaScript, SPSS, Jamovi, and Excel.
# ==============================================================================

PROSETTA_PHQ9_T <- c(
  "0"=37.4, "1"=42.7, "2"=45.9, "3"=48.3, "4"=50.5, "5"=52.5, "6"=54.2, "7"=55.8,
  "8"=57.2, "9"=58.6, "10"=59.9, "11"=61.1, "12"=62.3, "13"=63.5, "14"=64.7, "15"=65.8,
  "16"=66.9, "17"=68.0, "18"=69.2, "19"=70.3, "20"=71.5, "21"=72.7, "22"=74.0, "23"=75.3,
  "24"=76.7, "25"=78.3, "26"=80.0, "27"=82.3
)

PROSETTA_GAD7_T <- c(
  "0"=38.5, "1"=44.5, "2"=47.9, "3"=50.4, "4"=52.6, "5"=54.6, "6"=56.3, "7"=57.9,
  "8"=59.4, "9"=60.9, "10"=62.3, "11"=63.7, "12"=65.0, "13"=66.4, "14"=67.7, "15"=69.0,
  "16"=70.4, "17"=71.9, "18"=73.5, "19"=75.3, "20"=77.2, "21"=80.1
)

EAP_PHQ9_THETA <- c(
  -0.7331, 0.0590, 0.3636, 0.5403, 0.7159, 0.8559, 0.9764, 1.0851,
   1.1852, 1.2789, 1.3677, 1.4526, 1.5345, 1.6142, 1.6923, 1.7695,
   1.8465, 1.9239, 2.0026, 2.0833, 2.1673, 2.2556, 2.3509, 2.4527,
   2.5694, 2.7079, 2.8185, 3.1159
)
EAP_PHQ9_SE <- c(
  0.6745, 0.4064, 0.3449, 0.3416, 0.2947, 0.2738, 0.2619, 0.2526,
  0.2455, 0.2398, 0.2351, 0.2312, 0.2281, 0.2257, 0.2241, 0.2234,
  0.2236, 0.2249, 0.2274, 0.2312, 0.2367, 0.2442, 0.2548, 0.2668,
  0.2870, 0.3122, 0.3203, 0.4035
)
EAP_GAD7_THETA <- c(
  -0.5253, 0.3911, 0.7324, 0.9044, 1.0906, 1.2312, 1.3499, 1.4569,
   1.5562, 1.6499, 1.7396, 1.8268, 1.9123, 1.9970, 2.0829, 2.1709,
   2.2633, 2.3652, 2.4718, 2.6175, 2.7268, 3.0184
)
EAP_GAD7_SE <- c(
  0.7302, 0.4239, 0.3346, 0.3418, 0.2763, 0.2542, 0.2435, 0.2354,
  0.2294, 0.2247, 0.2210, 0.2180, 0.2164, 0.2163, 0.2180, 0.2225,
  0.2299, 0.2425, 0.2582, 0.2911, 0.3014, 0.3923
)

round_half_up <- function(x) {
  as.integer(floor(x + 0.5 + 1e-12))
}

round_half_up_dec <- function(x, d = 1L) {
  f <- 10^d
  ifelse(x >= 0, floor(x * f + 0.5 + 1e-12) / f, -floor((-x) * f + 0.5 + 1e-12) / f)
}

calc_longitudinal_change <- function(t1, t2, scale = "phq9", days_between = 28L) {
  th <- if (scale == "phq9") EAP_PHQ9_THETA else EAP_GAD7_THETA
  se <- if (scale == "phq9") EAP_PHQ9_SE else EAP_GAD7_SE
  th1 <- th[t1 + 1L]; se1 <- se[t1 + 1L]
  th2 <- th[t2 + 1L]; se2 <- se[t2 + 1L]
  z_irt <- round_half_up_dec((th2 - th1) / sqrt(se1^2 + se2^2), 3L)
  pct_chg <- if (t1 > 0L) round_half_up_dec(100 * (t1 - t2) / t1, 1L) else NA_real_
  list(
    t1 = as.integer(t1),
    t2 = as.integer(t2),
    delta_raw = as.integer(t2 - t1),
    pct_reduction = pct_chg,
    mcid_20pct_met = isTRUE(!is.na(pct_chg) && pct_chg >= 20),
    response_50pct_met = isTRUE(!is.na(pct_chg) && pct_chg >= 50),
    remission_lt10_met = isTRUE(t1 >= 10L && t2 < 10L),
    z_rci_irt = z_irt,
    irt_rci95_improved = isTRUE(z_irt <= -1.96),
    irt_rci95_deteriorated = isTRUE(z_irt >= 1.96),
    shrout_initial_elevation_warning = isTRUE(days_between <= 7L)
  )
}

score_phq_ads <- function(phq = NULL, gad = NULL, total_sec = 90, median_rt_ms = 2500,
                          pct_fast = 0, phq_t1 = NULL, days_between = 28L) {
  valid_vec <- function(v) all(is.na(v) | (v == floor(v) & v >= 0 & v <= 3))
  if (!is.null(phq) && !valid_vec(phq)) return(list(status = "INVALID_OUT_OF_RANGE"))
  if (!is.null(gad) && !valid_vec(gad)) return(list(status = "INVALID_OUT_OF_RANGE"))

  band_phq <- function(s) if (is.na(s)) NA_character_ else if (s <= 4) "Mínima o ausente" else if (s <= 9) "Leve" else if (s <= 14) "Moderada" else if (s <= 19) "Moderadamente severa" else "Severa"
  band_gad <- function(s) if (is.na(s)) NA_character_ else if (s <= 4) "Mínima" else if (s <= 9) "Leve" else if (s <= 14) "Moderada" else "Severa"
  band_ads <- function(s) if (is.na(s)) NA_character_ else if (s <= 9) "Mínimo" else if (s <= 19) "Leve" else if (s <= 29) "Moderado" else "Severo"

  phq9_score <- NA_integer_; phq8_score <- NA_integer_; phq2_score <- NA_integer_
  phq9_prorated <- FALSE; phq8_prorated <- FALSE
  item9_alert <- FALSE; item9_missing_blocked <- FALSE
  dsm_nuclear <- FALSE; dsm_mds_algo <- FALSE; dsm_somatic_only_flag <- FALSE
  bitmask <- 0L

  if (!is.null(phq)) {
    is_phq9 <- length(phq) == 9L
    p8 <- phq[1:8]
    miss8 <- sum(is.na(p8))
    if (miss8 == 0L) phq8_score <- as.integer(sum(p8))
    else if (miss8 == 1L) { phq8_score <- round_half_up((sum(p8, na.rm = TRUE) * 8) / 7); phq8_prorated <- TRUE }
    if (!is.na(phq[1]) && !is.na(phq[2])) phq2_score <- as.integer(phq[1] + phq[2])

    if (is_phq9) {
      i9 <- phq[9]
      if (!is.na(i9) && i9 >= 1L) { item9_alert <- TRUE; bitmask <- bitwOr(bitmask, 16L) }
      if (is.na(i9)) {
        item9_missing_blocked <- TRUE
      } else {
        miss9 <- sum(is.na(phq))
        if (miss9 == 0L) phq9_score <- as.integer(sum(phq))
        else if (miss9 <= 2L) {
          phq9_score <- round_half_up((sum(phq, na.rm = TRUE) * 9) / (9 - miss9))
          phq9_prorated <- TRUE
          bitmask <- bitwOr(bitmask, 8L)
        }
      }
      p1 <- ifelse(is.na(phq[1]), 0L, phq[1]); p2 <- ifelse(is.na(phq[2]), 0L, phq[2])
      dsm_nuclear <- (p1 >= 2L) || (p2 >= 2L)
      if (!is.na(phq9_score) && phq9_score >= 10L) {
        if (!dsm_nuclear) dsm_somatic_only_flag <- TRUE
        n_sym <- sum(p8 >= 2L, na.rm = TRUE) + as.integer(!is.na(i9) && i9 >= 1L)
        dsm_mds_algo <- dsm_nuclear && (n_sym >= 5L)
      }
    } else if (phq8_prorated) {
      bitmask <- bitwOr(bitmask, 8L)
    }
  }

  gad7_score <- NA_integer_; gad2_score <- NA_integer_; gad7_prorated <- FALSE
  if (!is.null(gad)) {
    missg <- sum(is.na(gad))
    if (missg == 0L) gad7_score <- as.integer(sum(gad))
    else if (missg == 1L) {
      gad7_score <- round_half_up((sum(gad, na.rm = TRUE) * 7) / 6)
      gad7_prorated <- TRUE
      bitmask <- bitwOr(bitmask, 8L)
    }
    if (!is.na(gad[1]) && !is.na(gad[2])) gad2_score <- as.integer(gad[1] + gad[2])
  }

  ads16 <- if (!is.na(phq9_score) && !is.na(gad7_score)) as.integer(phq9_score + gad7_score) else NA_integer_
  ads15 <- if (!is.na(phq8_score) && !is.na(gad7_score)) as.integer(phq8_score + gad7_score) else NA_integer_

  k_total <- (if (!is.null(phq)) length(phq) else 0L) + (if (!is.null(gad)) length(gad) else 0L)
  min_sec <- if (k_total >= 15L) 25 else if (k_total == 9L) 14 else 11
  if (total_sec < min_sec || median_rt_ms < 1100 || pct_fast > 0.45) bitmask <- bitwOr(bitmask, 1L)

  all_vals <- c(if (!is.null(phq)) phq else integer(0), if (!is.null(gad)) gad else integer(0))
  non_na <- all_vals[!is.na(all_vals)]
  max_nz <- 0L; cur <- 0L; prev <- -1L
  for (v in non_na) {
    if (v > 0L && v == prev) cur <- cur + 1L else if (v > 0L) cur <- 1L else cur <- 0L
    prev <- v; if (cur > max_nz) max_nz <- cur
  }
  nz_thr <- if (k_total >= 15L) 14L else k_total
  if (length(non_na) >= nz_thr && max_nz >= nz_thr) bitmask <- bitwOr(bitmask, 2L)

  inc <- FALSE
  if (!is.null(phq) && !is.na(phq[1]) && !is.na(phq[2]) && abs(phq[1] - phq[2]) >= 3L) inc <- TRUE
  if (!is.null(gad) && !is.na(gad[2]) && !is.na(gad[3]) && abs(gad[2] - gad[3]) >= 3L) inc <- TRUE
  if (inc) bitmask <- bitwOr(bitmask, 4L)
  if (item9_missing_blocked) bitmask <- bitwOr(bitmask, 32L)
  if (dsm_somatic_only_flag) bitmask <- bitwOr(bitmask, 64L)

  p_ref <- if (!is.na(phq9_score)) phq9_score else phq8_score
  quad <- if (!is.na(p_ref) && !is.na(gad7_score)) {
    if (p_ref < 10 && gad7_score < 10) "Q1_Sin_malestar"
    else if (p_ref >= 10 && gad7_score < 10) "Q2_Depresion_pura"
    else if (p_ref < 10 && gad7_score >= 10) "Q3_Ansiedad_pura"
    else "Q4_Comorbilidad_mixta"
  } else NA_character_

  long_phq <- if (!is.null(phq_t1) && !is.na(phq9_score)) calc_longitudinal_change(phq_t1, phq9_score, "phq9", days_between) else NULL

  list(
    status = "OK",
    phq9_score = phq9_score, phq9_band = band_phq(phq9_score), phq9_prorated = phq9_prorated,
    phq8_score = phq8_score, phq8_band = band_phq(phq8_score), phq8_prorated = phq8_prorated,
    phq2_score = phq2_score,
    gad7_score = gad7_score, gad7_band = band_gad(gad7_score), gad7_prorated = gad7_prorated,
    gad2_score = gad2_score,
    phq_ads16_score = ads16, phq_ads16_band = band_ads(ads16),
    phq_ads15_score = ads15, phq_ads15_band = band_ads(ads15),
    quadrant = quad,
    item9_alert = item9_alert, item9_missing_blocked = item9_missing_blocked,
    dsm_nuclear_present = dsm_nuclear, dsm_mds_algorithm = dsm_mds_algo,
    dsm_somatic_only_flag = dsm_somatic_only_flag,
    validity_bitmask = bitmask,
    promis_t_phq9 = if (!is.na(phq9_score)) unname(PROSETTA_PHQ9_T[as.character(phq9_score)]) else NA_real_,
    promis_t_gad7 = if (!is.na(gad7_score)) unname(PROSETTA_GAD7_T[as.character(gad7_score)]) else NA_real_,
    eap_theta_phq9_pe25 = if (!is.na(phq9_score)) EAP_PHQ9_THETA[phq9_score + 1L] else NA_real_,
    eap_se_phq9_pe25    = if (!is.na(phq9_score)) EAP_PHQ9_SE[phq9_score + 1L] else NA_real_,
    eap_theta_gad7_nhis = if (!is.na(gad7_score)) EAP_GAD7_THETA[gad7_score + 1L] else NA_real_,
    eap_se_gad7_nhis    = if (!is.na(gad7_score)) EAP_GAD7_SE[gad7_score + 1L] else NA_real_,
    longitudinal_phq9 = long_phq
  )
}

score_phq9 <- function(phq, ...) score_phq_ads(phq = phq, gad = NULL, ...)
score_gad7 <- function(gad, ...) score_phq_ads(phq = NULL, gad = gad, ...)
