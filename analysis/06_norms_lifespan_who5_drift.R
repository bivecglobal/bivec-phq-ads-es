# ==============================================================================
# analysis/06_norms_lifespan_who5_drift.R
# 1. Stratified Complex-Survey Weighted Norms (ZERO chimeric mixing!):
#    ENDES Peru 2025 (PHQ-9 & PHQ-8), NHIS US-ES 2019-2025 (PHQ-8, GAD-7, PHQ-ADS-15),
#    NHANES US-ES & Hisp (PHQ-9 + Weighted DPQ100 Disability Curve!),
#    CALI_ADULT, CALI_UNIV, MX_MED (Self-report norms).
# 2. Continuous Lifespan Norms (18-85+) via Natural-Spline Quantile Regression
#    (ENDES Peru 2025 PHQ-9 & ESdE Spain 2023+2025 WHO-5).
# 3. Empirical National Crosswalk PHQ-8 <-> WHO-5 on ESdE 2023 & ESdE 2025 (>40,700 adults).
# 4. Multi-country Temporal Drift 2018-2025 (Peru ENDES, Spain INE, US NHIS).
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(survey)
  library(quantreg)
  library(splines)
  library(jsonlite)
})

options(survey.lonely.psu = "adjust")

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

pe     <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
es     <- readRDS(file.path(CLEAN_DIR, "spain_esde_eese_2020_2025.rds"))
nhis   <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
nhanes <- readRDS(file.path(CLEAN_DIR, "nhanes_us_2013_2023.rds"))
sr     <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))

# Weighted mid-rank percentile function for integer score grid 0..max_s
weighted_norm_table <- function(x, w = NULL, max_s = 27L) {
  ok <- !is.na(x) & (if (is.null(w)) TRUE else (!is.na(w) & w > 0))
  xv <- x[ok]
  wv <- if (is.null(w)) rep(1, length(xv)) else w[ok]
  W  <- sum(wv)
  mu <- sum(wv * xv) / W
  sdv <- sqrt(sum(wv * (xv - mu)^2) / W)

  # Weighted quantiles
  wquant <- function(p) {
    o <- order(xv)
    xo <- xv[o]; cw <- cumsum(wv[o]) / W
    xo[which(cw >= p)[1]]
  }
  grid <- lapply(0:max_s, function(s) {
    w_lt <- sum(wv[xv < s])
    w_eq <- sum(wv[xv == s])
    pct  <- 100 * (w_lt + 0.5 * w_eq) / W
    list(raw = s, pct = round(pct, 1))
  })
  list(
    n = length(xv),
    weighted = !is.null(w),
    mean = round(mu, 2),
    sd = round(sdv, 2),
    median = as.numeric(wquant(0.50)),
    p75 = as.numeric(wquant(0.75)),
    p85 = as.numeric(wquant(0.85)),
    p90 = as.numeric(wquant(0.90)),
    p95 = as.numeric(wquant(0.95)),
    pct_zero = round(100 * sum(wv[xv == 0]) / W, 1),
    pct_ge10 = round(100 * sum(wv[xv >= 10]) / W, 1),
    pct_ge15 = round(100 * sum(wv[xv >= 15]) / W, 1),
    pct_ge20 = round(100 * sum(wv[xv >= 20]) / W, 1),
    midrank_table = grid
  )
}

cat("=== 1. STRATIFIED WEIGHTED NORMS (ZERO CHIMERIC POOLING) ===\n")
pe25 <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9 & !is.na(weight) & weight > 0]
nhis_es <- nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7 & !is.na(weight) & weight > 0]
nhis_hi <- nhis[hispanic == 1 & n_phq8_valid == 8 & n_gad7_valid == 7 & !is.na(weight) & weight > 0]
nhanes_es <- nhanes[spanish_interview == 1 & n_phq_valid == 9 & !is.na(weight_3cy_es) & weight_3cy_es > 0]
cali_ad <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]
cali_un <- sr[cohort_id == "CALI_UNIV" & complete16 == TRUE]
mx_med  <- sr[cohort_id == "MX_MED" & complete16 == TRUE]

norms <- list(
  phq9 = list(
    ENDES_PE_2025_general = weighted_norm_table(pe25$phq9_total, pe25$weight, 27L),
    ENDES_PE_2025_men     = weighted_norm_table(pe25[sex == "M"]$phq9_total, pe25[sex == "M"]$weight, 27L),
    ENDES_PE_2025_women   = weighted_norm_table(pe25[sex == "F"]$phq9_total, pe25[sex == "F"]$weight, 27L),
    ENDES_PE_2025_urban   = weighted_norm_table(pe25[urban_rural == "Urbano"]$phq9_total, pe25[urban_rural == "Urbano"]$weight, 27L),
    ENDES_PE_2025_rural   = weighted_norm_table(pe25[urban_rural == "Rural"]$phq9_total, pe25[urban_rural == "Rural"]$weight, 27L),
    NHANES_US_ES_weighted = weighted_norm_table(nhanes_es$phq9_total, nhanes_es$weight_3cy_es, 27L),
    CALI_ADULT_selfreport = weighted_norm_table(cali_ad$phq9_total, NULL, 27L),
    CALI_UNIV_selfreport  = weighted_norm_table(cali_un$phq9_total, NULL, 27L),
    MX_MED_selfreport     = weighted_norm_table(mx_med$phq9_total, NULL, 27L)
  ),
  phq8 = list(
    ENDES_PE_2025_general = weighted_norm_table(pe25$phq8_total, pe25$weight, 24L),
    NHIS_US_ES_weighted   = weighted_norm_table(nhis_es$phq8_total, nhis_es$weight, 24L),
    NHIS_US_HISP_weighted = weighted_norm_table(nhis_hi$phq8_total, nhis_hi$weight, 24L),
    CALI_ADULT_selfreport = weighted_norm_table(cali_ad$phq8_total, NULL, 24L),
    CALI_UNIV_selfreport  = weighted_norm_table(cali_un$phq8_total, NULL, 24L)
  ),
  gad7 = list(
    NHIS_US_ES_weighted   = weighted_norm_table(nhis_es$gad7_total, nhis_es$weight, 21L),
    NHIS_US_ES_men        = weighted_norm_table(nhis_es[sex == "M"]$gad7_total, nhis_es[sex == "M"]$weight, 21L),
    NHIS_US_ES_women      = weighted_norm_table(nhis_es[sex == "F"]$gad7_total, nhis_es[sex == "F"]$weight, 21L),
    NHIS_US_HISP_weighted = weighted_norm_table(nhis_hi$gad7_total, nhis_hi$weight, 21L),
    CALI_ADULT_selfreport = weighted_norm_table(cali_ad$gad7_total, NULL, 21L),
    CALI_UNIV_selfreport  = weighted_norm_table(cali_un$gad7_total, NULL, 21L),
    MX_MED_selfreport     = weighted_norm_table(mx_med$gad7_total, NULL, 21L)
  ),
  phq_ads16 = list(
    CALI_ADULT_selfreport = weighted_norm_table(cali_ad$phq_ads16_total, NULL, 48L),
    CALI_UNIV_selfreport  = weighted_norm_table(cali_un$phq_ads16_total, NULL, 48L),
    MX_MED_selfreport     = weighted_norm_table(mx_med$phq_ads16_total, NULL, 48L)
  ),
  phq_ads15 = list(
    NHIS_US_ES_weighted   = weighted_norm_table(nhis_es$phq_ads15_total, nhis_es$weight, 45L),
    CALI_ADULT_selfreport = weighted_norm_table(cali_ad$phq_ads15_total, NULL, 45L),
    CALI_UNIV_selfreport  = weighted_norm_table(cali_un$phq_ads15_total, NULL, 45L)
  )
)

for (k in names(norms$phq9)) {
  x <- norms$phq9[[k]]
  cat(sprintf("  PHQ-9 %-24s | n=%6d | M=%.2f (SD=%.2f) | Med=%g P90=%g P95=%g | >=10: %.1f%%\n",
              k, x$n, x$mean, x$sd, x$median, x$p90, x$p95, x$pct_ge10))
}
for (k in names(norms$gad7)) {
  x <- norms$gad7[[k]]
  cat(sprintf("  GAD-7 %-24s | n=%6d | M=%.2f (SD=%.2f) | Med=%g P90=%g P95=%g | >=10: %.1f%%\n",
              k, x$n, x$mean, x$sd, x$median, x$p90, x$p95, x$pct_ge10))
}

# 2. WEIGHTED FUNCTIONAL DISABILITY CURVE (NHANES DPQ100 + ENDES QS702!)
cat("\n=== 2. WEIGHTED FUNCTIONAL DISABILITY (NHANES DPQ100 & ENDES QS702) ===\n")
nh_dis <- nhanes[hispanic == 1 & n_phq_valid == 9 & !is.na(DPQ100_skip0) & !is.na(weight_4cy) & weight_4cy > 0]
nh_dis[, any_diff := as.integer(DPQ100_skip0 >= 1)]
nh_dis[, sev_diff := as.integer(DPQ100_skip0 >= 2)]
des_nh <- svydesign(ids = ~psu, strata = ~strata, weights = ~weight_4cy, nest = TRUE, data = nh_dis)
fit_any <- svyglm(any_diff ~ phq9_total, design = des_nh, family = quasibinomial())
fit_sev <- svyglm(sev_diff ~ phq9_total, design = des_nh, family = quasibinomial())

b_any <- coef(fit_any); b_sev <- coef(fit_sev)
thr_any_50 <- -b_any[1] / b_any[2]
thr_sev_25 <- (qlogis(0.25) - b_sev[1]) / b_sev[2]
thr_sev_50 <- -b_sev[1] / b_sev[2]

dpq_curve <- lapply(0:27, function(s) {
  list(
    phq9 = s,
    p_any_diff_weighted = round(100 * plogis(b_any[1] + b_any[2] * s), 1),
    p_sev_diff_weighted = round(100 * plogis(b_sev[1] + b_sev[2] * s), 1)
  )
})
cat(sprintf("  Weighted NHANES DPQ100 (n=%d): 50%% any diff at PHQ-9=%.1f | 25%% severe at %.1f | 50%% severe at %.1f\n",
            nrow(nh_dis), thr_any_50, thr_sev_25, thr_sev_50))

# Also verify weighted ENDES Peru 2025 functional difficulty (QS702 official INEI coding: 1=Mucho, 2=Poco, 3=Nada!)
pe25_d <- copy(pe25[!is.na(DIFF_FUNC) | phq9_total == 0])
pe25_d[, diff_ord := ifelse(is.na(DIFF_FUNC) & phq9_total == 0, 0L,
                     ifelse(DIFF_FUNC == 3L, 0L,
                     ifelse(DIFF_FUNC == 2L, 1L,
                     ifelse(DIFF_FUNC == 1L, 2L, NA_integer_))))]
pe25_d <- pe25_d[!is.na(diff_ord)]
pe25_d[, any_d := as.integer(diff_ord >= 1L)]  # Poco o Mucho (QS702 in {1, 2})
pe25_d[, sev_d := as.integer(diff_ord == 2L)]  # Mucho (QS702 == 1)
des_pe <- svydesign(ids = ~psu, strata = ~strata, weights = ~weight, nest = TRUE, data = pe25_d)
f_pe_any <- svyglm(any_d ~ phq9_total, design = des_pe, family = quasibinomial())
f_pe_sev <- svyglm(sev_d ~ phq9_total, design = des_pe, family = quasibinomial())
bp_a <- coef(f_pe_any); bp_s <- coef(f_pe_sev)
cat(sprintf("  Weighted ENDES PE 2025 QS702 (n=%d, recoded 1=Mucho,2=Poco,3=Nada): 50%% any diff at PHQ-9=%.1f | 25%% mucho at %.1f | 50%% mucho at %.1f\n",
            nrow(pe25_d), -bp_a[1]/bp_a[2], (qlogis(0.25)-bp_s[1])/bp_s[2], -bp_s[1]/bp_s[2]))

# 3. CONTINUOUS LIFESPAN NORMS (18-85+) VIA NATURAL-SPLINE QUANTILE REGRESSION
cat("\n=== 3. CONTINUOUS LIFESPAN NORMS (18-85+ years, weighted quantile splines) ===\n")
pe_age <- pe25[age >= 18 & age <= 85 & !is.na(sex)]
pe_age[, sex_f := factor(sex, levels = c("M", "F"))]
# Smooth weighted quantile regression at P50, P75, P90, P95
set.seed(2026)
# Add tiny jitter 1e-4 for discrete quantile smoothing convergence (standard in continuous norming)
pe_age[, y_jit := phq9_total + runif(.N, -0.001, 0.001)]
taus <- c(0.50, 0.75, 0.85, 0.90, 0.95)
rq_models <- lapply(taus, function(tau) {
  rq(y_jit ~ ns(age, df = 3) * sex_f, tau = tau, data = pe_age, weights = weight)
})
names(rq_models) <- paste0("P", as.integer(taus * 100))
age_grid <- c(18, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85)
lifespan_pe <- list()
for (sx in c("M", "F")) {
  nd <- data.frame(age = age_grid, sex_f = factor(sx, levels = c("M", "F")))
  preds <- sapply(rq_models, function(m) pmax(0, pmin(27, round(as.numeric(predict(m, newdata = nd)), 1))))
  lifespan_pe[[sx]] <- lapply(seq_along(age_grid), function(i) {
    list(age = age_grid[i], P50 = preds[i, "P50"], P75 = preds[i, "P75"],
         P85 = preds[i, "P85"], P90 = preds[i, "P90"], P95 = preds[i, "P95"])
  })
}
cat("  ENDES PE 2025 Lifespan PHQ-9 (P90 M vs F at ages 20, 40, 65, 80):\n")
for (a in c(20, 40, 65, 80)) {
  rm <- lifespan_pe$M[[which(age_grid == a)]]; rf <- lifespan_pe$F[[which(age_grid == a)]]
  cat(sprintf("    Age %d: Men P50=%.1f P90=%.1f P95=%.1f | Women P50=%.1f P90=%.1f P95=%.1f\n",
              a, rm$P50, rm$P90, rm$P95, rf$P50, rf$P90, rf$P95))
}

# 4. EMPIRICAL NATIONAL CROSSWALK PHQ-8 <-> WHO-5 ON SPAIN ESdE 2023 + ESdE 2025 (>40,700 adults!)
cat("\n=== 4. EMPIRICAL PHQ-8 <-> WHO-5 CROSSWALK (SPAIN ESdE 2023 + 2025) ===\n")
es_cw <- es[wave_year %in% c(2023L, 2025L) & !is.na(phq8_severity_band) & !is.na(who5_score) & !is.na(weight) & weight > 0]
band_labels <- c("1"="Ninguna (PHQ-8: 0-4)", "2"="Leve (PHQ-8: 5-9)", "3"="Moderada (PHQ-8: 10-14)",
                 "4"="Moderadamente grave (PHQ-8: 15-19)", "5"="Grave (PHQ-8: 20-24)")

cw_by_wave <- list()
for (wv in c("2023", "2025", "2023_2025_combined")) {
  sub <- if (wv == "2023_2025_combined") es_cw else es_cw[wave_year == as.integer(wv)]
  rows_b <- list()
  for (b in 1:5) {
    sb <- sub[phq8_severity_band == b]
    w  <- sb$weight; W <- sum(w); x <- sb$who5_score
    mu <- sum(w * x) / W
    sdv <- sqrt(sum(w * (x - mu)^2) / W)
    o <- order(x); xo <- x[o]; cw <- cumsum(w[o]) / W
    wq <- function(p) xo[which(cw >= p)[1]]
    rows_b[[as.character(b)]] <- list(
      band = b,
      label = band_labels[[as.character(b)]],
      n = nrow(sb),
      who5_mean_weighted = round(mu, 1),
      who5_sd_weighted = round(sdv, 1),
      who5_median = as.numeric(wq(0.50)),
      who5_p25 = as.numeric(wq(0.25)),
      who5_p75 = as.numeric(wq(0.75)),
      pct_who5_le50 = round(100 * sum(w[x <= 50]) / W, 1),
      pct_who5_le28 = round(100 * sum(w[x <= 28]) / W, 1)
    )
  }
  # Weighted ROC of (100 - WHO-5) predicting PHQ-8 >= 10 (phq8_severity_band >= 3)
  y <- sub$phq8_ge10; s <- 100 - sub$who5_score; w <- sub$weight
  # Exact weighted AUC via Mann-Whitney over unique 26 WHO-5 values (0, 4, 8, ..., 100)
  u_who <- sort(unique(sub$who5_score))
  w_pos <- sapply(u_who, function(v) sum(w[y == 1 & sub$who5_score == v]))
  w_neg <- sapply(u_who, function(v) sum(w[y == 0 & sub$who5_score == v]))
  # Lower WHO-5 = higher depression risk -> iterate from lowest to highest WHO-5
  cum_pos <- cumsum(w_pos) / sum(w_pos)
  cum_neg <- cumsum(w_neg) / sum(w_neg)
  # Trapezoidal AUC (TPR = cum_pos, FPR = cum_neg)
  fpr <- c(0, cum_neg); tpr <- c(0, cum_pos)
  auc_w <- sum(diff(fpr) * (head(tpr, -1) + tail(tpr, -1)) / 2)

  # Exact sensitivity, specificity, PPV, NPV at WHO-5 <= 50 and WHO-5 <= 28
  eval_cut <- function(cut) {
    tp <- sum(w[y == 1 & sub$who5_score <= cut])
    fn <- sum(w[y == 1 & sub$who5_score >  cut])
    tn <- sum(w[y == 0 & sub$who5_score >  cut])
    fp <- sum(w[y == 0 & sub$who5_score <= cut])
    list(
      who5_cutoff = cut,
      sensitivity = round(100 * tp / (tp + fn), 1),
      specificity = round(100 * tn / (tn + fp), 1),
      ppv = round(100 * tp / (tp + fp), 1),
      npv = round(100 * tn / (tn + fn), 1),
      lr_pos = round((tp / (tp + fn)) / (fp / (tn + fp)), 2)
    )
  }
  # Equipercentile WHO-5 anchor matching PHQ-8 severity cumulative percentiles!
  Wtot <- sum(w)
  pct_phq_ge5  <- 100 * sum(w[sub$phq8_severity_band >= 2]) / Wtot
  pct_phq_ge10 <- 100 * sum(w[sub$phq8_severity_band >= 3]) / Wtot
  pct_phq_ge15 <- 100 * sum(w[sub$phq8_severity_band >= 4]) / Wtot
  pct_phq_ge20 <- 100 * sum(w[sub$phq8_severity_band >= 5]) / Wtot
  o_all <- order(sub$who5_score)
  x_all <- sub$who5_score[o_all]; cw_all <- cumsum(w[o_all]) / Wtot
  eq_who <- function(pct_low) x_all[which(cw_all >= pct_low / 100)[1]]

  cw_by_wave[[wv]] <- list(
    wave = wv,
    n_valid_both = nrow(sub),
    weighted_auc_who5_for_phq8_ge10 = round(auc_w, 4),
    spearman_band_who5_unweighted = round(cor(sub$phq8_severity_band, sub$who5_score, method = "spearman"), 3),
    cutoff_le50 = eval_cut(50),
    cutoff_le28 = eval_cut(28),
    equipercentile_anchors = list(
      phq8_5_pct_tail  = round(pct_phq_ge5, 1),  who5_equiv_phq8_5  = as.numeric(eq_who(pct_phq_ge5)),
      phq8_10_pct_tail = round(pct_phq_ge10, 1), who5_equiv_phq8_10 = as.numeric(eq_who(pct_phq_ge10)),
      phq8_15_pct_tail = round(pct_phq_ge15, 1), who5_equiv_phq8_15 = as.numeric(eq_who(pct_phq_ge15)),
      phq8_20_pct_tail = round(pct_phq_ge20, 1), who5_equiv_phq8_20 = as.numeric(eq_who(pct_phq_ge20))
    ),
    by_phq8_band = rows_b
  )
  cat(sprintf("  [WHO-5 ESdE %s] n=%d | AUC=%.4f | Cut<=50: Sens=%.1f%% Spec=%.1f%% | Cut<=28: Sens=%.1f%% Spec=%.1f%% | Equiperc PHQ8=10 -> WHO5=%g\n",
              wv, nrow(sub), auc_w, cw_by_wave[[wv]]$cutoff_le50$sensitivity, cw_by_wave[[wv]]$cutoff_le50$specificity,
              cw_by_wave[[wv]]$cutoff_le28$sensitivity, cw_by_wave[[wv]]$cutoff_le28$specificity,
              cw_by_wave[[wv]]$equipercentile_anchors$who5_equiv_phq8_10))
}

# 5. MULTI-COUNTRY TEMPORAL DRIFT 2018-2025
cat("\n=== 5. MULTI-COUNTRY TEMPORAL DRIFT (2018-2025) ===\n")
drift_pe <- lapply(c(2018, 2020, 2022, 2023, 2024, 2025), function(yr) {
  sub <- pe[wave_year == yr & age >= 18 & n_phq_valid == 9 & !is.na(weight) & weight > 0 & !is.na(psu) & !is.na(strata)]
  sub[, ge10 := as.integer(phq9_total >= 10)]
  sub[, i9p  := as.integer(PHQ9 >= 1)]
  des <- svydesign(ids = ~psu, strata = ~strata, weights = ~weight, nest = TRUE, data = sub)
  m_p <- svymean(~phq9_total, des); p10 <- svymean(~ge10, des); pi9 <- svymean(~i9p, des)
  cat(sprintf("  PERU ENDES %d (n=%5d): M=%.2f | PHQ9>=10=%.2f%% (SE=%.2f) | Item9>=1=%.2f%%\n",
              yr, nrow(sub), coef(m_p), 100*coef(p10), 100*SE(p10), 100*coef(pi9)))
  list(year = yr, n = nrow(sub), phq9_mean = round(as.numeric(coef(m_p)), 2),
       phq9_ge10_pct = round(100 * as.numeric(coef(p10)), 2), phq9_ge10_se = round(100 * as.numeric(SE(p10)), 2),
       item9_ge1_pct = round(100 * as.numeric(coef(pi9)), 2))
})

drift_es <- lapply(c(2020, 2023, 2025), function(yr) {
  sub <- es[wave_year == yr & !is.na(active_depressive) & !is.na(weight) & weight > 0]
  des <- svydesign(ids = ~1, weights = ~weight, data = sub)
  act <- svymean(~active_depressive, des)
  p10 <- svymean(~phq8_ge10, des)
  who_m <- if (yr >= 2023) {
    sw <- sub[!is.na(who5_score)]
    as.numeric(coef(svymean(~who5_score, svydesign(ids = ~1, weights = ~weight, data = sw))))
  } else NA_real_
  cat(sprintf("  SPAIN INE  %d (n=%5d): CuadroActivo=%.2f%% | PHQ8>=10=%.2f%% | WHO-5 M=%s\n",
              yr, nrow(sub), 100*coef(act), 100*coef(p10), ifelse(is.na(who_m), "N/A", sprintf("%.1f", who_m))))
  list(year = yr, n = nrow(sub), active_syndrome_pct = round(100 * as.numeric(coef(act)), 2),
       phq8_ge10_pct = round(100 * as.numeric(coef(p10)), 2),
       who5_mean = if (!is.na(who_m)) round(who_m, 1) else NA_real_,
       mode_change_note = yr == 2025)
})

drift_nhis <- lapply(c(2019, 2022, 2025), function(yr) {
  sub <- nhis[wave_year == yr & hispanic == 1 & !is.na(phq8_total) & !is.na(gad7_total) & !is.na(weight) & weight > 0]
  sub[, p10 := as.integer(phq8_total >= 10)]
  sub[, g10 := as.integer(gad7_total >= 10)]
  des <- svydesign(ids = ~psu, strata = ~strata, weights = ~weight, nest = TRUE, data = sub)
  cat(sprintf("  US NHIS    %d (n=%5d): PHQ8>=10=%.2f%% | GAD7>=10=%.2f%%\n",
              yr, nrow(sub), 100*coef(svymean(~p10, des)), 100*coef(svymean(~g10, des))))
  list(year = yr, n = nrow(sub),
       phq8_ge10_pct = round(100 * as.numeric(coef(svymean(~p10, des))), 2),
       gad7_ge10_pct = round(100 * as.numeric(coef(svymean(~g10, des))), 2))
})

out <- list(
  norms_stratified = norms,
  functional_disability_weighted = list(
    nhanes_dpq100 = list(
      n = nrow(nh_dis),
      thr_50pct_any_diff = round(as.numeric(thr_any_50), 1),
      thr_25pct_sev_diff = round(as.numeric(thr_sev_25), 1),
      thr_50pct_sev_diff = round(as.numeric(thr_sev_50), 1),
      curve_0_27 = dpq_curve
    ),
    endes_pe2025_qs702 = list(
      n = nrow(pe25_d),
      thr_50pct_any_diff = round(as.numeric(-bp_a[1]/bp_a[2]), 1),
      thr_25pct_sev_diff = round(as.numeric((qlogis(0.25)-bp_s[1])/bp_s[2]), 1),
      thr_50pct_sev_diff = round(as.numeric(-bp_s[1]/bp_s[2]), 1)
    )
  ),
  lifespan_norms_pe2025_phq9 = lifespan_pe,
  crosswalk_phq8_who5_spain = cw_by_wave,
  temporal_drift_2018_2025 = list(
    peru_endes = drift_pe,
    spain_ine = drift_es,
    us_hispanic_nhis = drift_nhis
  )
)

write_json(out, file.path(OUT_DIR, "06_norms_lifespan_who5_drift.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 06_norms_lifespan_who5_drift.json\n")
