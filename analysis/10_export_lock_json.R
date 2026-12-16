# ==============================================================================
# analysis/10_export_lock_json.R
# Merges verified R chunks 01..07 + benchmark_audit_report.json into canonical
# immutable lock artifacts:
#   - lock/psychometric_results.lock.json (+ SHA-256)
#   - lock/open_norms_es.csv & lock/open_norms_es.parquet
#   - lock/crosswalk_phq8_who5_es.csv
#   - lock/montecarlo_power_zero_inflated.csv
#   - lock/golden_vectors_25.json (28 deterministic ROUND_HALF_UP test vectors)
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(jsonlite)
  library(arrow)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
CHUNK_DIR <- file.path(ROOT, "build", "r_chunks")
LOCK_DIR  <- file.path(ROOT, "lock")
dir.create(LOCK_DIR, recursive = TRUE, showWarnings = FALSE)

# Load all verified chunks (stop hard if any missing!)
req_files <- c(
  file.path(CLEAN_DIR, "benchmark_audit_report.json"),
  file.path(CHUNK_DIR, "01_reliability_stratified.json"),
  file.path(CHUNK_DIR, "02_cfa_bifactor_wlsmv.json"),
  file.path(CHUNK_DIR, "03_invariance_dmacs_dif.json"),
  file.path(CHUNK_DIR, "04_irt_grm_eap_personfit.json"),
  file.path(CHUNK_DIR, "05_networks_quadrants_heterogeneity.json"),
  file.path(CHUNK_DIR, "06_norms_lifespan_who5_drift.json"),
  file.path(CHUNK_DIR, "07_bayesian_rci_mcid_montecarlo_multiverse.json")
)
for (rf in req_files) {
  if (!file.exists(rf)) stop(paste("MISSING REQUIRED VERIFIED CHUNK:", rf))
}

bm  <- fromJSON(req_files[1], simplifyVector = FALSE)
r01 <- fromJSON(req_files[2], simplifyVector = FALSE)
r02 <- fromJSON(req_files[3], simplifyVector = FALSE)
r03 <- fromJSON(req_files[4], simplifyVector = FALSE)
r04 <- fromJSON(req_files[5], simplifyVector = FALSE)
r05 <- fromJSON(req_files[6], simplifyVector = FALSE)
r06 <- fromJSON(req_files[7], simplifyVector = FALSE)
r07 <- fromJSON(req_files[8], simplifyVector = FALSE)
spec <- fromJSON(file.path(ROOT, "spec", "instrument_spec.json"), simplifyVector = FALSE)

stopifnot(isTRUE(bm$hard_gate_passed))

# 1. Master lock/psychometric_results.lock.json
master <- list(
  schema_version = "2.0.0",
  manual_id = "BIVEC-MT-02-PHQ-GAD-ES",
  manual_version = "1.0",
  generated_utc = format(Sys.time(), tz = "UTC", usetz = TRUE),
  r_version = R.version.string,
  seed = 2026L,
  author = "Imbaquingo Castro, Jaime Alexander",
  orcid = "0009-0001-3526-946X",
  licenses = list(
    manual_and_norms = "CC BY 4.0",
    code_and_suite = "MIT",
    items_verbatim = "Uso libre sin permiso ni regalías (Copyright © Pfizer Inc., liberación gratuita del 21 de julio de 2010)"
  ),
  inventory_summary = list(
    endes_peru_2018_2025_complete_15plus = 191905L,
    endes_peru_2018_2025_adults_18plus = as.integer(r05$item9_massive_audit$ENDES_PE_2018_2025$n),
    endes_peru_2025_adults_18plus = as.integer(r05$item9_massive_audit$ENDES_PE_2025$n),
    spain_ine_2020_2025_total_rows = 64745L,
    spain_esde_2023_2025_valid_who5_phq8 = as.integer(r06$crosswalk_phq8_who5_spain$`2023_2025_combined`$n_valid_both),
    nhis_us_hispanic_2019_2025_complete = as.integer(r01$gad7$by_stratum$NHIS_US_HISP$n),
    nhis_us_spanish_strict_2019_2025 = as.integer(r01$gad7$by_stratum$NHIS_US_ES$n),
    nhanes_us_hispanic_2013_2023 = as.integer(r05$item9_massive_audit$NHANES_US_HISP$n),
    nhanes_us_spanish_strict_2013_2018 = as.integer(r05$item9_massive_audit$NHANES_US_ES$n),
    cali_adult_face2face_2022 = as.integer(r01$phq9$by_stratum$CALI_ADULT$n),
    cali_univ_selfreport = as.integer(r01$phq9$by_stratum$CALI_UNIV$n),
    mx_med_selfreport = as.integer(r01$phq9$by_stratum$MX_MED$n),
    peru_yachay_clinical_outpatients_bipolar_audit = as.integer(r05$bipolar_trap_peru_yachay_clinical$total_outpatients$n),
    total_hispanic_protocols_analyzed = 191905L + 62628L + 11100L + 4878L + 1270L + 2992L + 765L + 370L
  ),
  benchmark_audit = bm,
  reliability_stratified = r01,
  cfa_bifactor_wlsmv = r02,
  invariance_dmacs_dif = r03,
  irt_grm_eap_personfit = r04,
  networks_quadrants_heterogeneity = r05,
  norms_lifespan_who5_drift = r06,
  bayesian_rci_mcid_montecarlo_multiverse = r07
)

lock_path <- file.path(LOCK_DIR, "psychometric_results.lock.json")
write_json(master, lock_path, auto_unbox = TRUE, pretty = TRUE)
# Atomically update SHA-256 checksum right after writing lock JSON using native R tools::sha256sum!
sha_val <- as.character(tools::sha256sum(lock_path))
stopifnot(nchar(sha_val) == 64L)
writeLines(sprintf("%s  psychometric_results.lock.json", sha_val), file.path(LOCK_DIR, "psychometric_results.lock.sha256"))
cat(sprintf(">>> SAVED %s (%.1f KB) | SHA-256: %s\n", lock_path, file.info(lock_path)$size / 1024, sha_val))

# 2. Machine-readable open_norms_es.csv & .parquet (STRICTLY STRATIFIED, ZERO CHIMERIC MIXING)
pro_phq9 <- setNames(sapply(spec$phq9$prosetta_promis_crosswalk, function(x) x$promis_t),
                     sapply(spec$phq9$prosetta_promis_crosswalk, function(x) as.character(x$raw)))
pro_gad7 <- setNames(sapply(spec$gad7$prosetta_promis_crosswalk, function(x) x$promis_t),
                     sapply(spec$gad7$prosetta_promis_crosswalk, function(x) as.character(x$raw)))

# EAP lookup helpers
make_eap_map <- function(eap_list) {
  df <- rbindlist(lapply(eap_list, as.data.table))
  df
}
eap_pe_phq9 <- make_eap_map(r04$phq9_ENDES_PE_2025$eap_sum_table)
eap_ca_phq9 <- make_eap_map(r04$phq9_CALI_ADULT$eap_sum_table)
eap_cu_phq9 <- make_eap_map(r04$phq9_CALI_UNIV$eap_sum_table)
eap_nh_gad7 <- make_eap_map(r04$gad7_NHIS_US_ES$eap_sum_table)
eap_ca_gad7 <- make_eap_map(r04$gad7_CALI_ADULT$eap_sum_table)
eap_cu_gad7 <- make_eap_map(r04$gad7_CALI_UNIV$eap_sum_table)

norm_rows <- list()
for (sc in names(r06$norms_stratified)) {
  strata <- r06$norms_stratified[[sc]]
  for (st in names(strata)) {
    obj <- strata[[st]]
    # Pick matching EAP table if exists for this scale x stratum
    eap_df <- NULL
    if (sc == "phq9" && grepl("^ENDES_PE_2025", st)) eap_df <- eap_pe_phq9
    if (sc == "phq9" && st == "CALI_ADULT_selfreport") eap_df <- eap_ca_phq9
    if (sc == "phq9" && st == "CALI_UNIV_selfreport")  eap_df <- eap_cu_phq9
    if (sc == "gad7" && grepl("^NHIS_US_ES", st)) eap_df <- eap_nh_gad7
    if (sc == "gad7" && st == "CALI_ADULT_selfreport") eap_df <- eap_ca_gad7
    if (sc == "gad7" && st == "CALI_UNIV_selfreport")  eap_df <- eap_cu_gad7

    for (pt in obj$midrank_table) {
      rw <- as.integer(pt$raw)
      promis_t <- if (sc == "phq9") as.numeric(pro_phq9[as.character(rw)])
                  else if (sc == "gad7") as.numeric(pro_gad7[as.character(rw)])
                  else NA_real_
      th <- NA_real_; se_th <- NA_real_; t_h <- NA_real_
      if (!is.null(eap_df)) {
        ri <- which(eap_df$raw == rw)
        if (length(ri) == 1) {
          th <- eap_df$theta_eap[ri]; se_th <- eap_df$se_theta[ri]; t_h <- eap_df$T_hisp_eap[ri]
        }
      }
      norm_rows[[length(norm_rows) + 1]] <- data.table(
        scale = sc,
        stratum_id = st,
        weighted = isTRUE(obj$weighted),
        n_stratum = as.integer(obj$n),
        stratum_mean = as.numeric(obj$mean),
        stratum_sd = as.numeric(obj$sd),
        raw_score = rw,
        percentile_midrank = as.numeric(pt$pct),
        promis_t_prosetta = promis_t,
        eap_theta_hisp = th,
        eap_se_theta = se_th,
        T_hisp_eap = t_h
      )
    }
  }
}
norms_dt <- rbindlist(norm_rows)
fwrite(norms_dt, file.path(LOCK_DIR, "open_norms_es.csv"))
arrow::write_parquet(norms_dt, file.path(LOCK_DIR, "open_norms_es.parquet"))
cat(sprintf(">>> SAVED open_norms_es.csv & .parquet (%d rows across %d strata)\n",
            nrow(norms_dt), length(unique(paste(norms_dt$scale, norms_dt$stratum_id)))))

# 3. Spain WHO-5 <-> PHQ-8 Crosswalk CSV
cw_rows <- list()
for (wv in names(r06$crosswalk_phq8_who5_spain)) {
  wobj <- r06$crosswalk_phq8_who5_spain[[wv]]
  for (b in names(wobj$by_phq8_band)) {
    bo <- wobj$by_phq8_band[[b]]
    cw_rows[[length(cw_rows) + 1]] <- data.table(
      wave = wv,
      n_wave_total = as.integer(wobj$n_valid_both),
      auc_weighted = as.numeric(wobj$weighted_auc_who5_for_phq8_ge10),
      phq8_band = as.integer(bo$band),
      phq8_band_label = as.character(bo$label),
      n_band = as.integer(bo$n),
      who5_mean_weighted = as.numeric(bo$who5_mean_weighted),
      who5_sd_weighted = as.numeric(bo$who5_sd_weighted),
      who5_median = as.numeric(bo$who5_median),
      who5_p25 = as.numeric(bo$who5_p25),
      who5_p75 = as.numeric(bo$who5_p75),
      pct_who5_le50 = as.numeric(bo$pct_who5_le50),
      pct_who5_le28 = as.numeric(bo$pct_who5_le28)
    )
  }
}
fwrite(rbindlist(cw_rows), file.path(LOCK_DIR, "crosswalk_phq8_who5_es.csv"))
cat(">>> SAVED crosswalk_phq8_who5_es.csv\n")

# 4. Monte Carlo 10k Power CSV
mc_dt <- rbindlist(lapply(r07$montecarlo_power_10k, as.data.table))
fwrite(mc_dt, file.path(LOCK_DIR, "montecarlo_power_zero_inflated.csv"))
cat(">>> SAVED montecarlo_power_zero_inflated.csv\n")

# 5. Deterministic 28 Golden Test Vectors (ROUND_HALF_UP, zero tolerance across all 6 platforms!)
round_half_up <- function(x) as.integer(floor(x + 0.5 + 1e-12))

score_vec <- function(phq, gad = NULL, total_sec = 90, median_rt_ms = 2500, pct_fast = 0.0,
                      phq_t1 = NULL, gad_t1 = NULL, days_between = 28) {
  # Validate ranges
  check_arr <- function(v, k) {
    if (is.null(v)) return(NULL)
    if (length(v) != k) stop("Invalid length")
    for (x in v) if (!is.na(x) && !(x %in% 0:3)) return("OUT_OF_RANGE")
    "OK"
  }
  if (!is.null(phq) && check_arr(phq, length(phq)) == "OUT_OF_RANGE") {
    return(list(status = "INVALID_OUT_OF_RANGE"))
  }
  if (!is.null(gad) && check_arr(gad, 7) == "OUT_OF_RANGE") {
    return(list(status = "INVALID_OUT_OF_RANGE"))
  }

  # PHQ-9 / PHQ-8 logic (NEVER silently impute missing Item 9!)
  phq9_score <- NA_integer_; phq8_score <- NA_integer_; phq2_score <- NA_integer_
  phq9_band <- NA_character_; phq8_band <- NA_character_
  phq9_prorated <- FALSE; phq8_prorated <- FALSE
  item9_alert <- FALSE; item9_missing_blocked <- FALSE
  dsm_nuclear <- FALSE; dsm_mds_algo <- FALSE; dsm_somatic_only_flag <- FALSE
  bitmask <- 0L

  band_phq <- function(s) {
    if (is.na(s)) return(NA_character_)
    if (s <= 4) "Mínima o ausente" else if (s <= 9) "Leve" else if (s <= 14) "Moderada" else if (s <= 19) "Moderadamente severa" else "Severa"
  }
  band_gad <- function(s) {
    if (is.na(s)) return(NA_character_)
    if (s <= 4) "Mínima" else if (s <= 9) "Leve" else if (s <= 14) "Moderada" else "Severa"
  }
  band_ads <- function(s) {
    if (is.na(s)) return(NA_character_)
    if (s <= 9) "Mínimo" else if (s <= 19) "Leve" else if (s <= 29) "Moderado" else "Severo"
  }

  if (!is.null(phq)) {
    is_phq9_input <- (length(phq) == 9)
    p8_items <- phq[1:8]
    n_miss8 <- sum(is.na(p8_items))
    if (n_miss8 == 0) {
      phq8_score <- as.integer(sum(p8_items))
    } else if (n_miss8 == 1) {
      phq8_score <- round_half_up((sum(p8_items, na.rm = TRUE) / 7) * 8)
      phq8_prorated <- TRUE
    }
    phq8_band <- band_phq(phq8_score)
    if (!is.na(phq[1]) && !is.na(phq[2])) phq2_score <- as.integer(phq[1] + phq[2])

    if (is_phq9_input) {
      i9 <- phq[9]
      if (!is.na(i9) && i9 >= 1L) {
        item9_alert <- TRUE
        bitmask <- bitwOr(bitmask, 16L)
      }
      if (is.na(i9)) {
        item9_missing_blocked <- TRUE
        # Prorating PHQ-9 when Item 9 is missing is STRICTLY FORBIDDEN -> PHQ-9 remains NA, PHQ-8 reported!
      } else {
        n_miss9 <- sum(is.na(phq))
        if (n_miss9 == 0) {
          phq9_score <- as.integer(sum(phq))
        } else if (n_miss9 <= 2) {
          phq9_score <- round_half_up((sum(phq, na.rm = TRUE) / (9 - n_miss9)) * 9)
          phq9_prorated <- TRUE
          bitmask <- bitwOr(bitmask, 8L)
        }
      }
      phq9_band <- band_phq(phq9_score)

      # DSM-5 Dual Algorithm
      p1 <- ifelse(is.na(phq[1]), 0L, phq[1])
      p2 <- ifelse(is.na(phq[2]), 0L, phq[2])
      dsm_nuclear <- (p1 >= 2L) || (p2 >= 2L)
      if (!is.na(phq9_score) && phq9_score >= 10L) {
        if (!dsm_nuclear) dsm_somatic_only_flag <- TRUE
        n_sym <- sum(p8_items >= 2L, na.rm = TRUE) + as.integer(!is.na(i9) && i9 >= 1L)
        dsm_mds_algo <- dsm_nuclear && (n_sym >= 5L)
      }
    } else if (phq8_prorated) {
      bitmask <- bitwOr(bitmask, 8L)
    }
  }

  gad7_score <- NA_integer_; gad2_score <- NA_integer_; gad7_band <- NA_character_; gad7_prorated <- FALSE
  if (!is.null(gad)) {
    n_missg <- sum(is.na(gad))
    if (n_missg == 0) {
      gad7_score <- as.integer(sum(gad))
    } else if (n_missg == 1) {
      gad7_score <- round_half_up((sum(gad, na.rm = TRUE) / 6) * 7)
      gad7_prorated <- TRUE
      bitmask <- bitwOr(bitmask, 8L)
    }
    gad7_band <- band_gad(gad7_score)
    if (!is.na(gad[1]) && !is.na(gad[2])) gad2_score <- as.integer(gad[1] + gad[2])
  }

  ads16_score <- if (!is.na(phq9_score) && !is.na(gad7_score)) as.integer(phq9_score + gad7_score) else NA_integer_
  ads15_score <- if (!is.na(phq8_score) && !is.na(gad7_score)) as.integer(phq8_score + gad7_score) else NA_integer_

  # Validity Bitmask (Bits 1, 2, 4, 8, 16, 32, 64) - Bit 16 NEVER silenced!
  k_total <- (if (!is.null(phq)) length(phq) else 0L) + (if (!is.null(gad)) length(gad) else 0L)
  min_sec <- if (k_total >= 15L) 25 else if (k_total == 9L) 14 else 11
  if (total_sec < min_sec || median_rt_ms < 1100 || pct_fast > 0.45) {
    bitmask <- bitwOr(bitmask, 1L)
  }
  all_vals <- c(if (!is.null(phq)) phq else integer(0), if (!is.null(gad)) gad else integer(0))
  non_na <- all_vals[!is.na(all_vals)]
  # Longest non-zero identical consecutive run (asymptomatic all-0 NEVER penalized!)
  max_nz_run <- 0L; cur_run <- 0L; prev_v <- -1L
  for (v in non_na) {
    if (v > 0L && v == prev_v) { cur_run <- cur_run + 1L }
    else if (v > 0L) { cur_run <- 1L }
    else { cur_run <- 0L }
    prev_v <- v
    if (cur_run > max_nz_run) max_nz_run <- cur_run
  }
  nz_thresh <- if (k_total >= 15L) 14L else k_total
  if (length(non_na) >= nz_thresh && max_nz_run >= nz_thresh) {
    bitmask <- bitwOr(bitmask, 2L)
  }
  # Pair inconsistency (Bit 4): |PHQ1-PHQ2|==3 OR |GAD2-GAD3|==3
  inc <- FALSE
  if (!is.null(phq) && !is.na(phq[1]) && !is.na(phq[2]) && abs(phq[1] - phq[2]) >= 3L) inc <- TRUE
  if (!is.null(gad) && !is.na(gad[2]) && !is.na(gad[3]) && abs(gad[2] - gad[3]) >= 3L) inc <- TRUE
  if (inc) bitmask <- bitwOr(bitmask, 4L)
  # Bit 32: Missing Item 9 blocking PHQ-9
  if (item9_missing_blocked) bitmask <- bitwOr(bitmask, 32L)
  # Bit 64: Somatic dominance without DSM nuclear core on PHQ-9 >= 10
  if (dsm_somatic_only_flag) bitmask <- bitwOr(bitmask, 64L)

  # Quadrant
  p_ref <- if (!is.na(phq9_score)) phq9_score else phq8_score
  quad <- if (!is.na(p_ref) && !is.na(gad7_score)) {
    if (p_ref < 10 && gad7_score < 10) "Q1_Sin_malestar"
    else if (p_ref >= 10 && gad7_score < 10) "Q2_Depresion_pura"
    else if (p_ref < 10 && gad7_score >= 10) "Q3_Ansiedad_pura"
    else "Q4_Comorbilidad_mixta"
  } else NA_character_

  # PROsetta + Hispanic IRT-EAP (ENDES_PE_2025 for PHQ-9, NHIS_US_ES for GAD-7)
  promis_phq9 <- if (!is.na(phq9_score)) as.numeric(pro_phq9[as.character(phq9_score)]) else NA_real_
  promis_gad7 <- if (!is.na(gad7_score)) as.numeric(pro_gad7[as.character(gad7_score)]) else NA_real_
  eap_p_row <- if (!is.na(phq9_score)) eap_pe_phq9[raw == phq9_score] else NULL
  eap_g_row <- if (!is.na(gad7_score)) eap_nh_gad7[raw == gad7_score] else NULL

  # Individualized IRT Z_RCI & MCID 20% if T1 supplied
  long_phq <- NULL
  if (!is.null(phq_t1) && !is.na(phq9_score)) {
    e1 <- eap_pe_phq9[raw == phq_t1]
    e2 <- eap_pe_phq9[raw == phq9_score]
    rhu <- function(x, d) { f <- 10^d; ifelse(x >= 0, floor(x * f + 0.5 + 1e-12) / f, -floor((-x) * f + 0.5 + 1e-12) / f) }
    z_irt <- rhu((e2$theta_eap - e1$theta_eap) / sqrt(e1$se_theta^2 + e2$se_theta^2), 3L)
    pct_chg <- if (phq_t1 > 0) rhu(100 * (phq_t1 - phq9_score) / phq_t1, 1L) else NA_real_
    long_phq <- list(
      t1 = as.integer(phq_t1),
      t2 = as.integer(phq9_score),
      delta_raw = as.integer(phq9_score - phq_t1),
      pct_reduction = pct_chg,
      mcid_20pct_met = isTRUE(!is.na(pct_chg) && pct_chg >= 20),
      response_50pct_met = isTRUE(!is.na(pct_chg) && pct_chg >= 50),
      remission_lt10_met = isTRUE(phq_t1 >= 10 && phq9_score < 10),
      z_rci_irt = z_irt,
      irt_rci95_improved = isTRUE(z_irt <= -1.96),
      irt_rci95_deteriorated = isTRUE(z_irt >= 1.96),
      shrout_initial_elevation_warning = isTRUE(days_between <= 7)
    )
  }

  list(
    status = "OK",
    phq9_score = phq9_score, phq9_band = phq9_band, phq9_prorated = phq9_prorated,
    phq8_score = phq8_score, phq8_band = phq8_band, phq8_prorated = phq8_prorated,
    phq2_score = phq2_score,
    gad7_score = gad7_score, gad7_band = gad7_band, gad7_prorated = gad7_prorated,
    gad2_score = gad2_score,
    phq_ads16_score = ads16_score, phq_ads16_band = band_ads(ads16_score),
    phq_ads15_score = ads15_score, phq_ads15_band = band_ads(ads15_score),
    quadrant = quad,
    item9_alert = item9_alert,
    item9_missing_blocked = item9_missing_blocked,
    dsm_nuclear_present = dsm_nuclear,
    dsm_mds_algorithm = dsm_mds_algo,
    dsm_somatic_only_flag = dsm_somatic_only_flag,
    validity_bitmask = bitmask,
    promis_t_phq9 = promis_phq9,
    promis_t_gad7 = promis_gad7,
    eap_theta_phq9_pe25 = if (!is.null(eap_p_row)) eap_p_row$theta_eap else NA_real_,
    eap_se_phq9_pe25    = if (!is.null(eap_p_row)) eap_p_row$se_theta else NA_real_,
    eap_theta_gad7_nhis = if (!is.null(eap_g_row)) eap_g_row$theta_eap else NA_real_,
    eap_se_gad7_nhis    = if (!is.null(eap_g_row)) eap_g_row$se_theta else NA_real_,
    longitudinal_phq9 = long_phq
  )
}

cases <- list(
  list(id="GV01_all_zero_asymptomatic", desc="Asymptomatic all-0 combined: NEVER penalized by Bit 2", phq=rep(0L,9), gad=rep(0L,7)),
  list(id="GV02_max_ceiling_alert", desc="All-3 combined: Bit 2 straightlining AND Bit 16 Item 9 NEVER silenced", phq=rep(3L,9), gad=rep(3L,7)),
  list(id="GV03_round_half_up_phq9_4_5", desc="PHQ-9 1 missing, sum=4 -> (4/8)*9 = 4.5 -> MUST be 5 (ROUND_HALF_UP, not banker 4!)", phq=c(1L,1L,1L,1L,0L,0L,0L,NA_integer_,0L), gad=NULL),
  list(id="GV04_round_half_up_phq9_13_5", desc="PHQ-9 1 missing, sum=12 -> (12/8)*9 = 13.5 -> MUST be 14 (PROsetta 64.7!)", phq=c(2L,2L,2L,2L,2L,2L,0L,NA_integer_,0L), gad=NULL),
  list(id="GV05_round_half_up_phq9_22_5", desc="PHQ-9 1 missing, sum=20 -> (20/8)*9 = 22.5 -> MUST be 23", phq=c(3L,3L,3L,3L,3L,3L,2L,NA_integer_,0L), gad=NULL),
  list(id="GV06_round_half_up_gad7_3_5", desc="GAD-7 1 missing, sum=3 -> (3/6)*7 = 3.5 -> MUST be 4", phq=NULL, gad=c(1L,1L,1L,0L,0L,0L,NA_integer_)),
  list(id="GV07_round_half_up_gad7_10_5", desc="GAD-7 1 missing, sum=9 -> (9/6)*7 = 10.5 -> MUST be 11", phq=NULL, gad=c(2L,2L,2L,1L,1L,1L,NA_integer_)),
  list(id="GV08_round_half_up_gad7_17_5", desc="GAD-7 1 missing, sum=15 -> (15/6)*7 = 17.5 -> MUST be 18", phq=NULL, gad=c(3L,3L,3L,2L,2L,2L,NA_integer_)),
  list(id="GV09_phq9_2_missing_prorate", desc="PHQ-9 2 missing non-Item9 -> sum=10 -> (10/7)*9 = 12.857 -> 13 (PROsetta 63.5!)", phq=c(2L,2L,2L,2L,1L,1L,NA_integer_,NA_integer_,0L), gad=NULL),
  list(id="GV10_phq9_3_missing_invalid", desc="PHQ-9 3 missing -> exceeds cap -> NA", phq=c(2L,2L,2L,1L,1L,NA_integer_,NA_integer_,NA_integer_,0L), gad=NULL),
  list(id="GV11_gad7_2_missing_invalid", desc="GAD-7 2 missing -> exceeds cap -> NA", phq=NULL, gad=c(2L,2L,1L,1L,1L,NA_integer_,NA_integer_)),
  list(id="GV12_item9_missing_blocked", desc="Item 9 missing -> MUST BLOCK PHQ-9 proration (Bit 32), report PHQ-8=12", phq=c(2L,2L,2L,2L,1L,1L,1L,1L,NA_integer_), gad=NULL),
  list(id="GV13_item9_low_score_trap", desc="PHQ-8=3, Item9=1 -> PHQ-9=4 (Mínima) YET Bit 16 Item-9 alert ACTIVE!", phq=c(1L,1L,1L,0L,0L,0L,0L,0L,1L), gad=c(0L,0L,0L,0L,0L,0L,0L)),
  list(id="GV14_fast_speed_never_silences_i9", desc="Speed 8s (Bit 1) + Item9=2 -> Bit 16 STILL active (bitmask=17)", phq=c(1L,1L,1L,1L,1L,0L,0L,0L,2L), gad=NULL, total_sec=8, median_rt_ms=400, pct_fast=0.9),
  list(id="GV15_somatic_only_no_nuclear_dsm", desc="PHQ-9=12 with PHQ1=0, PHQ2=1 -> Dual Algorithm flags somatic dominance (Bit 64)", phq=c(0L,1L,3L,3L,2L,0L,1L,2L,0L), gad=c(1L,1L,1L,1L,0L,0L,0L)),
  list(id="GV16_dsm_mds_full_nuclear", desc="PHQ-9=14 with PHQ1=2, PHQ2=2 + 5 symptoms -> DSM-MDS=TRUE, PROsetta=64.7", phq=c(2L,2L,2L,2L,2L,1L,1L,1L,1L), gad=c(1L,1L,1L,0L,0L,0L,0L)),
  list(id="GV17_pair_inconsistency_bit4", desc="PHQ1=3, PHQ2=0 -> |3-0|=3 -> Bit 4 inconsistency", phq=c(3L,0L,1L,1L,0L,0L,0L,0L,0L), gad=c(0L,3L,0L,0L,0L,0L,0L)),
  list(id="GV18_quadrant_Q2_dep_pure", desc="PHQ-9=12, GAD-7=4 -> Q2 Depresión pura", phq=c(2L,2L,2L,2L,1L,1L,1L,1L,0L), gad=c(1L,1L,1L,1L,0L,0L,0L)),
  list(id="GV19_quadrant_Q3_anx_pure", desc="PHQ-9=4, GAD-7=14 -> Q3 Ansiedad pura", phq=c(1L,1L,1L,1L,0L,0L,0L,0L,0L), gad=c(2L,2L,2L,2L,2L,2L,2L)),
  list(id="GV20_quadrant_Q4_comorbid_severe", desc="PHQ-9=16, GAD-7=16 -> Q4 Comorbilidad mixta, PHQ-ADS-16=32 (Severo)", phq=c(2L,2L,2L,2L,2L,2L,2L,1L,1L), gad=c(3L,3L,2L,2L,2L,2L,2L)),
  list(id="GV21_phq8_standalone_epi", desc="PHQ-8 mode (8 items) + GAD-7 -> PHQ-ADS-15=19 (Leve)", phq=c(2L,2L,1L,1L,1L,1L,1L,1L), gad=c(2L,2L,1L,1L,1L,1L,1L)),
  list(id="GV22_boundary_cutoff_9_vs_10", desc="Exact cutoff boundary: PHQ-9=9 (Leve), GAD-7=10 (Moderada)", phq=c(1L,1L,1L,1L,1L,1L,1L,1L,1L), gad=c(2L,2L,2L,1L,1L,1L,1L)),
  list(id="GV23_boundary_cutoff_14_vs_15", desc="Exact cutoff boundary: PHQ-9=14 (Moderada), GAD-7=15 (Severa)", phq=c(2L,2L,2L,2L,2L,2L,1L,1L,0L), gad=c(3L,2L,2L,2L,2L,2L,2L)),
  list(id="GV24_boundary_cutoff_19_vs_20", desc="Exact cutoff boundary: PHQ-9=20 (Severa), PHQ-ADS-16=29 (Moderado)", phq=c(3L,3L,2L,2L,2L,2L,2L,2L,2L), gad=c(2L,2L,1L,1L,1L,1L,1L)),
  list(id="GV25_longitudinal_true_remission", desc="Longitudinal T1=18 -> T2=7 (28d): MCID>=20%, Response>=50%, Remission<10, IRT Z_RCI<=-1.96", phq=c(1L,1L,1L,1L,1L,1L,1L,0L,0L), gad=NULL, phq_t1=18L, days_between=28L),
  list(id="GV26_longitudinal_shrout_4d", desc="Longitudinal T1=16 -> T2=12 in 4 days: Shrout (2018) initial elevation warning TRUE", phq=c(2L,2L,2L,2L,1L,1L,1L,1L,0L), gad=NULL, phq_t1=16L, days_between=4L),
  list(id="GV27_longitudinal_deterioration", desc="Longitudinal T1=6 -> T2=17 (28d): IRT Z_RCI >= +1.96 deterioration", phq=c(2L,2L,2L,2L,2L,2L,2L,2L,1L), gad=NULL, phq_t1=6L, days_between=28L),
  list(id="GV28_invalid_out_of_range", desc="Out-of-range value 4 -> MUST reject with INVALID_OUT_OF_RANGE", phq=c(4L,1L,1L,1L,0L,0L,0L,0L,0L), gad=NULL)
)

gv_out <- lapply(cases, function(cs) {
  res <- score_vec(
    phq = cs$phq, gad = cs$gad,
    total_sec = if (!is.null(cs$total_sec)) cs$total_sec else 90,
    median_rt_ms = if (!is.null(cs$median_rt_ms)) cs$median_rt_ms else 2500,
    pct_fast = if (!is.null(cs$pct_fast)) cs$pct_fast else 0.0,
    phq_t1 = cs$phq_t1, days_between = if (!is.null(cs$days_between)) cs$days_between else 28
  )
  list(
    id = cs$id,
    description = cs$desc,
    input = list(
      phq = cs$phq, gad = cs$gad,
      total_sec = if (!is.null(cs$total_sec)) cs$total_sec else 90,
      median_rt_ms = if (!is.null(cs$median_rt_ms)) cs$median_rt_ms else 2500,
      pct_fast = if (!is.null(cs$pct_fast)) cs$pct_fast else 0.0,
      phq_t1 = cs$phq_t1,
      days_between = if (!is.null(cs$days_between)) cs$days_between else 28
    ),
    expected = res
  )
})

write_json(list(
  version = "1.0.0",
  rounding_rule = "ROUND_HALF_UP",
  n_vectors = length(gv_out),
  vectors = gv_out
), file.path(LOCK_DIR, "golden_vectors_25.json"), auto_unbox = TRUE, pretty = TRUE, na = "null", null = "null")
cat(sprintf(">>> SAVED golden_vectors_25.json (%d deterministic ROUND_HALF_UP vectors)\n", length(gv_out)))
