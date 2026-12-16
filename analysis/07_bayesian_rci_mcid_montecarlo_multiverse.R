# ==============================================================================
# analysis/07_bayesian_rci_mcid_montecarlo_multiverse.R
# 1. Bayesian PPV / NPV & Stratum Likelihood Ratios (LR+) across base rates 5%, 15%, 40%
# 2. Stratified ETM + RCI 90/95% + 3D Longitudinal Decision Matrix (RCI + MCID >=20%)
# 3. Monte Carlo 10,000-Simulation Zero-Inflated Sample Size Power Tables (vs G*Power)
# 4. Multiverse Sensitivity Analysis (WLSMV vs MLW, weighted vs unweighted)
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(lavaan)
  library(jsonlite)
})

set.seed(2026)

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")

pe     <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
nhis   <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
sr     <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))
r01    <- fromJSON(file.path(OUT_DIR, "01_reliability_stratified.json"))
r02    <- fromJSON(file.path(OUT_DIR, "02_cfa_bifactor_wlsmv.json"))

# 1. BAYESIAN PPV / NPV TABLES (Exact Bayes' theorem using IPD / diagnostic meta-analyses)
# PHQ-9 >= 10: Negeri et al. (2021, BMJ) semi-structured interview Sens=0.85, Spec=0.85 (LR+ = 5.67, LR- = 0.18)
# GAD-7 >= 10: Plummer et al. (2016, Gen Hosp Psych) Sens=0.74, Spec=0.83 (LR+ = 4.35, LR- = 0.31)
# GAD-7 >= 8 : Plummer et al. (2016, Gen Hosp Psych) optimal cutoff Sens=0.83, Spec=0.84 (LR+ = 5.19, LR- = 0.20)
cat("=== 1. BAYESIAN PPV / NPV TABLE ===\n")
calc_bayes <- function(sens, spec, prevs = c(0.05, 0.10, 0.15, 0.25, 0.40), label) {
  lr_pos <- sens / (1 - spec)
  lr_neg <- (1 - sens) / spec
  rows <- lapply(prevs, function(p) {
    ppv <- (sens * p) / (sens * p + (1 - spec) * (1 - p))
    npv <- (spec * (1 - p)) / (spec * (1 - p) + (1 - sens) * p)
    cat(sprintf("  [%s] Prev=%2.0f%% -> PPV=%5.1f%% | NPV=%5.1f%% (LR+=%.2f, LR-=%.2f)\n",
                label, 100 * p, 100 * ppv, 100 * npv, lr_pos, lr_neg))
    list(prevalence_pct = round(100 * p, 1), ppv_pct = round(100 * ppv, 1), npv_pct = round(100 * npv, 1),
         false_positive_pct_of_positives = round(100 * (1 - ppv), 1))
  })
  list(scale = label, sens = sens, spec = spec, lr_pos = round(lr_pos, 2), lr_neg = round(lr_neg, 2), by_prevalence = rows)
}

bayes_tables <- list(
  phq9_ge10_negeri2021         = calc_bayes(0.85, 0.85, label = "PHQ-9 >= 10 (Negeri et al., 2021)"),
  gad7_ge10_plummer2016        = calc_bayes(0.74, 0.83, label = "GAD-7 >= 10 (Plummer et al., 2016)"),
  gad7_ge8_plummer2016_optimal = calc_bayes(0.83, 0.84, label = "GAD-7 >= 8 óptimo (Plummer et al., 2016)")
)

# 2. STRATIFIED ETM + RCI 90/95% + MCID 20% (Kounali et al., 2022)
cat("\n=== 2. STRATIFIED ETM & RCI (OWN STRATUM RELIABILITY + OPERATIONAL r_tt) ===\n")
calc_rci_row <- function(label, sd_val, omega_local, r_tt_ref, r_tt_src) {
  etm_w <- sd_val * sqrt(1 - omega_local)
  rci95_w <- 1.96 * sqrt(2) * etm_w
  etm_r <- sd_val * sqrt(1 - r_tt_ref)
  rci90_r <- 1.645 * sqrt(2) * etm_r
  rci95_r <- 1.96 * sqrt(2) * etm_r
  cat(sprintf("  %-28s | SD=%.2f | w=%.3f -> RCI95(w)=%.2f (%d) | r_tt=%.2f -> RCI90=%.2f, RCI95=%.2f (%d pts)\n",
              label, sd_val, omega_local, rci95_w, ceiling(rci95_w), r_tt_ref, rci90_r, rci95_r, ceiling(rci95_r)))
  list(
    stratum = label, sd = round(sd_val, 2), omega_local = round(omega_local, 3),
    etm_omega = round(etm_w, 2), rci95_omega_exact = round(rci95_w, 2), rci95_omega_pts = as.integer(ceiling(rci95_w)),
    r_tt_ref = r_tt_ref, r_tt_source = r_tt_src,
    etm_rtt = round(etm_r, 2), rci90_rtt_exact = round(rci90_r, 2), rci95_rtt_exact = round(rci95_r, 2),
    rci95_rtt_pts = as.integer(ceiling(rci95_r))
  )
}

rci_rows <- list(
  phq9_ENDES_PE_2025 = calc_rci_row("PHQ-9 Perú Adultos (ENDES 2025)", r01$phq9$by_stratum$ENDES_PE_2025$sd_total, r01$phq9$by_stratum$ENDES_PE_2025$omega, 0.84, "Kroenke et al. (2001) 48h"),
  phq9_CALI_ADULT    = calc_rci_row("PHQ-9 Colombia Adultos (Cali 2022, cara a cara)", r01$phq9$by_stratum$CALI_ADULT$sd_total, r01$phq9$by_stratum$CALI_ADULT$omega, 0.84, "Kroenke et al. (2001) 48h"),
  phq9_CALI_UNIV     = calc_rci_row("PHQ-9 Universitarios (Autoinf. digital)", r01$phq9$by_stratum$CALI_UNIV$sd_total, r01$phq9$by_stratum$CALI_UNIV$omega, 0.84, "Kroenke et al. (2001) 48h"),
  gad7_NHIS_US_ES    = calc_rci_row("GAD-7 EE. UU. Español (NHIS CAPI)", r01$gad7$by_stratum$NHIS_US_ES$sd_total, r01$gad7$by_stratum$NHIS_US_ES$omega, 0.83, "Spitzer et al. (2006) 7d"),
  gad7_CALI_ADULT    = calc_rci_row("GAD-7 Colombia Adultos (Cali 2022, cara a cara)", r01$gad7$by_stratum$CALI_ADULT$sd_total, r01$gad7$by_stratum$CALI_ADULT$omega, 0.83, "Spitzer et al. (2006) 7d"),
  gad7_CALI_UNIV     = calc_rci_row("GAD-7 Universitarios (Autoinf. digital)", r01$gad7$by_stratum$CALI_UNIV$sd_total, r01$gad7$by_stratum$CALI_UNIV$omega, 0.83, "Spitzer et al. (2006) 7d"),
  ads16_CALI_ADULT   = calc_rci_row("PHQ-ADS-16 Adultos (Cali 2022, cara a cara)", r01$phq_ads16$by_stratum$CALI_ADULT$sd_total, r01$phq_ads16$by_stratum$CALI_ADULT$omega, 0.85, "Cota operativa conservadora v1.0"),
  ads16_CALI_UNIV    = calc_rci_row("PHQ-ADS-16 Universitarios (Autoinf. digital)", r01$phq_ads16$by_stratum$CALI_UNIV$sd_total, r01$phq_ads16$by_stratum$CALI_UNIV$omega, 0.85, "Cota operativa conservadora v1.0")
)

# 3. MONTE CARLO 10,000-SIMULATION ZERO-INFLATED SAMPLE SIZE POWER TABLES
cat("\n=== 3. MONTE CARLO 10,000-SIM POWER FOR ZERO-INFLATED DISTRIBUTIONS ===\n")
# Compare parametric normal G*Power formula vs REAL empirical bootstrap power under zero-inflation
# Test two-group Wilcoxon/Welch comparison for 20% and 30% proportional reduction (Kounali MCID!)
# and Cohen's d = 0.20, 0.30, 0.50!
pe25_v  <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9]$phq9_total
ca_p_v  <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]$phq9_total
cu_p_v  <- sr[cohort_id == "CALI_UNIV" & complete16 == TRUE]$phq9_total
ca_g_v  <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]$gad7_total
nh_g_v  <- nhis[spanish_interview == 1 & !is.na(gad7_total)]$gad7_total

find_n_for_80pct_power <- function(emp_vec, effect_type, effect_val, max_s, n_sims = 10000L) {
  # Construct realistic stochastic treated population on exact empirical zero-inflated distribution:
  #  - For proportional reduction: individual response heterogeneity r_i ~ TruncNormal(effect_val, sd=0.12, [0, 0.85])
  #    plus randomized Bernoulli integer rounding (eliminates deterministic rounding & variance collapse!)
  #  - For Cohen's d reduction: calibrate stochastic reduction shift on positive scores (with zero floor) so
  #    exact empirical mean difference / pooled SD matches target d within +/-0.002!
  set.seed(2026)
  mu0 <- mean(emp_vec); sd0 <- sd(emp_vec)
  big_ctrl <- sample(emp_vec, 100000L, replace = TRUE)

  if (effect_type == "prop_red") {
    r_ind <- pmin(0.85, pmax(0.0, rnorm(length(big_ctrl), mean = effect_val, sd = 0.12)))
    y_cont <- pmax(0, big_ctrl * (1 - r_ind))
    fl <- floor(y_cont)
    treated_pool <- as.integer(fl + rbinom(length(big_ctrl), 1L, y_cont - fl))
  } else {
    # Target exact reduction Cohen's d = effect_val (symptom reduction, preserving zero floor!)
    # Binary-search scaling parameter lambda so (mean(ctrl) - mean(trt)) / sd_pooled == effect_val
    lo_s <- 0.0; hi_s <- 1.0
    u_rnd <- runif(length(big_ctrl))
    for (iter in 1:24) {
      mid_s <- 0.5 * (lo_s + hi_s)
      y_c <- pmax(0, big_ctrl - mid_s * sd0 * 2.5)
      fl <- floor(y_c)
      y_t <- fl + as.integer(u_rnd < (y_c - fl))
      sdp <- sqrt(0.5 * (var(big_ctrl) + var(y_t)))
      d_now <- (mean(big_ctrl) - mean(y_t)) / sdp
      if (d_now < effect_val) lo_s <- mid_s else hi_s <- mid_s
    }
    y_c <- pmax(0, big_ctrl - 0.5 * (lo_s + hi_s) * sd0 * 2.5)
    fl <- floor(y_c)
    treated_pool <- as.integer(fl + as.integer(u_rnd < (y_c - fl)))
  }

  mu_t <- mean(treated_pool); sd_t <- sd(treated_pool)
  sd_pool_emp <- sqrt(0.5 * (sd0^2 + sd_t^2))
  d_emp <- abs(mu0 - mu_t) / sd_pool_emp
  # G*Power normal two-sample reference N per group using the exact target effect d_ref
  d_ref <- if (effect_type == "prop_red") (effect_val * mu0) / sd0 else effect_val
  n_gpower <- ceiling(2 * ((1.96 + 0.84162) / d_ref)^2)

  sim_power <- function(n_grp, B = 2000L) {
    x_ctrl <- matrix(sample(emp_vec, n_grp * B, replace = TRUE), nrow = n_grp, ncol = B)
    x_trt  <- matrix(sample(treated_pool, n_grp * B, replace = TRUE), nrow = n_grp, ncol = B)
    m1 <- colMeans(x_ctrl); m2 <- colMeans(x_trt)
    v1 <- colSums((x_ctrl - rep(m1, each = n_grp))^2) / (n_grp - 1)
    v2 <- colSums((x_trt  - rep(m2, each = n_grp))^2) / (n_grp - 1)
    se <- sqrt((v1 + v2) / n_grp)
    tstat <- abs(m1 - m2) / pmax(se, 1e-9)
    df_w <- ((v1 + v2) / n_grp)^2 / (((v1 / n_grp)^2 + (v2 / n_grp)^2) / (n_grp - 1))
    crit <- qt(0.975, df = pmax(df_w, 2))
    mean(tstat > crit)
  }

  # Bracket & binary search, then verify final N with exact 10,000 sims guaranteeing >= 80.0% power!
  lo <- max(15L, as.integer(floor(n_gpower * 0.5)))
  hi <- as.integer(ceiling(n_gpower * 2.0))
  while (sim_power(hi, 1500L) < 0.805 && hi < 6000L) hi <- as.integer(hi * 1.5)
  while (hi - lo > 4L) {
    mid <- as.integer((lo + hi) %/% 2L)
    if (sim_power(mid, 2000L) >= 0.805) hi <- mid else lo <- mid
  }
  p_exact_10k <- sim_power(hi, n_sims)
  while (p_exact_10k < 0.800 && hi < 6000L) {
    hi <- hi + max(3L, as.integer(round(hi * 0.02)))
    p_exact_10k <- sim_power(hi, n_sims)
  }
  p_at_gpower <- sim_power(n_gpower, 4000L)

  # Non-parametric Mann-Whitney / Wilcoxon sensitivity check (1,000 sims at final N)
  w_hits <- 0L
  for (b in seq_len(1000L)) {
    xc <- sample(emp_vec, hi, replace = TRUE)
    xt <- sample(treated_pool, hi, replace = TRUE)
    if (suppressWarnings(wilcox.test(xc, xt)$p.value) < 0.05) w_hits <- w_hits + 1L
  }

  list(
    n_per_group_gpower_normal = as.integer(n_gpower),
    actual_power_at_gpower_n_pct = round(100 * p_at_gpower, 1),
    n_per_group_mc_10k_80pct = as.integer(hi),
    achieved_power_10k_pct = round(100 * p_exact_10k, 1),
    wilcoxon_power_at_mc_n_pct = round(100 * w_hits / 1000, 1),
    empirical_cohen_d = round(d_emp, 3),
    inflation_ratio_vs_gpower = round(hi / n_gpower, 2),
    pct_zeros = round(100 * mean(emp_vec == 0), 1),
    mean_baseline = round(mu0, 2),
    sd_baseline = round(sd0, 2),
    mean_treated = round(mu_t, 2),
    sd_treated = round(sd_t, 2)
  )
}

mc_rows <- list()
configs <- list(
  list(id = "PHQ9_ENDES_PE_red20", label = "PHQ-9 Adultos CAPI (Perú ENDES 2025)",       vec = pe25_v, et = "prop_red", ev = 0.20, ms = 27, desc = "Reducción 20 % (MCID Kounali)"),
  list(id = "PHQ9_ENDES_PE_red30", label = "PHQ-9 Adultos CAPI (Perú ENDES 2025)",       vec = pe25_v, et = "prop_red", ev = 0.30, ms = 27, desc = "Reducción 30 %"),
  list(id = "PHQ9_CALI_AD_red20",  label = "PHQ-9 Adultos Cali 2022 (cara a cara)",      vec = ca_p_v, et = "prop_red", ev = 0.20, ms = 27, desc = "Reducción 20 % (MCID Kounali)"),
  list(id = "PHQ9_CALI_AD_red30",  label = "PHQ-9 Adultos Cali 2022 (cara a cara)",      vec = ca_p_v, et = "prop_red", ev = 0.30, ms = 27, desc = "Reducción 30 %"),
  list(id = "PHQ9_CALI_UN_red20",  label = "PHQ-9 Universitarios (Autoinf. digital)",    vec = cu_p_v, et = "prop_red", ev = 0.20, ms = 27, desc = "Reducción 20 % (MCID Kounali)"),
  list(id = "PHQ9_CALI_UN_d030",   label = "PHQ-9 Universitarios (Autoinf. digital)",    vec = cu_p_v, et = "cohen_d",  ev = 0.30, ms = 27, desc = "Efecto d = 0,30"),
  list(id = "GAD7_NHIS_ES_red25",  label = "GAD-7 Adultos CAPI (EE. UU. Español)",       vec = nh_g_v, et = "prop_red", ev = 0.25, ms = 21, desc = "Reducción 25 %"),
  list(id = "GAD7_CALI_AD_red20",  label = "GAD-7 Adultos Cali 2022 (cara a cara)",      vec = ca_g_v, et = "prop_red", ev = 0.20, ms = 21, desc = "Reducción 20 %"),
  list(id = "GAD7_CALI_AD_d030",   label = "GAD-7 Adultos Cali 2022 (cara a cara)",      vec = ca_g_v, et = "cohen_d",  ev = 0.30, ms = 21, desc = "Efecto d = 0,30")
)

for (cf in configs) {
  r <- find_n_for_80pct_power(cf$vec, cf$et, cf$ev, cf$ms, n_sims = 10000L)
  r$scenario_id <- cf$id; r$stratum <- cf$label; r$effect <- cf$desc
  mc_rows[[cf$id]] <- r
  cat(sprintf("  %-22s (%s) | %%0=%.1f%% | G*Power N=%4d (real pwr=%.1f%%) -> MC-10k N=%4d (ratio=%.2fx)\n",
              cf$id, cf$desc, r$pct_zeros, r$n_per_group_gpower_normal, r$actual_power_at_gpower_n_pct,
              r$n_per_group_mc_10k_80pct, r$inflation_ratio_vs_gpower))
}

# 4. MULTIVERSE SENSITIVITY ANALYSIS (WLSMV vs MLR/MLW & weighted vs unweighted)
cat("\n=== 4. MULTIVERSE SENSITIVITY ANALYSIS ===\n")
phq9_c <- paste0("PHQ", 1:9)
gad7_c <- paste0("GAD", 1:7)
pe25_df <- as.data.frame(pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9 & !is.na(weight) & weight > 0])
pe25_df$w_norm <- pe25_df$weight / mean(pe25_df$weight)
ca_df <- as.data.frame(sr[cohort_id == "CALI_ADULT" & complete16 == TRUE])

f_pe_wlsmv_unw <- cfa("DEP =~ PHQ1+PHQ2+PHQ3+PHQ4+PHQ5+PHQ6+PHQ7+PHQ8+PHQ9", data = pe25_df, ordered = phq9_c, estimator = "WLSMV")
f_pe_mlr_unw   <- cfa("DEP =~ PHQ1+PHQ2+PHQ3+PHQ4+PHQ5+PHQ6+PHQ7+PHQ8+PHQ9", data = pe25_df, estimator = "MLR")
f_ca_mlr_bi    <- cfa("G =~ PHQ1+PHQ2+PHQ3+PHQ4+PHQ5+PHQ6+PHQ7+PHQ8+PHQ9+GAD1+GAD2+GAD3+GAD4+GAD5+GAD6+GAD7\nS_DEP =~ PHQ1+PHQ2+PHQ3+PHQ4+PHQ5+PHQ6+PHQ7+PHQ8+PHQ9\nS_ANX =~ GAD1+GAD2+GAD3+GAD4+GAD5+GAD6+GAD7",
                      data = ca_df, estimator = "MLR", orthogonal = TRUE, std.lv = TRUE)

bi_ref <- if (isTRUE(r02$phq_ads_rival_models$CALI_ADULT_16$model_bifactor$converged)) {
  r02$phq_ads_rival_models$CALI_ADULT_16$model_bifactor
} else {
  r02$phq_ads_rival_models$CALI_ADULT_16$model_bifactor_s1
}

multiverse <- list(
  pe25_phq9_wlsmv_weighted   = list(CFI = r02$phq9_1f_by_stratum$ENDES_PE_2025$CFI, RMSEA = r02$phq9_1f_by_stratum$ENDES_PE_2025$RMSEA, SRMR = r02$phq9_1f_by_stratum$ENDES_PE_2025$SRMR),
  pe25_phq9_wlsmv_unweighted = list(CFI = round(as.numeric(fitMeasures(f_pe_wlsmv_unw, "cfi.scaled")), 4), RMSEA = round(as.numeric(fitMeasures(f_pe_wlsmv_unw, "rmsea.scaled")), 4), SRMR = round(as.numeric(fitMeasures(f_pe_wlsmv_unw, "srmr")), 4)),
  pe25_phq9_mlr_continuous   = list(CFI = round(as.numeric(fitMeasures(f_pe_mlr_unw, "cfi.scaled")), 4), RMSEA = round(as.numeric(fitMeasures(f_pe_mlr_unw, "rmsea.scaled")), 4), SRMR = round(as.numeric(fitMeasures(f_pe_mlr_unw, "srmr")), 4)),
  cali_ads16_bifactor_wlsmv  = list(CFI = bi_ref$CFI, RMSEA = bi_ref$RMSEA, SRMR = bi_ref$SRMR, model_label = bi_ref$label),
  cali_ads16_bifactor_mlr    = list(CFI = round(as.numeric(fitMeasures(f_ca_mlr_bi, "cfi.scaled")), 4), RMSEA = round(as.numeric(fitMeasures(f_ca_mlr_bi, "rmsea.scaled")), 4), SRMR = round(as.numeric(fitMeasures(f_ca_mlr_bi, "srmr")), 4))
)
cat(sprintf("  Multiverse PE25 PHQ-9: WLSMV(w) CFI=%.4f RMSEA=%.4f | WLSMV(unw) CFI=%.4f RMSEA=%.4f | MLR(cont) CFI=%.4f RMSEA=%.4f\n",
            multiverse$pe25_phq9_wlsmv_weighted$CFI, multiverse$pe25_phq9_wlsmv_weighted$RMSEA,
            multiverse$pe25_phq9_wlsmv_unweighted$CFI, multiverse$pe25_phq9_wlsmv_unweighted$RMSEA,
            multiverse$pe25_phq9_mlr_continuous$CFI, multiverse$pe25_phq9_mlr_continuous$RMSEA))

out <- list(
  bayesian_ppv_npv = bayes_tables,
  rci_stratified = rci_rows,
  mcid_kounali2022 = list(
    phq9_moderate_pct_reduction = 20,
    gad7_moderate_pct_reduction = 20,
    response_pct_reduction = 50,
    remission_cutoff = 10,
    citation = "Kounali et al. (2022), Psychological Medicine, 52(10), 1875-1882"
  ),
  montecarlo_power_10k = mc_rows,
  multiverse_sensitivity = multiverse
)

write_json(out, file.path(OUT_DIR, "07_bayesian_rci_mcid_montecarlo_multiverse.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 07_bayesian_rci_mcid_montecarlo_multiverse.json\n")
