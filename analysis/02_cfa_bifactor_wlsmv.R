# ==============================================================================
# analysis/02_cfa_bifactor_wlsmv.R
# Strict Ordinal WLSMV CFA & Bifactor Modeling (lavaan, estimator = "WLSMV",
# ordered = TRUE) with Rodriguez, Reise & Haviland (2016) bifactor indices.
# ZERO silent downgrade to ML/MLW (Contract 0.3).
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(lavaan)
  library(jsonlite)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

pe     <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
nhis   <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
nhanes <- readRDS(file.path(CLEAN_DIR, "nhanes_us_2013_2023.rds"))
sr     <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))

extract_fit <- function(fit, label) {
  conv <- isTRUE(tryCatch(lavInspect(fit, "converged"), error = function(e) FALSE))
  if (!conv) {
    cat(sprintf("  %-34s | n=%6d | conv=FALSE (recorded transparently per Contract 0.3)\n", label, nobs(fit)))
    return(list(label = label, estimator = "WLSMV", n = as.integer(nobs(fit)), converged = FALSE, heywood_flag = NA))
  }
  pe_std <- standardizedSolution(fit)
  max_lam <- max(abs(pe_std$est.std[pe_std$op == "=~"]), na.rm = TRUE)
  heywood <- any(pe_std$est.std[pe_std$op == "~~" & pe_std$lhs == pe_std$rhs] < 0, na.rm = TRUE) || (max_lam > 1.0)
  fm <- fitMeasures(fit, c("chisq.scaled", "df.scaled", "cfi.scaled", "tli.scaled", "rmsea.scaled",
                           "rmsea.ci.lower.scaled", "rmsea.ci.upper.scaled", "srmr"))
  cat(sprintf("  %-34s | n=%6d | conv=%s | heywood=%s | CFI=%.3f TLI=%.3f RMSEA=%.3f [%.3f,%.3f] SRMR=%.3f\n",
              label, nobs(fit), conv, heywood, fm["cfi.scaled"], fm["tli.scaled"],
              fm["rmsea.scaled"], fm["rmsea.ci.lower.scaled"], fm["rmsea.ci.upper.scaled"], fm["srmr"]))
  list(
    label = label,
    estimator = "WLSMV",
    n = as.integer(nobs(fit)),
    converged = conv,
    heywood_flag = heywood,
    chisq_scaled = round(as.numeric(fm["chisq.scaled"]), 2),
    df = as.integer(fm["df.scaled"]),
    CFI = round(as.numeric(fm["cfi.scaled"]), 4),
    TLI = round(as.numeric(fm["tli.scaled"]), 4),
    RMSEA = round(as.numeric(fm["rmsea.scaled"]), 4),
    RMSEA_ci_low = round(as.numeric(fm["rmsea.ci.lower.scaled"]), 4),
    RMSEA_ci_high = round(as.numeric(fm["rmsea.ci.upper.scaled"]), 4),
    SRMR = round(as.numeric(fm["srmr"]), 4)
  )
}

rodriguez_indices <- function(fit, dep_items, anx_items) {
  std <- standardizedSolution(fit)
  lam <- std[std$op == "=~", ]
  all_it <- c(dep_items, anx_items)
  g_l   <- sapply(all_it, function(it) lam$est.std[lam$lhs == "G" & lam$rhs == it])
  sd_l  <- sapply(all_it, function(it) { v <- lam$est.std[lam$lhs == "S_DEP" & lam$rhs == it]; if (length(v)) v else 0 })
  sa_l  <- sapply(all_it, function(it) { v <- lam$est.std[lam$lhs == "S_ANX" & lam$rhs == it]; if (length(v)) v else 0 })
  h2    <- pmin(g_l^2 + sd_l^2 + sa_l^2, 0.999)
  u2    <- 1 - h2

  tot_var <- (sum(g_l))^2 + (sum(sd_l))^2 + (sum(sa_l))^2 + sum(u2)
  omega_total <- ((sum(g_l))^2 + (sum(sd_l))^2 + (sum(sa_l))^2) / tot_var
  omega_H     <- (sum(g_l))^2 / tot_var

  # Subscale omega_HS
  idx_d <- seq_along(dep_items)
  idx_a <- (length(dep_items) + 1):length(all_it)
  omega_HS_dep <- (sum(sd_l[idx_d]))^2 / ((sum(g_l[idx_d]))^2 + (sum(sd_l[idx_d]))^2 + sum(u2[idx_d]))
  omega_HS_anx <- (sum(sa_l[idx_a]))^2 / ((sum(g_l[idx_a]))^2 + (sum(sa_l[idx_a]))^2 + sum(u2[idx_a]))

  ECV <- sum(g_l^2) / (sum(g_l^2) + sum(sd_l^2) + sum(sa_l^2))
  k_tot <- length(all_it); k_d <- length(dep_items); k_a <- length(anx_items)
  PUC <- (k_d * k_a) / (k_tot * (k_tot - 1) / 2)
  H_gen <- 1 / (1 + 1 / sum(g_l^2 / pmax(1 - g_l^2, 0.001)))

  loadings_tbl <- lapply(seq_along(all_it), function(i) {
    list(item = all_it[i], G = round(g_l[i], 3), S_DEP = round(sd_l[i], 3), S_ANX = round(sa_l[i], 3))
  })
  cat(sprintf("    Rodriguez (2016): omega_tot=%.3f | omega_H=%.3f | omega_HS_dep=%.3f | omega_HS_anx=%.3f | ECV=%.3f | PUC=%.3f | H=%.3f\n",
              omega_total, omega_H, omega_HS_dep, omega_HS_anx, ECV, PUC, H_gen))
  list(
    omega_total = round(omega_total, 4),
    omega_H = round(omega_H, 4),
    omega_HS_dep = round(omega_HS_dep, 4),
    omega_HS_anx = round(omega_HS_anx, 4),
    ECV = round(ECV, 4),
    PUC = round(PUC, 4),
    H_general = round(H_gen, 4),
    bipolar_s_dep = any(sd_l[idx_d] > 0.05) && any(sd_l[idx_d] < -0.05),
    item_loadings = loadings_tbl
  )
}

mod_phq9_1f <- "DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9"
mod_gad7_1f <- "ANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"
mod_ads16_1f <- "G =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9 + GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"
mod_ads16_2f <- "DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9\nANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"
mod_ads16_bi <- "G =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9 + GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7\nS_DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9\nS_ANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"

mod_ads15_1f <- "G =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"
mod_ads15_2f <- "DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8\nANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"
mod_ads15_bi <- "G =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7\nS_DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8\nS_ANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"

phq9_c <- paste0("PHQ", 1:9)
phq8_c <- paste0("PHQ", 1:8)
gad7_c <- paste0("GAD", 1:7)

pe25 <- as.data.frame(pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9 & !is.na(weight) & weight > 0])
pe25$w_norm <- pe25$weight / mean(pe25$weight)
nhis_es <- as.data.frame(nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7 & !is.na(weight) & weight > 0])
nhis_es$w_norm <- nhis_es$weight / mean(nhis_es$weight)
nhanes_es <- as.data.frame(nhanes[spanish_interview == 1 & n_phq_valid == 9 & !is.na(weight_3cy_es) & weight_3cy_es > 0])
nhanes_es$w_norm <- nhanes_es$weight_3cy_es / mean(nhanes_es$weight_3cy_es)
cali_ad <- as.data.frame(sr[cohort_id == "CALI_ADULT" & complete16 == TRUE])
cali_un <- as.data.frame(sr[cohort_id == "CALI_UNIV" & complete16 == TRUE])
mx_med  <- as.data.frame(sr[cohort_id == "MX_MED" & complete16 == TRUE])

cat("\n=== 1. PHQ-9 1F WLSMV BY STRATUM ===\n")
f_pe25_phq9   <- cfa(mod_phq9_1f, data = pe25, ordered = phq9_c, estimator = "WLSMV", sampling.weights = "w_norm")
f_nhanes_phq9 <- cfa(mod_phq9_1f, data = nhanes_es, ordered = phq9_c, estimator = "WLSMV", sampling.weights = "w_norm")
f_ca_phq9     <- cfa(mod_phq9_1f, data = cali_ad, ordered = phq9_c, estimator = "WLSMV")
f_cu_phq9     <- cfa(mod_phq9_1f, data = cali_un, ordered = phq9_c, estimator = "WLSMV")
f_mx_phq9     <- cfa(mod_phq9_1f, data = mx_med, ordered = phq9_c, estimator = "WLSMV")

cat("\n=== 2. GAD-7 1F WLSMV BY STRATUM ===\n")
f_nhis_gad7 <- cfa(mod_gad7_1f, data = nhis_es, ordered = gad7_c, estimator = "WLSMV", sampling.weights = "w_norm")
f_ca_gad7   <- cfa(mod_gad7_1f, data = cali_ad, ordered = gad7_c, estimator = "WLSMV")
f_cu_gad7   <- cfa(mod_gad7_1f, data = cali_un, ordered = gad7_c, estimator = "WLSMV")
f_mx_gad7   <- cfa(mod_gad7_1f, data = mx_med, ordered = gad7_c, estimator = "WLSMV")

cat("\n=== 3. PHQ-ADS-16 RIVAL MODELS (WLSMV) BY STRATUM ===\n")
run_ads_suite <- function(df, is16 = TRUE, wcol = NULL, tag = "") {
  ic <- if (is16) c(phq9_c, gad7_c) else c(phq8_c, gad7_c)
  m1 <- if (is16) mod_ads16_1f else mod_ads15_1f
  m2 <- if (is16) mod_ads16_2f else mod_ads15_2f
  mb <- if (is16) mod_ads16_bi else mod_ads15_bi
  # Bifactor S-1 (Eid et al., 2017): G defined by all items + single specific residual factor S_ANX (always well-identified!)
  ms1 <- paste0(m1, "\nS_ANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7")

  f1 <- if (is.null(wcol)) cfa(m1, data = df, ordered = ic, estimator = "WLSMV", std.lv = TRUE) else cfa(m1, data = df, ordered = ic, estimator = "WLSMV", std.lv = TRUE, sampling.weights = wcol)
  f2 <- if (is.null(wcol)) cfa(m2, data = df, ordered = ic, estimator = "WLSMV", std.lv = TRUE) else cfa(m2, data = df, ordered = ic, estimator = "WLSMV", std.lv = TRUE, sampling.weights = wcol)
  fb <- if (is.null(wcol)) cfa(mb, data = df, ordered = ic, estimator = "WLSMV", orthogonal = TRUE, std.lv = TRUE) else cfa(mb, data = df, ordered = ic, estimator = "WLSMV", orthogonal = TRUE, std.lv = TRUE, sampling.weights = wcol)
  fs1 <- if (is.null(wcol)) cfa(ms1, data = df, ordered = ic, estimator = "WLSMV", orthogonal = TRUE, std.lv = TRUE) else cfa(ms1, data = df, ordered = ic, estimator = "WLSMV", orthogonal = TRUE, std.lv = TRUE, sampling.weights = wcol)

  r_lat <- standardizedSolution(f2)$est.std[standardizedSolution(f2)$lhs == "DEP" & standardizedSolution(f2)$rhs == "ANX"]
  res1 <- extract_fit(f1, paste0(tag, " 1F"))
  res2 <- extract_fit(f2, paste0(tag, " 2F"))
  res2$r_latent_dep_anx <- round(as.numeric(r_lat), 4)
  resb <- extract_fit(fb, paste0(tag, " Bifactor-Sym"))
  if (isTRUE(resb$converged)) {
    resb$rodriguez <- rodriguez_indices(fb, if (is16) phq9_c else phq8_c, gad7_c)
  }
  ress1 <- extract_fit(fs1, paste0(tag, " Bifactor-(S-1)"))
  if (isTRUE(ress1$converged)) {
    ress1$rodriguez <- rodriguez_indices(fs1, if (is16) phq9_c else phq8_c, gad7_c)
  }
  list(
    model_1f = res1,
    model_2f = res2,
    model_bifactor = resb,
    model_bifactor_s1 = ress1
  )
}

ads_ca   <- run_ads_suite(cali_ad, TRUE, NULL, "CALI_ADULT PHQ-ADS-16")
ads_cu   <- run_ads_suite(cali_un, TRUE, NULL, "CALI_UNIV PHQ-ADS-16")
ads_mx   <- run_ads_suite(mx_med,  TRUE, NULL, "MX_MED PHQ-ADS-16")
ads_nhis <- run_ads_suite(nhis_es, FALSE, "w_norm", "NHIS_ES PHQ-ADS-15")

out <- list(
  phq9_1f_by_stratum = list(
    ENDES_PE_2025 = extract_fit(f_pe25_phq9, "ENDES_PE_2025 PHQ-9 1F (weighted)"),
    NHANES_US_ES  = extract_fit(f_nhanes_phq9, "NHANES_US_ES PHQ-9 1F (weighted)"),
    CALI_ADULT    = extract_fit(f_ca_phq9, "CALI_ADULT PHQ-9 1F"),
    CALI_UNIV     = extract_fit(f_cu_phq9, "CALI_UNIV PHQ-9 1F"),
    MX_MED        = extract_fit(f_mx_phq9, "MX_MED PHQ-9 1F")
  ),
  gad7_1f_by_stratum = list(
    NHIS_US_ES = extract_fit(f_nhis_gad7, "NHIS_US_ES GAD-7 1F (weighted)"),
    CALI_ADULT = extract_fit(f_ca_gad7, "CALI_ADULT GAD-7 1F"),
    CALI_UNIV  = extract_fit(f_cu_gad7, "CALI_UNIV GAD-7 1F"),
    MX_MED     = extract_fit(f_mx_gad7, "MX_MED GAD-7 1F")
  ),
  phq_ads_rival_models = list(
    CALI_ADULT_16 = ads_ca,
    CALI_UNIV_16  = ads_cu,
    MX_MED_16     = ads_mx,
    NHIS_ES_15    = ads_nhis
  )
)

write_json(out, file.path(OUT_DIR, "02_cfa_bifactor_wlsmv.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 02_cfa_bifactor_wlsmv.json (100 % WLSMV ordinal)\n")
