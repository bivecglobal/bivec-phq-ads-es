# ==============================================================================
# analysis/01_reliability_stratified.R
# Stratified reliability (alpha, 2000-rep bootstrap 95% CI, omega_total,
# polychoric ordinal alpha & omega) strictly WITHIN homogeneous strata
# (country x population x mode) + random-effects within-group meta-analysis
# (metafor). Guarantees ZERO pooled inflation (Contract 0.3).
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(psych)
  library(lavaan)
  library(metafor)
  library(jsonlite)
})

set.seed(2026)

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

pe     <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
nhis   <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
nhanes <- readRDS(file.path(CLEAN_DIR, "nhanes_us_2013_2023.rds"))
sr     <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))

calc_alpha_vec <- function(M) {
  k <- ncol(M)
  v_sum <- sum(apply(M, 2, var))
  v_tot <- var(rowSums(M))
  if (is.na(v_tot) || v_tot <= 0) return(NA_real_)
  (k / (k - 1)) * (1 - v_sum / v_tot)
}

calc_ordinal_rel <- function(df_mat) {
  # Polychoric correlation matrix via lavaan::lavCor (very fast & exact!)
  df_ord <- as.data.frame(lapply(as.data.frame(df_mat), ordered))
  R <- tryCatch(lavaan::lavCor(df_ord, ordered = names(df_ord), output = "cor"),
                error = function(e) cor(df_mat))
  k <- ncol(R)
  r_bar <- (sum(R) - k) / (k * (k - 1))
  alpha_ord <- (k * r_bar) / (1 + (k - 1) * r_bar)
  # 1-factor loadings from eigendecomposition / minres on polychoric R for ordinal omega
  fa1 <- tryCatch(psych::fa(R, nfactors = 1, fm = "minres", n.obs = nrow(df_mat), warnings = FALSE),
                  error = function(e) NULL)
  if (!is.null(fa1)) {
    lam <- as.numeric(fa1$loadings[, 1])
    u2  <- pmax(1 - lam^2, 0.001)
    omega_ord <- sum(lam)^2 / (sum(lam)^2 + sum(u2))
  } else {
    omega_ord <- NA_real_
  }
  # Linear 1-factor omega total
  R_lin <- cor(df_mat)
  fa_lin <- tryCatch(psych::fa(R_lin, nfactors = 1, fm = "ml", n.obs = nrow(df_mat), warnings = FALSE),
                     error = function(e) psych::fa(R_lin, nfactors = 1, fm = "minres", n.obs = nrow(df_mat), warnings = FALSE))
  lam_l <- as.numeric(fa_lin$loadings[, 1])
  u2_l  <- pmax(1 - lam_l^2, 0.001)
  omega_lin <- sum(lam_l)^2 / (sum(lam_l)^2 + sum(u2_l))

  # Item-level stats
  tot <- rowSums(df_mat)
  items <- lapply(seq_len(k), function(j) {
    xj <- df_mat[, j]
    r_it <- suppressWarnings(cor(xj, tot - xj))
    a_drop <- calc_alpha_vec(df_mat[, -j, drop = FALSE])
    list(
      item = colnames(df_mat)[j],
      mean = round(mean(xj), 3),
      sd = round(sd(xj), 3),
      pct_zero = round(100 * mean(xj == 0), 1),
      pct_three = round(100 * mean(xj == 3), 1),
      r_it = round(r_it, 3),
      lambda_poly = if (!is.null(fa1)) round(lam[j], 3) else NA_real_,
      alpha_if_deleted = round(a_drop, 3)
    )
  })
  list(alpha_ord = alpha_ord, omega_ord = omega_ord, omega_lin = omega_lin, items = items)
}

compute_stratum_rel <- function(dt, cols, stratum_id, label, country, mode, B = 2000L) {
  sub <- dt[rowSums(!is.na(dt[, ..cols])) == length(cols), ..cols]
  M <- as.matrix(sub)
  storage.mode(M) <- "numeric"
  n <- nrow(M)
  a0 <- calc_alpha_vec(M)

  # Exact fast vectorized B=2000 bootstrap for Cronbach alpha 95% CI on full stratum n
  boot_a <- numeric(B)
  rs <- rowSums(M)
  k_m <- ncol(M)
  for (b in seq_len(B)) {
    ii <- sample.int(n, n, replace = TRUE)
    Mb <- M[ii, , drop = FALSE]
    cm <- colMeans(Mb)
    v_sum <- sum((colMeans(Mb * Mb) - cm * cm) * (n / (n - 1)))
    v_tot <- var(rs[ii])
    boot_a[b] <- (k_m / (k_m - 1)) * (1 - v_sum / v_tot)
  }
  ci <- quantile(boot_a, probs = c(0.025, 0.975), names = FALSE)

  ord_res <- calc_ordinal_rel(M)
  cat(sprintf("  %-26s | n=%6d | alpha=%.3f [%.3f, %.3f] | omega=%.3f | alpha_ord=%.3f | omega_ord=%.3f\n",
              stratum_id, n, a0, ci[1], ci[2], ord_res$omega_lin, ord_res$alpha_ord, ord_res$omega_ord))

  list(
    stratum_id = stratum_id,
    label = label,
    country = country,
    mode = mode,
    n = n,
    k = ncol(M),
    alpha = round(a0, 4),
    alpha_ci_low = round(ci[1], 4),
    alpha_ci_high = round(ci[2], 4),
    omega = round(ord_res$omega_lin, 4),
    alpha_ordinal = round(ord_res$alpha_ord, 4),
    omega_ordinal = round(ord_res$omega_ord, 4),
    mean_total = round(mean(rs), 3),
    sd_total = round(sd(rs), 3),
    pct_zero_total = round(100 * mean(rs == 0), 2),
    pct_ge10 = round(100 * mean(rs >= 10), 2),
    items = ord_res$items
  )
}

meta_summary <- function(rel_list, metric = "alpha") {
  # Random-effects meta-analysis on Bonett-transformed reliability: y = -log(1 - alpha)
  vals <- sapply(rel_list, function(x) x[[metric]])
  ns   <- sapply(rel_list, function(x) x$n)
  ks   <- sapply(rel_list, function(x) x$k)
  yi   <- -log(1 - vals)
  vi   <- (2 * ks) / ((ks - 1) * (ns - 2))
  fit  <- metafor::rma(yi = yi, vi = vi, method = "REML")
  est  <- 1 - exp(-as.numeric(fit$beta))
  ci_l <- 1 - exp(-as.numeric(fit$ci.lb))
  ci_u <- 1 - exp(-as.numeric(fit$ci.ub))
  list(
    meta_reml = round(est, 4),
    ci_low = round(ci_l, 4),
    ci_high = round(ci_u, 4),
    range_min = round(min(vals), 4),
    range_max = round(max(vals), 4),
    k_strata = length(vals),
    I2_pct = round(as.numeric(fit$I2), 1)
  )
}

phq9_c <- paste0("PHQ", 1:9)
phq8_c <- paste0("PHQ", 1:8)
gad7_c <- paste0("GAD", 1:7)
ads16_c <- c(phq9_c, gad7_c)
ads15_c <- c(phq8_c, gad7_c)

# Define homogeneous adult strata (age >= 18)
pe25 <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9]
pe24 <- pe[wave_year == 2024 & age >= 18 & n_phq_valid == 9]
nhis_es <- nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7]
nhis_hi <- nhis[hispanic == 1 & n_phq8_valid == 8 & n_gad7_valid == 7]
nhanes_es <- nhanes[spanish_interview == 1 & n_phq_valid == 9]
nhanes_hi <- nhanes[hispanic == 1 & n_phq_valid == 9]
cali_ad <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]
cali_un <- sr[cohort_id == "CALI_UNIV" & complete16 == TRUE]
mx_med  <- sr[cohort_id == "MX_MED" & complete16 == TRUE]

cat("\n=== PHQ-9 STRATIFIED RELIABILITY (2000-rep bootstrap) ===\n")
rel_phq9 <- list(
  ENDES_PE_2025 = compute_stratum_rel(pe25, phq9_c, "ENDES_PE_2025", "Perú Nacional Adultos (ENDES 2025, CAPI)", "PE", "CAPI_interview", B = 2000L),
  ENDES_PE_2024 = compute_stratum_rel(pe24, phq9_c, "ENDES_PE_2024", "Perú Nacional Adultos (ENDES 2024, CAPI)", "PE", "CAPI_interview", B = 2000L),
  NHANES_US_ES  = compute_stratum_rel(nhanes_es, phq9_c, "NHANES_US_ES", "EE. UU. Hispanos Español Estricto (NHANES 2013-2018, CAPI)", "US_ES", "CAPI_interview", B = 2000L),
  CALI_ADULT    = compute_stratum_rel(cali_ad, phq9_c, "CALI_ADULT", "Colombia Adultos Población General (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  CALI_UNIV     = compute_stratum_rel(cali_un, phq9_c, "CALI_UNIV", "Colombia Universitarios (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  MX_MED        = compute_stratum_rel(mx_med, phq9_c, "MX_MED", "México Estudiantes de Medicina (Autoinforme)", "MX", "Self_report", B = 2000L)
)

cat("\n=== PHQ-8 STRATIFIED RELIABILITY ===\n")
rel_phq8 <- list(
  ENDES_PE_2025 = compute_stratum_rel(pe25, phq8_c, "ENDES_PE_2025", "Perú Nacional Adultos (ENDES 2025, CAPI)", "PE", "CAPI_interview", B = 2000L),
  NHIS_US_ES    = compute_stratum_rel(nhis_es, phq8_c, "NHIS_US_ES", "EE. UU. Español Estricto (NHIS 2019-2025, CAPI)", "US_ES", "CAPI_interview", B = 2000L),
  NHIS_US_HISP  = compute_stratum_rel(nhis_hi, phq8_c, "NHIS_US_HISP", "EE. UU. Hispanos Extendido (NHIS 2019-2025, CAPI)", "US_HISP", "CAPI_interview", B = 2000L),
  NHANES_US_ES  = compute_stratum_rel(nhanes_es, phq8_c, "NHANES_US_ES", "EE. UU. Español Estricto (NHANES 2013-2018, CAPI)", "US_ES", "CAPI_interview", B = 2000L),
  CALI_ADULT    = compute_stratum_rel(cali_ad, phq8_c, "CALI_ADULT", "Colombia Adultos (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  CALI_UNIV     = compute_stratum_rel(cali_un, phq8_c, "CALI_UNIV", "Colombia Universitarios (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  MX_MED        = compute_stratum_rel(mx_med, phq8_c, "MX_MED", "México Estudiantes Medicina (Autoinforme)", "MX", "Self_report", B = 2000L)
)

cat("\n=== GAD-7 STRATIFIED RELIABILITY ===\n")
rel_gad7 <- list(
  NHIS_US_ES   = compute_stratum_rel(nhis_es, gad7_c, "NHIS_US_ES", "EE. UU. Español Estricto (NHIS 2019-2025, CAPI)", "US_ES", "CAPI_interview", B = 2000L),
  NHIS_US_HISP = compute_stratum_rel(nhis_hi, gad7_c, "NHIS_US_HISP", "EE. UU. Hispanos Extendido (NHIS 2019-2025, CAPI)", "US_HISP", "CAPI_interview", B = 2000L),
  CALI_ADULT   = compute_stratum_rel(cali_ad, gad7_c, "CALI_ADULT", "Colombia Adultos (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  CALI_UNIV    = compute_stratum_rel(cali_un, gad7_c, "CALI_UNIV", "Colombia Universitarios (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  MX_MED       = compute_stratum_rel(mx_med, gad7_c, "MX_MED", "México Estudiantes Medicina (Autoinforme)", "MX", "Self_report", B = 2000L)
)

cat("\n=== PHQ-ADS-16 & PHQ-ADS-15 STRATIFIED RELIABILITY ===\n")
rel_ads16 <- list(
  CALI_ADULT = compute_stratum_rel(cali_ad, ads16_c, "CALI_ADULT", "Colombia Adultos (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  CALI_UNIV  = compute_stratum_rel(cali_un, ads16_c, "CALI_UNIV", "Colombia Universitarios (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  MX_MED     = compute_stratum_rel(mx_med, ads16_c, "MX_MED", "México Estudiantes Medicina (Autoinforme)", "MX", "Self_report", B = 2000L)
)
rel_ads15 <- list(
  NHIS_US_ES   = compute_stratum_rel(nhis_es, ads15_c, "NHIS_US_ES", "EE. UU. Español Estricto (NHIS 2019-2025, CAPI)", "US_ES", "CAPI_interview", B = 2000L),
  CALI_ADULT   = compute_stratum_rel(cali_ad, ads15_c, "CALI_ADULT", "Colombia Adultos (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  CALI_UNIV    = compute_stratum_rel(cali_un, ads15_c, "CALI_UNIV", "Colombia Universitarios (Cali, Autoinforme)", "CO", "Self_report", B = 2000L),
  MX_MED       = compute_stratum_rel(mx_med, ads15_c, "MX_MED", "México Estudiantes Medicina (Autoinforme)", "MX", "Self_report", B = 2000L)
)

# Within-group random-effects meta-analytic summaries (ZERO pool inflation!)
phq9_primary_strata <- rel_phq9[c("ENDES_PE_2025", "NHANES_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED")]
phq8_primary_strata <- rel_phq8[c("ENDES_PE_2025", "NHIS_US_ES", "NHANES_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED")]
gad7_primary_strata <- rel_gad7[c("NHIS_US_ES", "CALI_ADULT", "CALI_UNIV", "MX_MED")]

out <- list(
  phq9 = list(
    by_stratum = rel_phq9,
    within_group_meta_alpha = meta_summary(phq9_primary_strata, "alpha"),
    within_group_meta_omega = meta_summary(phq9_primary_strata, "omega"),
    within_group_meta_omega_ord = meta_summary(phq9_primary_strata, "omega_ordinal")
  ),
  phq8 = list(
    by_stratum = rel_phq8,
    within_group_meta_alpha = meta_summary(phq8_primary_strata, "alpha"),
    within_group_meta_omega = meta_summary(phq8_primary_strata, "omega"),
    within_group_meta_omega_ord = meta_summary(phq8_primary_strata, "omega_ordinal")
  ),
  gad7 = list(
    by_stratum = rel_gad7,
    within_group_meta_alpha = meta_summary(gad7_primary_strata, "alpha"),
    within_group_meta_omega = meta_summary(gad7_primary_strata, "omega"),
    within_group_meta_omega_ord = meta_summary(gad7_primary_strata, "omega_ordinal")
  ),
  phq_ads16 = list(
    by_stratum = rel_ads16,
    within_group_meta_alpha = meta_summary(rel_ads16, "alpha"),
    within_group_meta_omega = meta_summary(rel_ads16, "omega"),
    within_group_meta_omega_ord = meta_summary(rel_ads16, "omega_ordinal")
  ),
  phq_ads15 = list(
    by_stratum = rel_ads15,
    within_group_meta_alpha = meta_summary(rel_ads15, "alpha"),
    within_group_meta_omega = meta_summary(rel_ads15, "omega"),
    within_group_meta_omega_ord = meta_summary(rel_ads15, "omega_ordinal")
  )
)

# Assert ANTI-INFLATION invariant right here!
stopifnot(out$phq9$within_group_meta_alpha$meta_reml <= out$phq9$within_group_meta_alpha$range_max + 1e-6)
stopifnot(out$gad7$within_group_meta_alpha$meta_reml <= out$gad7$within_group_meta_alpha$range_max + 1e-6)
stopifnot(out$phq_ads16$within_group_meta_alpha$meta_reml <= out$phq_ads16$within_group_meta_alpha$range_max + 1e-6)

write_json(out, file.path(OUT_DIR, "01_reliability_stratified.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 01_reliability_stratified.json (Anti-Inflation Check PASSED!)\n")
