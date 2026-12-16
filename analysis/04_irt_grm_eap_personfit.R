# ==============================================================================
# analysis/04_irt_grm_eap_personfit.R
# Samejima Graded Response Model (mirt) by homogeneous stratum +
# Exact Sum-Score -> EAP(theta) -> Hispanic T (M=50, SD=10) + SE(theta) lookup +
# Individualized IRT-RCI matrix + Person-Fit l_z* (Zh) & Guttman errors!
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(mirt)
  library(jsonlite)
})

set.seed(2026)

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

pe   <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
nhis <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
sr   <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))

phq9_c <- paste0("PHQ", 1:9)
phq8_c <- paste0("PHQ", 1:8)
gad7_c <- paste0("GAD", 1:7)

# Count Guttman errors on ordered item difficulty
guttman_errors <- function(M) {
  # Order items from easiest (highest mean) to hardest (lowest mean)
  ord <- order(colMeans(M), decreasing = TRUE)
  Mo <- M[, ord, drop = FALSE]
  k <- ncol(Mo)
  err <- integer(nrow(Mo))
  for (i in 1:(k - 1)) {
    for (j in (i + 1):k) {
      err <- err + as.integer(Mo[, j] > Mo[, i])
    }
  }
  err
}

fit_grm_stratum <- function(dt, cols, stratum_id, max_n = 12000L) {
  cat(sprintf("\n--- mirt GRM Calibration: %s (%d items) ---\n", stratum_id, length(cols)))
  sub <- as.data.frame(dt[rowSums(!is.na(dt[, ..cols])) == length(cols), ..cols])
  n_full <- nrow(sub)
  sub_used <- if (n_full > max_n) {
    set.seed(2026)
    sub[sample.int(n_full, max_n), , drop = FALSE]
  } else sub

  mod <- mirt(sub_used, 1, itemtype = "graded", verbose = FALSE, SE = TRUE,
              technical = list(NCYCLES = 1000))
  co <- coef(mod, IRTpars = TRUE, simplify = TRUE)$items
  items_out <- lapply(seq_len(nrow(co)), function(i) {
    list(
      item = rownames(co)[i],
      a  = round(as.numeric(co[i, "a"]), 3),
      b1 = round(as.numeric(co[i, "b1"]), 3),
      b2 = round(as.numeric(co[i, "b2"]), 3),
      b3 = round(as.numeric(co[i, "b3"]), 3)
    )
  })

  # Test information curve & CSEM across theta grid
  th_grid <- seq(-3.0, 4.0, by = 0.05)
  info_v  <- as.numeric(testinfo(mod, matrix(th_grid)))
  tcc_v   <- as.numeric(expected.test(mod, matrix(th_grid)))
  pk_i    <- which.max(info_v)
  rel_v   <- info_v / (info_v + 1)
  rel80   <- range(th_grid[rel_v >= 0.80])

  # Exact sum-score -> EAP(theta) + SE(theta) via Lord-Wingersky / mirt::fscores(..., method="EAPsum")
  eap_sum <- as.data.frame(fscores(mod, method = "EAPsum", full.scores = FALSE, verbose = FALSE))
  # Columns: Sum.Score, F1, SE_F1, observed, expected
  max_raw <- 3L * length(cols)
  eap_table <- lapply(0:max_raw, function(s) {
    row_i <- which(eap_sum$Sum.Score == s)
    th <- as.numeric(eap_sum$F1[row_i])
    se <- as.numeric(eap_sum$SE_F1[row_i])
    t_hisp <- 50 + 10 * th
    # Individualized latent RCI95 in theta units: 1.96 * sqrt(2) * SE(theta) at same level (exact Z_RCI uses both T1 & T2 SEs)
    z_thresh_same <- 1.96 * sqrt(2) * se
    # Also compute exact minimum raw score delta from s to achieve |Z_RCI| >= 1.96!
    all_th <- as.numeric(eap_sum$F1)
    all_se <- as.numeric(eap_sum$SE_F1)
    all_s  <- as.integer(eap_sum$Sum.Score)
    z_vec  <- (all_th - th) / sqrt(se^2 + all_se^2)
    up_hits   <- all_s[all_s > s & z_vec >= 1.96]
    down_hits <- all_s[all_s < s & z_vec <= -1.96]
    list(
      raw = s,
      theta_eap = round(th, 4),
      se_theta = round(se, 4),
      T_hisp_eap = round(t_hisp, 2),
      SE_T = round(10 * se, 2),
      min_raw_for_deterioration_95 = if (length(up_hits)) min(up_hits) else NA_integer_,
      max_raw_for_improvement_95   = if (length(down_hits)) max(down_hits) else NA_integer_
    )
  })

  # Person-Fit l_z* (Zh) directly on fitted mirt model (Drasgow, Levine & Williams, 1985) + Guttman errors
  pf_tbl <- tryCatch(mirt::personfit(mod, method = "EAP", stats.only = TRUE), error = function(e) NULL)
  pf_zh  <- if (!is.null(pf_tbl) && "Zh" %in% names(pf_tbl)) as.numeric(pf_tbl$Zh) else NULL
  # Explicitly exclude all-zero & all-max extreme patterns (raw==0 or raw==max_raw) so zero-inflated
  # respondents do not dilute the aberrant-response denominator! Report BOTH full & non-extreme rates.
  rs_sub <- rowSums(as.matrix(sub_used))
  non_ext_mask <- (rs_sub > 0L) & (rs_sub < max_raw)
  gutt <- guttman_errors(as.matrix(sub_used))
  pf_n <- nrow(sub_used)
  zh_ne <- if (!is.null(pf_zh)) pf_zh[non_ext_mask & is.finite(pf_zh)] else numeric(0)
  zh_fl <- if (!is.null(pf_zh)) pf_zh[is.finite(pf_zh)] else numeric(0)
  pf_summary <- list(
    n_evaluated = pf_n,
    n_non_extreme_zh = length(zh_ne),
    pct_extreme_excluded = round(100 * (1 - mean(non_ext_mask)), 1),
    pct_aberrant_zh_lt_m2_non_extreme = if (length(zh_ne)) round(100 * mean(zh_ne < -2.0), 2) else NA_real_,
    pct_aberrant_zh_lt_m25_non_extreme = if (length(zh_ne)) round(100 * mean(zh_ne < -2.5), 2) else NA_real_,
    pct_aberrant_zh_lt_m2_full = if (length(zh_fl)) round(100 * mean(zh_fl < -2.0), 2) else NA_real_,
    zh_p01_non_extreme = if (length(zh_ne)) round(as.numeric(quantile(zh_ne, 0.01)), 3) else NA_real_,
    zh_p05_non_extreme = if (length(zh_ne)) round(as.numeric(quantile(zh_ne, 0.05)), 3) else NA_real_,
    guttman_p95 = as.integer(quantile(gutt, 0.95)),
    guttman_p99 = as.integer(quantile(gutt, 0.99)),
    guttman_mean = round(mean(gutt), 2)
  )

  cat(sprintf("  n_full=%d (cal=%d, non_ext=%d) | peak I=%.2f at theta=%.2f (raw=%.1f) | rel>=0.80 in [%.2f, %.2f] | Zh<-2(non_ext)=%.2f%% (full=%.2f%%) | Guttman P99=%d\n",
              n_full, nrow(sub_used), pf_summary$n_non_extreme_zh, info_v[pk_i], th_grid[pk_i], tcc_v[pk_i], rel80[1], rel80[2],
              ifelse(is.na(pf_summary$pct_aberrant_zh_lt_m2_non_extreme), -1, pf_summary$pct_aberrant_zh_lt_m2_non_extreme),
              ifelse(is.na(pf_summary$pct_aberrant_zh_lt_m2_full), -1, pf_summary$pct_aberrant_zh_lt_m2_full),
              pf_summary$guttman_p99))

  list(
    stratum_id = stratum_id,
    n_full = n_full,
    n_calibrated = nrow(sub_used),
    seed = 2026L,
    peak_info = round(info_v[pk_i], 2),
    peak_theta = round(th_grid[pk_i], 2),
    peak_expected_raw = round(tcc_v[pk_i], 1),
    theta_range_rel80 = round(rel80, 2),
    items = items_out,
    eap_sum_table = eap_table,
    person_fit = pf_summary,
    curve = list(
      theta = round(th_grid, 2),
      info  = round(info_v, 3),
      tcc   = round(tcc_v, 2),
      rel   = round(rel_v, 4)
    )
  )
}

pe25    <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9]
nhis_es <- nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7]
cali_ad <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]
cali_un <- sr[cohort_id == "CALI_UNIV" & complete16 == TRUE]

out <- list(
  phq9_ENDES_PE_2025 = fit_grm_stratum(pe25, phq9_c, "ENDES_PE_2025_PHQ9", max_n = 12000L),
  phq9_CALI_ADULT    = fit_grm_stratum(cali_ad, phq9_c, "CALI_ADULT_PHQ9"),
  phq9_CALI_UNIV     = fit_grm_stratum(cali_un, phq9_c, "CALI_UNIV_PHQ9"),
  gad7_NHIS_US_ES    = fit_grm_stratum(nhis_es, gad7_c, "NHIS_US_ES_GAD7"),
  gad7_CALI_ADULT    = fit_grm_stratum(cali_ad, gad7_c, "CALI_ADULT_GAD7"),
  gad7_CALI_UNIV     = fit_grm_stratum(cali_un, gad7_c, "CALI_UNIV_GAD7")
)

write_json(out, file.path(OUT_DIR, "04_irt_grm_eap_personfit.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 04_irt_grm_eap_personfit.json\n")
