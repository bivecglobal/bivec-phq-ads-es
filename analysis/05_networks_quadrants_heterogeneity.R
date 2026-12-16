# ==============================================================================
# analysis/05_networks_quadrants_heterogeneity.R
# 1. Stratified Polychoric EBICglasso (gamma=0.50) Networks + Bridge EI
# 2. Fried & Nesse (2015) Symptom Heterogeneity on >190,000 Hispanic PHQ-9
#    + Dual Algorithm BIVEC (Sum >= 10 + DSM Nuclear Criterion PHQ1>=2 | PHQ2>=2)
# 3. 4 Clinical Quadrants (PHQ x GAD) + Agitated Anxiety Item-9 Accelerator
# 4. Large-N Item-9 Safety Audit across ALL PHQ-9 cohorts (>200,000 protocols!)
# 5. Empirical Bipolar Trap analysis on Spain Psychiatric Outpatients (n=370)
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(lavaan)
  library(qgraph)
  library(survey)
  library(jsonlite)
})

options(survey.lonely.psu = "adjust")
set.seed(2026)

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
CLEAN_DIR <- file.path(ROOT, "data", "clean")
OUT_DIR <- file.path(ROOT, "build", "r_chunks")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

pe     <- readRDS(file.path(CLEAN_DIR, "endes_peru_2018_2025.rds"))
nhis   <- readRDS(file.path(CLEAN_DIR, "nhis_us_2019_2022_2025.rds"))
nhanes <- readRDS(file.path(CLEAN_DIR, "nhanes_us_2013_2023.rds"))
sr     <- readRDS(file.path(CLEAN_DIR, "latam_selfreport_cohorts.rds"))
clin   <- readRDS(file.path(CLEAN_DIR, "spain_clinical_outpatients.rds"))

phq9_c <- paste0("PHQ", 1:9)
phq8_c <- paste0("PHQ", 1:8)
gad7_c <- paste0("GAD", 1:7)

# 1. Stratified EBICglasso polychoric networks
run_ebic_net <- function(dt, dep_cols, anx_cols, tag) {
  cols <- c(dep_cols, anx_cols)
  sub <- as.data.frame(dt[rowSums(!is.na(dt[, ..cols])) == length(cols), ..cols])
  df_ord <- as.data.frame(lapply(sub, ordered))
  R <- lavaan::lavCor(df_ord, ordered = cols, output = "cor")
  W <- qgraph::EBICglasso(R, n = nrow(sub), gamma = 0.50, checkPD = TRUE)
  colnames(W) <- rownames(W) <- cols
  n_d <- length(dep_cols); n_a <- length(anx_cols)
  # Bridge Expected Influence (1-step): sum of edge weights to opposite community
  bei <- numeric(length(cols)); names(bei) <- cols
  for (i in seq_len(n_d)) bei[i] <- sum(W[i, (n_d + 1):(n_d + n_a)])
  for (j in (n_d + 1):(n_d + n_a)) bei[j] <- sum(W[j, 1:n_d])

  # Top cross-community bridge edges
  edges <- list()
  for (i in seq_len(n_d)) {
    for (j in (n_d + 1):(n_d + n_a)) {
      if (abs(W[i, j]) > 0.001) {
        edges[[length(edges) + 1]] <- list(from = cols[i], to = cols[j], weight = round(as.numeric(W[i, j]), 4))
      }
    }
  }
  edges <- edges[order(sapply(edges, function(x) abs(x$weight)), decreasing = TRUE)]
  bei_ord <- sort(bei, decreasing = TRUE)
  cat(sprintf("  [NET %s] n=%d | nonzero=%d | Top 4 Bridge EI: %s\n",
              tag, nrow(sub), sum(W[upper.tri(W)] != 0),
              paste(sprintf("%s=%.3f", names(bei_ord)[1:4], bei_ord[1:4]), collapse = ", ")))
  list(
    stratum = tag,
    n = nrow(sub),
    n_nonzero_edges = as.integer(sum(W[upper.tri(W)] != 0)),
    bridge_expected_influence = as.list(round(bei_ord, 4)),
    top_bridge_edges = edges[1:min(10, length(edges))],
    weights_matrix = round(W, 4)
  )
}

cat("=== 1. STRATIFIED POLYCHORIC EBICglasso NETWORKS ===\n")
cali_ad <- sr[cohort_id == "CALI_ADULT" & complete16 == TRUE]
cali_un <- sr[cohort_id == "CALI_UNIV" & complete16 == TRUE]
mx_med  <- sr[cohort_id == "MX_MED" & complete16 == TRUE]
nhis_es <- nhis[spanish_interview == 1 & n_phq8_valid == 8 & n_gad7_valid == 7]

net_ca   <- run_ebic_net(cali_ad, phq9_c, gad7_c, "CALI_ADULT_16")
net_cu   <- run_ebic_net(cali_un, phq9_c, gad7_c, "CALI_UNIV_16")
net_mx   <- run_ebic_net(mx_med,  phq9_c, gad7_c, "MX_MED_16")
net_nhis <- run_ebic_net(nhis_es, phq8_c, gad7_c, "NHIS_US_ES_15")

# Edge replicability across strata (upper triangle correlation)
u_ca <- net_ca$weights_matrix[upper.tri(net_ca$weights_matrix)]
u_cu <- net_cu$weights_matrix[upper.tri(net_cu$weights_matrix)]
u_mx <- net_mx$weights_matrix[upper.tri(net_mx$weights_matrix)]
# 15-node common submatrix between CALI_ADULT and NHIS_US_ES
c15 <- c(phq8_c, gad7_c)
u_ca15 <- net_ca$weights_matrix[c15, c15][upper.tri(net_ca$weights_matrix[c15, c15])]
u_nh15 <- net_nhis$weights_matrix[c15, c15][upper.tri(net_nhis$weights_matrix[c15, c15])]

net_rep <- list(
  r_cali_adult_vs_univ_16 = round(cor(u_ca, u_cu), 3),
  r_cali_adult_vs_mx_16   = round(cor(u_ca, u_mx), 3),
  r_cali_adult_vs_nhis_15 = round(cor(u_ca15, u_nh15), 3)
)
cat(sprintf("  Replicability: CA vs CU=%.3f | CA vs MX=%.3f | CA vs NHIS(15)=%.3f\n",
            net_rep$r_cali_adult_vs_univ_16, net_rep$r_cali_adult_vs_mx_16, net_rep$r_cali_adult_vs_nhis_15))

# 2. FRIED & NESSE (2015) SYMPTOM HETEROGENEITY + DUAL ALGORITHM BIVEC
cat("\n=== 2. FRIED & NESSE (2015) HETEROGENEITY & DUAL ALGORITHM ===\n")
analyze_heterogeneity <- function(dt, tag) {
  sub <- dt[rowSums(!is.na(dt[, ..phq9_c])) == 9]
  M <- as.matrix(sub[, ..phq9_c])
  tot <- rowSums(M)
  pos <- M[tot >= 10, , drop = FALSE]
  n_pos <- nrow(pos)
  # Binary DSM symptom presence (>=2 for items 1..8, >=1 for item 9 per Kroenke/DSM-5 algorithm)
  bin <- cbind(pos[, 1:8, drop = FALSE] >= 2, pos[, 9, drop = FALSE] >= 1)
  pat_bin <- apply(bin, 1, function(r) paste0(as.integer(r), collapse = ""))
  pat_raw <- apply(pos, 1, function(r) paste0(as.integer(r), collapse = ""))
  tab_bin <- sort(table(pat_bin), decreasing = TRUE)
  # DSM-5 Nuclear criterion (PHQ1 >= 2 OR PHQ2 >= 2)
  has_nuc <- (pos[, 1] >= 2) | (pos[, 2] >= 2)
  pct_no_nuc <- 100 * mean(!has_nuc)
  # DSM-5 Major Depressive Syndrome algorithm (>=5 symptoms including PHQ1 or PHQ2)
  dsm_mds <- has_nuc & (rowSums(bin) >= 5)
  # Somatic share (PHQ3+4+5+8) / total
  som_pct <- 100 * rowSums(pos[, c(3, 4, 5, 8), drop = FALSE]) / rowSums(pos)

  cat(sprintf("  [%s] N=%d | PHQ9>=10 n=%d | Unique DSM patterns=%d (Raw=%d) | No nuclear DSM (PHQ1<2&PHQ2<2)=%.1f%% | DSM-MDS=%.1f%% | Top1=%.1f%%\n",
              tag, nrow(sub), n_pos, length(tab_bin), length(unique(pat_raw)),
              pct_no_nuc, 100 * mean(dsm_mds), 100 * tab_bin[1] / n_pos))
  list(
    stratum = tag,
    n_total = nrow(sub),
    n_phq9_ge10 = n_pos,
    unique_dsm_binary_profiles = length(tab_bin),
    unique_raw_03_profiles = length(unique(pat_raw)),
    pct_singleton_dsm_profiles = round(100 * sum(tab_bin == 1) / length(tab_bin), 1),
    most_common_dsm_profile = names(tab_bin)[1],
    most_common_dsm_pct = round(100 * as.numeric(tab_bin[1]) / n_pos, 2),
    pct_ge10_without_nuclear_dsm = round(pct_no_nuc, 2),
    pct_ge10_meeting_dsm_mds_algo = round(100 * mean(dsm_mds), 2),
    somatic_share_mean_pct = round(mean(som_pct), 1),
    somatic_share_p75_pct = round(as.numeric(quantile(som_pct, 0.75)), 1)
  )
}

pe_all_18 <- pe[age >= 18 & n_phq_valid == 9]
pe25_18   <- pe[wave_year == 2025 & age >= 18 & n_phq_valid == 9]
nhanes_hi <- nhanes[hispanic == 1 & n_phq_valid == 9]

het_res <- list(
  ENDES_PE_ALL_2018_2025 = analyze_heterogeneity(pe_all_18, "ENDES_PE_2018_2025"),
  ENDES_PE_2025          = analyze_heterogeneity(pe25_18, "ENDES_PE_2025"),
  NHANES_US_HISP         = analyze_heterogeneity(nhanes_hi, "NHANES_US_HISP"),
  CALI_ADULT             = analyze_heterogeneity(cali_ad, "CALI_ADULT"),
  CALI_UNIV              = analyze_heterogeneity(cali_un, "CALI_UNIV"),
  MX_MED                 = analyze_heterogeneity(mx_med, "MX_MED")
)

# 3. 4 CLINICAL QUADRANTS (PHQ x GAD) + AGITATED ANXIETY ACCELERATOR FOR ITEM 9
cat("\n=== 3. 4 CLINICAL QUADRANTS & AGITATED ANXIETY ITEM-9 ACCELERATOR ===\n")
calc_quadrants <- function(dt, phq_col, gad_col, has_i9 = TRUE, w_col = NULL, tag = "") {
  sub <- copy(dt[!is.na(get(phq_col)) & !is.na(get(gad_col))])
  p <- sub[[phq_col]]; g <- sub[[gad_col]]
  sub[, quad := ifelse(p < 10 & g < 10, "Q1_Sin_malestar",
                       ifelse(p >= 10 & g < 10, "Q2_Depresion_pura",
                              ifelse(p < 10 & g >= 10, "Q3_Ansiedad_pura", "Q4_Comorbilidad_mixta")))]
  q_names <- c("Q1_Sin_malestar", "Q2_Depresion_pura", "Q3_Ansiedad_pura", "Q4_Comorbilidad_mixta")
  res_q <- list()
  for (qn in q_names) {
    m <- sub$quad == qn
    pct <- if (!is.null(w_col)) {
      w <- sub[[w_col]]
      100 * sum(w[m], na.rm = TRUE) / sum(w, na.rm = TRUE)
    } else 100 * mean(m)
    i9_pct <- if (has_i9 && sum(m) > 0) round(100 * mean(sub$PHQ9[m] >= 1, na.rm = TRUE), 2) else NA_real_
    res_q[[qn]] <- list(n = sum(m), pct = round(pct, 2), pct_item9_ge1 = i9_pct)
  }

  # Agitated anxiety accelerator (GAD-7 >= 15 vs GAD-7 < 15 on Item 9 >= 1, both overall AND adjusted for PHQ-8!)
  accel <- NULL
  if (has_i9) {
    sub[, i9_pos := as.integer(PHQ9 >= 1)]
    sub[, gad_sev := as.integer(get(gad_col) >= 15)]
    p_sev <- 100 * mean(sub$i9_pos[sub$gad_sev == 1])
    p_non <- 100 * mean(sub$i9_pos[sub$gad_sev == 0])
    # Adjusted logistic regression controlling for PHQ-8 score!
    sub[, phq8_s := rowSums(.SD), .SDcols = phq8_c]
    m_adj <- glm(i9_pos ~ gad_sev + phq8_s, data = sub, family = binomial())
    or_adj <- exp(coef(m_adj)["gad_sev"])
    ci_adj <- exp(confint.default(m_adj)["gad_sev", ])
    p_adj  <- summary(m_adj)$coefficients["gad_sev", "Pr(>|z|)"]
    # Also among PHQ-8 >= 10 specifically
    sub_d <- sub[phq8_s >= 10]
    p_d_sev <- 100 * mean(sub_d$i9_pos[sub_d$gad_sev == 1])
    p_d_non <- 100 * mean(sub_d$i9_pos[sub_d$gad_sev == 0])
    accel <- list(
      pct_i9_when_gad_ge15 = round(p_sev, 1),
      pct_i9_when_gad_lt15 = round(p_non, 1),
      pct_i9_among_dep_with_gad_ge15 = round(p_d_sev, 1),
      pct_i9_among_dep_with_gad_lt15 = round(p_d_non, 1),
      aOR_gad_ge15_adj_phq8 = round(as.numeric(or_adj), 2),
      aOR_ci_low = round(as.numeric(ci_adj[1]), 2),
      aOR_ci_high = round(as.numeric(ci_adj[2]), 2),
      p_value = signif(p_adj, 3)
    )
    cat(sprintf("  [%s] Q1=%.1f%% Q2=%.1f%% Q3=%.1f%% Q4=%.1f%% | I9 in Q4=%.1f%% | GAD>=15 accel aOR=%.2f [%.2f-%.2f]\n",
                tag, res_q$Q1_Sin_malestar$pct, res_q$Q2_Depresion_pura$pct, res_q$Q3_Ansiedad_pura$pct,
                res_q$Q4_Comorbilidad_mixta$pct, res_q$Q4_Comorbilidad_mixta$pct_item9_ge1,
                accel$aOR_gad_ge15_adj_phq8, accel$aOR_ci_low, accel$aOR_ci_high))
  } else {
    cat(sprintf("  [%s] (weighted) Q1=%.1f%% Q2=%.1f%% Q3=%.1f%% Q4=%.1f%%\n",
                tag, res_q$Q1_Sin_malestar$pct, res_q$Q2_Depresion_pura$pct, res_q$Q3_Ansiedad_pura$pct, res_q$Q4_Comorbilidad_mixta$pct))
  }
  list(stratum = tag, n = nrow(sub), quadrants = res_q, agitated_anxiety_accelerator = accel)
}

quad_res <- list(
  CALI_ADULT = calc_quadrants(cali_ad, "phq9_total", "gad7_total", TRUE, NULL, "CALI_ADULT"),
  CALI_UNIV  = calc_quadrants(cali_un, "phq9_total", "gad7_total", TRUE, NULL, "CALI_UNIV"),
  MX_MED     = calc_quadrants(mx_med,  "phq9_total", "gad7_total", TRUE, NULL, "MX_MED"),
  NHIS_US_ES_WEIGHTED = calc_quadrants(nhis_es[!is.na(weight) & weight > 0], "phq8_total", "gad7_total", FALSE, "weight", "NHIS_US_ES_W")
)

# 4. MASSIVE-N ITEM-9 SAFETY AUDIT (>200,000 protocols across ENDES Peru + NHANES + Cali + MX!)
cat("\n=== 4. MASSIVE-N ITEM-9 SAFETY AUDIT ===\n")
audit_i9 <- function(dt, tag) {
  sub <- dt[rowSums(!is.na(dt[, ..phq9_c])) == 9]
  p8 <- rowSums(sub[, ..phq8_c])
  i9 <- sub$PHQ9
  p9 <- p8 + i9
  n_i9 <- sum(i9 >= 1)
  n_low <- sum(i9 >= 1 & p8 < 10)
  n_min <- sum(i9 >= 1 & p8 <= 4)
  pct_low <- if (n_i9 > 0) 100 * n_low / n_i9 else 0
  r89 <- cor(p8, p9)
  reclass <- 100 * mean(p9 >= 10 & p8 < 10)
  cat(sprintf("  [I9 %s] n=%7d | r(8,9)=%.4f | I9>=1: %6d (%.2f%%) | I9>=1 with PHQ8<10: %5d (%.1f%% of all I9 cases!) | PHQ8<=4: %d\n",
              tag, nrow(sub), r89, n_i9, 100 * n_i9 / nrow(sub), n_low, pct_low, n_min))
  list(
    stratum = tag,
    n = nrow(sub),
    r_phq8_phq9 = round(r89, 4),
    pct_reclassified_pos9_neg8 = round(reclass, 2),
    n_item9_ge1 = n_i9,
    pct_item9_ge1 = round(100 * n_i9 / nrow(sub), 2),
    n_item9_ge1_when_phq8_lt10 = n_low,
    pct_of_item9_cases_under_phq8_lt10 = round(pct_low, 1),
    n_item9_ge1_when_phq8_le4 = n_min
  )
}

i9_audit <- list(
  ENDES_PE_2018_2025 = audit_i9(pe_all_18, "ENDES_PE_2018_2025"),
  ENDES_PE_2025      = audit_i9(pe25_18, "ENDES_PE_2025"),
  NHANES_US_ES       = audit_i9(nhanes[spanish_interview == 1 & n_phq_valid == 9], "NHANES_US_ES"),
  NHANES_US_HISP     = audit_i9(nhanes_hi, "NHANES_US_HISP"),
  CALI_ADULT         = audit_i9(cali_ad, "CALI_ADULT"),
  CALI_UNIV          = audit_i9(cali_un, "CALI_UNIV"),
  MX_MED             = audit_i9(mx_med, "MX_MED")
)

# 5. LIMA, PERU PSYCHIATRIC OUTPATIENTS - YACHAY CLINIC (EMPIRICAL BIPOLAR TRAP)
cat("\n=== 5. EMPIRICAL BIPOLAR TRAP (LIMA PERU YACHAY OUTPATIENTS n=370) ===\n")
clin_grp <- function(sub, lbl) {
  list(
    label = lbl,
    n = nrow(sub),
    phq9_mean = round(mean(sub$phq9_total, na.rm = TRUE), 2),
    phq9_sd   = round(sd(sub$phq9_total, na.rm = TRUE), 2),
    phq9_pct_ge10 = round(100 * mean(sub$phq9_total >= 10, na.rm = TRUE), 1),
    gad7_mean = round(mean(sub$gad7_total, na.rm = TRUE), 2),
    gad7_sd   = round(sd(sub$gad7_total, na.rm = TRUE), 2),
    gad7_pct_ge10 = round(100 * mean(sub$gad7_total >= 10, na.rm = TRUE), 1),
    hcl32_mean = round(mean(sub$hcl32_total, na.rm = TRUE), 2),
    hcl32_pct_ge14 = round(100 * mean(sub$hcl32_total >= 14, na.rm = TRUE), 1),
    mdq_mean = round(mean(sub$mdq_total, na.rm = TRUE), 2)
  )
}
bipolar_trap <- list(
  setting = "Clínica de Salud Mental YACHAY (Lima, Perú; Villarreal-Zegarra, 2025)",
  total_outpatients = clin_grp(clin, "Total ambulatorios psiquiátricos (YACHAY, Lima, Perú)"),
  bipolar_all_tab   = clin_grp(clin[bipolar_tab == 1], "Trastorno Bipolar (TAB, CIE-10 F31.x)"),
  bipolar_dep       = clin_grp(clin[bipolar_dep == 1], "Depresión Bipolar activa (F31.3-F31.5)"),
  unipolar_dep      = clin_grp(clin[unipolar_dep == 1], "Depresión Unipolar (F32/F33)"),
  other_dx          = clin_grp(clin[bipolar_tab == 0 & unipolar_dep == 0], "Otros diagnósticos ambulatorios (ansiedad/adaptativo)")
)
# Statistical test: does PHQ-9 distinguish Bipolar Dep vs Unipolar Dep? (Expect non-significant / overlapping!)
wt_bu <- wilcox.test(clin$phq9_total[clin$bipolar_dep == 1], clin$phq9_total[clin$unipolar_dep == 1])
bipolar_trap$bipolar_vs_unipolar_phq9_wilcox_p <- round(wt_bu$p.value, 3)
cat(sprintf("  Bipolar Dep (n=%d): PHQ9 M=%.2f (%.1f%%>=10), HCL32 M=%.1f | Unipolar Dep (n=%d): PHQ9 M=%.2f (%.1f%%>=10), HCL32 M=%.1f | Wilcox p=%.3f\n",
            bipolar_trap$bipolar_dep$n, bipolar_trap$bipolar_dep$phq9_mean, bipolar_trap$bipolar_dep$phq9_pct_ge10, bipolar_trap$bipolar_dep$hcl32_mean,
            bipolar_trap$unipolar_dep$n, bipolar_trap$unipolar_dep$phq9_mean, bipolar_trap$unipolar_dep$phq9_pct_ge10, bipolar_trap$unipolar_dep$hcl32_mean,
            wt_bu$p.value))

out <- list(
  networks = list(
    CALI_ADULT_16 = net_ca,
    CALI_UNIV_16  = net_cu,
    MX_MED_16     = net_mx,
    NHIS_US_ES_15 = net_nhis,
    replicability = net_rep
  ),
  heterogeneity_dual_algo = het_res,
  quadrants_and_accelerator = quad_res,
  item9_massive_audit = i9_audit,
  bipolar_trap_peru_yachay_clinical = bipolar_trap
)

write_json(out, file.path(OUT_DIR, "05_networks_quadrants_heterogeneity.json"), auto_unbox = TRUE, pretty = TRUE)
cat("\n>>> SAVED 05_networks_quadrants_heterogeneity.json\n")
