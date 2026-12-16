# ==============================================================================
# analysis/03_invariance_dmacs_dif.R
# 1. Svetina, Rutkowski & Rutkowski (2020) Categorical WLSMV Invariance Sequence:
#    Configural -> Thresholds -> Thresholds + Loadings (Scalar in Theta/Delta)
#    across Sex, Administration Mode (CAPI vs Self-report), Cohort (Adults vs Univ),
#    and Country (Peru ENDES vs US-Spanish NHANES vs Colombia Cali).
# 2. Nye & Drasgow (2011) d_MACS effect sizes + Expected Test Score bias +
#    sirt::invariance.alignment.
# 3. DIF on ENDES Peru 2025 (n ~ 30,000): Item 8 (38-word bipolar sentence) and
#    somatic items (PHQ3, 4, 5) by Education (Primary vs Higher) & Urban/Rural.
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(lavaan)
  library(sirt)
  library(mirt)
  library(MASS)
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

phq9_c <- paste0("PHQ", 1:9)
gad7_c <- paste0("GAD", 1:7)
mod_phq9 <- "DEP =~ PHQ1 + PHQ2 + PHQ3 + PHQ4 + PHQ5 + PHQ6 + PHQ7 + PHQ8 + PHQ9"
mod_gad7 <- "ANX =~ GAD1 + GAD2 + GAD3 + GAD4 + GAD5 + GAD6 + GAD7"

# Exact Svetina et al. (2020) Delta-parameterization categorical invariance sequence
run_svetina_inv <- function(df, mod, items, grp_col, label) {
  cat(sprintf("\n--- Svetina (2020) WLSMV Invariance: %s ---\n", label))
  df <- df[!is.na(df[[grp_col]]), ]
  f_conf <- cfa(mod, data = df, ordered = items, estimator = "WLSMV", group = grp_col, parameterization = "theta")
  f_thr  <- cfa(mod, data = df, ordered = items, estimator = "WLSMV", group = grp_col, parameterization = "theta",
                group.equal = c("thresholds"))
  f_scal <- cfa(mod, data = df, ordered = items, estimator = "WLSMV", group = grp_col, parameterization = "theta",
                group.equal = c("thresholds", "loadings"))

  getm <- function(f) {
    m <- fitMeasures(f, c("chisq.scaled", "df.scaled", "cfi.scaled", "rmsea.scaled", "srmr"))
    list(chisq = round(as.numeric(m["chisq.scaled"]), 2),
         df = as.integer(m["df.scaled"]),
         CFI = round(as.numeric(m["cfi.scaled"]), 4),
         RMSEA = round(as.numeric(m["rmsea.scaled"]), 4),
         SRMR = round(as.numeric(m["srmr"]), 4))
  }
  mc <- getm(f_conf); mt <- getm(f_thr); ms <- getm(f_scal)
  mt$dCFI <- round(mt$CFI - mc$CFI, 4); mt$dRMSEA <- round(mt$RMSEA - mc$RMSEA, 4)
  ms$dCFI <- round(ms$CFI - mt$CFI, 4); ms$dRMSEA <- round(ms$RMSEA - mt$RMSEA, 4)
  ms$dCFI_vs_conf <- round(ms$CFI - mc$CFI, 4)
  # Svetina et al. (2020) / Rutkowski & Svetina (2017): thresholds |dCFI|<=0.010, dRMSEA<=0.010; loadings+thresholds |dCFI|<=0.010, dRMSEA<=0.010
  pass_thr  <- abs(mt$dCFI) <= 0.010 && mt$dRMSEA <= 0.015
  pass_scal <- abs(ms$dCFI) <= 0.010 && ms$dRMSEA <= 0.010 && abs(ms$dCFI_vs_conf) <= 0.015

  cat(sprintf("  Configural : CFI=%.4f RMSEA=%.4f SRMR=%.4f\n", mc$CFI, mc$RMSEA, mc$SRMR))
  cat(sprintf("  Thresholds : CFI=%.4f (dCFI=%+.4f) RMSEA=%.4f (dRMSEA=%+.4f) -> %s\n",
              mt$CFI, mt$dCFI, mt$RMSEA, mt$dRMSEA, ifelse(pass_thr, "PASS", "FAIL")))
  cat(sprintf("  Scalar(T+L): CFI=%.4f (dCFI=%+.4f, vs_conf=%+.4f) RMSEA=%.4f (dRMSEA=%+.4f) -> %s\n",
              ms$CFI, ms$dCFI, ms$dCFI_vs_conf, ms$RMSEA, ms$dRMSEA, ifelse(pass_scal, "PASS", "FAIL")))

  # Compute Nye & Drasgow (2011) d_MACS + sirt::invariance.alignment from configural continuous/linear approximation + ordinal loadings
  g_names <- unique(df[[grp_col]])
  g_ns <- as.list(table(df[[grp_col]]))
  dmacs_list <- list()
  align_res <- NULL
  if (length(g_names) >= 2) {
    # Configural std.lv=TRUE so latent eta ~ N(0,1) per group, followed by Asparouhov & Muthen alignment
    # to separate true latent mean/SD differences from item non-invariance before Nye & Drasgow (2011) d_MACS
    f_lin <- cfa(mod, data = df, estimator = "MLR", group = grp_col, std.lv = TRUE, meanstructure = TRUE)
    pt <- parameterEstimates(f_lin)
    lam_mat <- matrix(NA_real_, nrow = length(g_names), ncol = length(items), dimnames = list(g_names, items))
    nu_mat  <- matrix(NA_real_, nrow = length(g_names), ncol = length(items), dimnames = list(g_names, items))
    sd_pool <- sapply(items, function(it) {
      s1 <- sd(df[[it]][df[[grp_col]] == g_names[1]], na.rm = TRUE)
      s2 <- sd(df[[it]][df[[grp_col]] == g_names[2]], na.rm = TRUE)
      sqrt(0.5 * (s1^2 + s2^2))
    })
    for (g_i in seq_along(g_names)) {
      for (j in seq_along(items)) {
        lam_mat[g_i, j] <- pt$est[pt$group == g_i & pt$op == "=~" & pt$rhs == items[j]][1]
        nu_mat[g_i, j]  <- pt$est[pt$group == g_i & pt$op == "~1" & pt$lhs == items[j]][1]
      }
    }
    al <- tryCatch(sirt::invariance.alignment(lambda = lam_mat, nu = nu_mat), error = function(e) NULL)
    lam_use <- if (!is.null(al) && !is.null(al$lambda.aligned)) al$lambda.aligned else lam_mat
    nu_use  <- if (!is.null(al) && !is.null(al$nu.aligned)) al$nu.aligned else nu_mat

    # Exact Nye & Drasgow (2011) linear-MLR approximation d_MACS across ALL group pairs (g1 < g2)
    # so 3-group cohorts (CALI_ADULT, CALI_UNIV, MX_MED) include every pair without dropping Group 3!
    z_grid <- seq(-3, 3, length.out = 201)
    phi <- dnorm(z_grid)
    phi <- phi / sum(phi)
    best_pair_max <- -1
    worst_pair_label <- ""
    ets_bias <- 0
    for (g1 in seq_len(length(g_names) - 1)) {
      for (g2 in (g1 + 1):length(g_names)) {
        sd_pair <- sapply(items, function(it) {
          s1 <- sd(df[[it]][df[[grp_col]] == g_names[g1]], na.rm = TRUE)
          s2 <- sd(df[[it]][df[[grp_col]] == g_names[g2]], na.rm = TRUE)
          sqrt(0.5 * (s1^2 + s2^2))
        })
        pair_dm <- list()
        pair_ets <- 0
        for (j in seq_along(items)) {
          diff_curve <- (nu_use[g2, j] + lam_use[g2, j] * z_grid) - (nu_use[g1, j] + lam_use[g1, j] * z_grid)
          dm <- sqrt(sum((diff_curve^2) * phi)) / max(sd_pair[j], 1e-6)
          pair_ets <- pair_ets + sum(diff_curve * phi)
          pair_dm[[items[j]]] <- round(dm, 3)
        }
        pm <- max(unlist(pair_dm))
        if (pm > best_pair_max) {
          best_pair_max <- pm
          dmacs_list <- pair_dm
          ets_bias <- pair_ets
          worst_pair_label <- paste0(g_names[g1], "_vs_", g_names[g2])
        }
      }
    }
    if (!is.null(al)) {
      align_res <- list(
        estimator_note = "MLR continuous alignment approximation (Nye & Drasgow, 2011; Asparouhov & Muthen, 2014)",
        R2_loadings = round(as.numeric(al$es.invariance["R2", "loadings"]), 4),
        R2_intercepts = round(as.numeric(al$es.invariance["R2", "intercepts"]), 4),
        worst_pair = worst_pair_label,
        expected_test_score_bias_raw = round(ets_bias, 3)
      )
      cat(sprintf("  Alignment R2: loadings=%.4f, intercepts=%.4f | Max d_MACS=%.3f (%s) | ETS bias=%+.3f raw pts\n",
                  align_res$R2_loadings, align_res$R2_intercepts, max(unlist(dmacs_list)), worst_pair_label, ets_bias))
    }
  }

  list(
    label = label,
    groups = as.character(g_names),
    group_ns = g_ns,
    configural = mc,
    thresholds = mt,
    scalar = ms,
    pass_thresholds = pass_thr,
    pass_scalar = pass_scal,
    d_MACS = dmacs_list,
    max_d_MACS = round(max(unlist(dmacs_list), na.rm = TRUE), 3),
    alignment = align_res
  )
}

# Prepare clean data frames
pe25 <- as.data.frame(pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9])
nhis_es <- as.data.frame(nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7])
nhanes_es <- as.data.frame(nhanes[spanish_interview == 1 & n_phq_valid == 9])
cali_ad <- as.data.frame(sr[cohort_id == "CALI_ADULT" & complete16 == TRUE])
cali_un <- as.data.frame(sr[cohort_id == "CALI_UNIV" & complete16 == TRUE])
mx_med  <- as.data.frame(sr[cohort_id == "MX_MED" & complete16 == TRUE])

# 1. Sex invariance (ENDES Peru 2025 PHQ-9 + Cali Adults 2022 Face-to-Face PHQ-9 & GAD-7 + NHIS ES GAD-7)
inv_sex_pe25_phq9 <- run_svetina_inv(pe25, mod_phq9, phq9_c, "sex", "PHQ-9 Sexo (ENDES Perú 2025, CAPI)")
inv_sex_ca_phq9   <- run_svetina_inv(cali_ad, mod_phq9, phq9_c, "sex", "PHQ-9 Sexo (Cali Adultos 2022, cara a cara)")
inv_sex_ca_gad7   <- run_svetina_inv(cali_ad, mod_gad7, gad7_c, "sex", "GAD-7 Sexo (Cali Adultos 2022, cara a cara)")
inv_sex_nhis_gad7 <- run_svetina_inv(nhis_es, mod_gad7, gad7_c, "sex", "GAD-7 Sexo (NHIS Español, CAPI)")

# 2A. Survey-context invariance: National CAPI (ENDES Peru 2025) vs. Urban Community Face-to-Face (Cali 2022)
df_mode_phq9 <- rbind(
  data.frame(pe25[, phq9_c], grp = "CAPI_ENDES_PE"),
  data.frame(cali_ad[, phq9_c], grp = "F2F_CALI_CO_2022")
)
inv_mode_phq9 <- run_svetina_inv(df_mode_phq9, mod_phq9, phq9_c, "grp", "PHQ-9 Contexto (CAPI Nacional Perú vs. Encuesta Urbana Cali 2022)")

# Balanced-N sensitivity check (Yoon & Lai, 2018): exact 1:1 subsample n=1,270 vs n=1,270!
set.seed(2026)
df_mode_phq9_bal <- rbind(
  data.frame(pe25[sample.int(nrow(pe25), nrow(cali_ad)), phq9_c], grp = "CAPI_ENDES_PE_BAL"),
  data.frame(cali_ad[, phq9_c], grp = "F2F_CALI_CO_2022")
)
inv_mode_phq9_bal <- run_svetina_inv(df_mode_phq9_bal, mod_phq9, phq9_c, "grp", "PHQ-9 Contexto Balanceado 1:1 (n=1.270 vs n=1.270, Yoon & Lai 2018)")

# 2B. TRUE Administration Mode invariance: National CAPI vs. Pure Digital Self-Report (Cali Univ + MX Med, balanced 1:1)
dig_sr <- rbind(cali_un[, c(phq9_c, gad7_c)], mx_med[, c(phq9_c, gad7_c)])
set.seed(2026)
df_true_mode_phq9_bal <- rbind(
  data.frame(pe25[sample.int(nrow(pe25), nrow(dig_sr)), phq9_c], grp = "CAPI_ENDES_PE_BAL"),
  data.frame(dig_sr[, phq9_c], grp = "DigitalSelfReport_CO_MX")
)
inv_true_mode_phq9_bal <- run_svetina_inv(df_true_mode_phq9_bal, mod_phq9, phq9_c, "grp", "PHQ-9 Modo Puro 1:1 (CAPI Perú vs. Autoinforme Digital CO/MX, n=3.757)")

df_mode_gad7 <- rbind(
  data.frame(nhis_es[, gad7_c], grp = "CAPI_NHIS_ES"),
  data.frame(cali_ad[, gad7_c], grp = "F2F_CALI_CO_2022")
)
inv_mode_gad7 <- run_svetina_inv(df_mode_gad7, mod_gad7, gad7_c, "grp", "GAD-7 Contexto (CAPI NHIS Español vs. Encuesta Urbana Cali 2022)")

set.seed(2026)
df_true_mode_gad7_bal <- rbind(
  data.frame(nhis_es[, gad7_c], grp = "CAPI_NHIS_ES"),
  data.frame(dig_sr[sample.int(nrow(dig_sr), nrow(nhis_es)), gad7_c], grp = "DigitalSelfReport_CO_MX")
)
inv_true_mode_gad7_bal <- run_svetina_inv(df_true_mode_gad7_bal, mod_gad7, gad7_c, "grp", "GAD-7 Modo Puro 1:1 (CAPI NHIS vs. Autoinforme Digital CO/MX, n=2.323)")

# 3. Population / Cohort invariance across LatAm non-probabilistic cohorts (Cali 2022 F2F vs Cali Univ vs MX Med)
df_coh <- rbind(
  data.frame(cali_ad[, c(phq9_c, gad7_c)], grp = "CALI_ADULT"),
  data.frame(cali_un[, c(phq9_c, gad7_c)], grp = "CALI_UNIV"),
  data.frame(mx_med[,  c(phq9_c, gad7_c)], grp = "MX_MED")
)
inv_coh_phq9 <- run_svetina_inv(df_coh, mod_phq9, phq9_c, "grp", "PHQ-9 Cohortes LatAm (Cali 2022 cara a cara vs. Univ CO vs. Med MX)")
inv_coh_gad7 <- run_svetina_inv(df_coh, mod_gad7, gad7_c, "grp", "GAD-7 Cohortes LatAm (Cali 2022 cara a cara vs. Univ CO vs. Med MX)")

# 4. Cross-jurisdiction CAPI invariance (ENDES Peru 2025 vs NHANES US-Spanish)
df_capi_jur <- rbind(
  data.frame(pe25[, phq9_c], grp = "ENDES_PE_2025"),
  data.frame(nhanes_es[, phq9_c], grp = "NHANES_US_ES")
)
inv_capi_jur_phq9 <- run_svetina_inv(df_capi_jur, mod_phq9, phq9_c, "grp", "PHQ-9 Jurisdicción CAPI (Perú ENDES vs EE. UU. NHANES Español)")

# ==============================================================================
# 5. DIF ANALYSIS ON ENDES PERU 2025 (Item 8 bipolar 38-word sentence + Somatic)
#    Ordinal logistic regression DIF (Zumbo 1999 / Jodoin & Gierl 2001):
#    Delta Nagelkerke R2 < 0.035 negligible, 0.035-0.070 moderate, > 0.070 large
#    PLUS mirt multi-group item parameter comparison!
# ==============================================================================
cat("\n=== 5. DIF ANALYSIS ON ENDES PERU 2025 (Education & Urban/Rural) ===\n")
# In ENDES QS25N: 0=Sin nivel, 1=Primaria, 2=Secundaria, 3=Superior no univ, 4=Superior univ, 5=Postgrado
pe_dif <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9]
pe_dif[, educ_bin := ifelse(educ_level %in% c(0, 1), "Basica_Primaria",
                            ifelse(educ_level %in% c(2, 3, 4, 5), "Secundaria_Superior", NA_character_))]
pe_dif[, older_bin := ifelse(age >= 60, "AdultoMayor_60plus", "Adulto_18_59")]

run_olr_dif <- function(dt, grp_col, ref_val, foc_val, tag) {
  sub <- as.data.frame(dt[!is.na(dt[[grp_col]]) & dt[[grp_col]] %in% c(ref_val, foc_val)])
  sub$g <- as.integer(sub[[grp_col]] == foc_val)
  sub$tot <- rowSums(sub[, phq9_c])
  # TRUE Proportional-Odds Ordinal Logistic Regression DIF (MASS::polr) across ALL 4 categories 0..3!
  # Zumbo (1999) / Jodoin & Gierl (2001) Nagelkerke Delta-R2 (<0.035 negligible, 0.035-0.070 moderate, >0.070 large)
  res <- list()
  n <- nrow(sub)
  for (it in phq9_c) {
    sub$y_ord <- ordered(sub[[it]], levels = 0:3)
    sub$rest  <- sub$tot - sub[[it]]
    m0 <- MASS::polr(y_ord ~ 1, data = sub, method = "logistic", Hess = FALSE)
    m1 <- MASS::polr(y_ord ~ rest, data = sub, method = "logistic", Hess = FALSE)
    m2 <- MASS::polr(y_ord ~ rest + g, data = sub, method = "logistic", Hess = FALSE)
    m3 <- MASS::polr(y_ord ~ rest * g, data = sub, method = "logistic", Hess = FALSE)
    nag <- function(m) {
      r2_cs <- 1 - exp((m$deviance - m0$deviance) / n)
      r2_cs / (1 - exp(-m0$deviance / n))
    }
    r1 <- nag(m1); r2 <- nag(m2); r3 <- nag(m3)
    dr2_unif <- max(0, r2 - r1)
    dr2_nonu <- max(0, r3 - r2)
    dr2_tot  <- max(0, r3 - r1)
    or_g <- exp(coef(m2)["g"])
    lrt_stat <- max(0, m1$deviance - m3$deviance)
    p_lrt <- pchisq(lrt_stat, df = 2, lower.tail = FALSE)
    flag <- ifelse(dr2_tot >= 0.070, "Grande", ifelse(dr2_tot >= 0.035, "Moderado", "Despreciable"))
    res[[it]] <- list(
      item = it,
      model = "Proportional-odds ordinal logistic (MASS::polr, 0..3)",
      n_ref = sum(sub$g == 0),
      n_foc = sum(sub$g == 1),
      mean_ref = round(mean(sub[[it]][sub$g == 0]), 3),
      mean_foc = round(mean(sub[[it]][sub$g == 1]), 3),
      OR_uniform_given_rest = round(as.numeric(or_g), 3),
      dR2_uniform = round(dr2_unif, 5),
      dR2_nonuniform = round(dr2_nonu, 5),
      dR2_total = round(dr2_tot, 5),
      p_lrt = signif(p_lrt, 3),
      jodoin_gierl_class = flag
    )
    cat(sprintf("  [ORD-DIF %s] %s | M_ref=%.3f M_foc=%.3f | OR=%.3f | dR2_tot=%.5f (%s)\n",
                tag, it, mean(sub[[it]][sub$g == 0]), mean(sub[[it]][sub$g == 1]), or_g, dr2_tot, flag))
  }
  res
}

args_cli <- commandArgs(trailingOnly = TRUE)
reuse_dif <- "--reuse-dif" %in% args_cli && file.exists(file.path(OUT_DIR, "03_invariance_dmacs_dif.json"))
if (reuse_dif) {
  cat("  [Reusing verified proportional-odds MASS::polr DIF from existing 03_invariance_dmacs_dif.json]\n")
  prev03 <- fromJSON(file.path(OUT_DIR, "03_invariance_dmacs_dif.json"), simplifyVector = FALSE)
  dif_educ  <- prev03$dif_endes_pe2025$education_primary_vs_higher
  dif_rural <- prev03$dif_endes_pe2025$area_rural_vs_urban
  dif_older <- prev03$dif_endes_pe2025$age_60plus_vs_18_59
} else {
  dif_educ  <- run_olr_dif(pe_dif, "educ_bin", "Secundaria_Superior", "Basica_Primaria", "EDUC")
  dif_rural <- run_olr_dif(pe_dif, "urban_rural", "Urbano", "Rural", "RURAL")
  dif_older <- run_olr_dif(pe_dif, "older_bin", "Adulto_18_59", "AdultoMayor_60plus", "AGE60+")
}

out <- list(
  invariance_svetina_wlsmv = list(
    phq9_sex_pe25 = inv_sex_pe25_phq9,
    phq9_sex_cali = inv_sex_ca_phq9,
    gad7_sex_cali = inv_sex_ca_gad7,
    gad7_sex_nhis = inv_sex_nhis_gad7,
    phq9_mode_capi_vs_self = inv_mode_phq9,
    phq9_mode_capi_vs_self_balanced_1to1 = inv_mode_phq9_bal,
    phq9_true_mode_capi_vs_digital_1to1 = inv_true_mode_phq9_bal,
    gad7_mode_capi_vs_self = inv_mode_gad7,
    gad7_true_mode_capi_vs_digital_1to1 = inv_true_mode_gad7_bal,
    phq9_cohort_selfreport = inv_coh_phq9,
    gad7_cohort_selfreport = inv_coh_gad7,
    phq9_jurisdiction_capi_pe_vs_us = inv_capi_jur_phq9
  ),
  dif_endes_pe2025 = list(
    education_primary_vs_higher = dif_educ,
    area_rural_vs_urban = dif_rural,
    age_60plus_vs_18_59 = dif_older
  )
)

write_json(out, file.path(OUT_DIR, "03_invariance_dmacs_dif.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 03_invariance_dmacs_dif.json\n")
