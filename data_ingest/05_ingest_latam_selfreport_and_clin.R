# ==============================================================================
# data_ingest/05_ingest_latam_selfreport_and_clin.R
# Ingests self-report academic cohorts (Cali Adults, Cali Students, MX Med)
# AND Spain Psychiatric Outpatients (Figshare 30944546: CIE-10 F31.x, HCL-32, MDQ, PHQ-9, GAD-7)
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(readxl)
  library(jsonlite)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
RAW_DIR <- file.path(ROOT, "data", "raw")
OUT_DIR <- file.path(ROOT, "data", "clean")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

# Helper to verify domain {0,1,2,3}
check03 <- function(dt, cols) {
  for (cc in cols) {
    v <- unique(na.omit(dt[[cc]]))
    stopifnot(all(v %in% c(0, 1, 2, 3)))
  }
}

# Helper for Colombia Mendeley datasets (Row 1 = group header, Row 2 = question text -> skip=1)
# Verified column layout (1-based): Col 1=YOB, Col 2=Sex(1=M,2=F), Col 7=LifeSat,
# Cols 17..26=PSS-10 (0-4, items 4,5,7,8 reversed), Cols 27..33=GAD-7 (0-3), Cols 34..42=PHQ-9 (0-3)
load_colombia_excel <- function(fname, cid) {
  cat(sprintf("\n================ %s (%s) ================\n", cid, fname))
  d <- as.data.table(readxl::read_excel(file.path(RAW_DIR, fname), skip = 1))
  cat("Raw rows:", nrow(d), "| ncol:", ncol(d), "\n")
  cat("PRE-recode Col 34 (PHQ1):\n"); print(table(d[[34]], useNA = "always"))
  cat("PRE-recode Col 27 (GAD1):\n"); print(table(d[[27]], useNA = "always"))

  yob <- suppressWarnings(as.numeric(d[[1]]))
  age <- ifelse(yob >= 1920 & yob <= 2008, 2022 - yob, NA_real_)
  sx  <- suppressWarnings(as.numeric(d[[2]]))
  sex <- ifelse(sx == 1, "M", ifelse(sx == 2, "F", NA_character_))
  life_sat <- suppressWarnings(as.numeric(d[[7]]))

  # PSS-10 cols 17..26
  pss_m <- sapply(17:26, function(j) suppressWarnings(as.numeric(d[[j]])))
  pss_ok <- apply(pss_m, 1, function(r) all(!is.na(r) & r %in% 0:4))
  for (rev_i in c(4, 5, 7, 8)) pss_m[, rev_i] <- 4 - pss_m[, rev_i]
  pss_tot <- ifelse(pss_ok, rowSums(pss_m), NA_real_)

  out <- data.table(
    cohort_id = cid,
    country = "CO",
    mode = "Self_report",
    age = age,
    sex = sex,
    life_sat = life_sat,
    pss10_total = pss_tot
  )
  for (i in 1:7) {
    v <- suppressWarnings(as.numeric(d[[26 + i]]))
    v[!(v %in% 0:3)] <- NA_real_
    out[[paste0("GAD", i)]] <- v
  }
  for (i in 1:9) {
    v <- suppressWarnings(as.numeric(d[[33 + i]]))
    v[!(v %in% 0:3)] <- NA_real_
    out[[paste0("PHQ", i)]] <- v
  }
  check03(out, c(paste0("PHQ", 1:9), paste0("GAD", 1:7)))
  out[, complete16 := rowSums(!is.na(.SD)) == 16, .SDcols = c(paste0("PHQ", 1:9), paste0("GAD", 1:7))]
  cat(sprintf("%s complete 16-item n = %d (of %d raw)\n", cid, sum(out$complete16), nrow(d)))
  out
}

ca_out <- load_colombia_excel("co_cali_2022_raw.xls", "CALI_ADULT")
cu_out <- load_colombia_excel("co_students_2022_raw.xlsx", "CALI_UNIV")

# 3. MEXICO MEDICAL STUDENTS (mx_med_students_raw.csv)
cat("\n================ 3. MEXICO MEDICAL STUDENTS (Figshare 1305817) ================\n")
d_mx <- fread(file.path(RAW_DIR, "mx_med_students_raw.csv"), showProgress = FALSE)
cat("Raw rows:", nrow(d_mx), "| Cols:", paste(names(d_mx)[1:25], collapse = ", "), "\n")
phq_mx_cols <- grep("phq", names(d_mx), ignore.case = TRUE, value = TRUE)
gad_mx_cols <- grep("gad", names(d_mx), ignore.case = TRUE, value = TRUE)
# Filter strictly item columns (excluding totals)
phq_mx_items <- phq_mx_cols[!grepl("tot|sum|score|cat", phq_mx_cols, ignore.case = TRUE)][1:9]
gad_mx_items <- gad_mx_cols[!grepl("tot|sum|score|cat", gad_mx_cols, ignore.case = TRUE)][1:7]
cat("MX PHQ items:", paste(phq_mx_items, collapse = ","), "\n")
cat("MX GAD items:", paste(gad_mx_items, collapse = ","), "\n")
print(table(d_mx[[phq_mx_items[1]]], useNA = "always"))
min_mx <- min(suppressWarnings(as.numeric(d_mx[[phq_mx_items[1]]])), na.rm = TRUE)
offset_mx <- if (min_mx == 1) 1 else 0

mx_out <- data.table(
  cohort_id = "MX_MED",
  country = "MX",
  mode = "Self_report",
  age = suppressWarnings(as.numeric(d_mx[[grep("age|edad", names(d_mx), ignore.case = TRUE, value = TRUE)[1]]])),
  sex_raw = as.character(d_mx[[grep("sex|gen", names(d_mx), ignore.case = TRUE, value = TRUE)[1]]])
)
mx_out[, sex := ifelse(tolower(trimws(sex_raw)) %in% c("1", "m", "male", "hombre", "masculino"), "M",
                       ifelse(tolower(trimws(sex_raw)) %in% c("0", "2", "f", "female", "mujer", "femenino"), "F", NA_character_))]
for (i in 1:9) {
  v <- suppressWarnings(as.numeric(d_mx[[phq_mx_items[i]]])) - offset_mx
  v[!(v %in% 0:3)] <- NA_real_
  mx_out[[paste0("PHQ", i)]] <- v
}
for (i in 1:7) {
  v <- suppressWarnings(as.numeric(d_mx[[gad_mx_items[i]]])) - offset_mx
  v[!(v %in% 0:3)] <- NA_real_
  mx_out[[paste0("GAD", i)]] <- v
}
check03(mx_out, c(paste0("PHQ", 1:9), paste0("GAD", 1:7)))
mx_out[, complete16 := rowSums(!is.na(.SD)) == 16, .SDcols = c(paste0("PHQ", 1:9), paste0("GAD", 1:7))]
cat("MX Med complete 16-item n =", sum(mx_out$complete16), "\n")

selfrep_all <- rbindlist(list(ca_out, cu_out, mx_out), fill = TRUE)
selfrep_all[, phq9_total := ifelse(rowSums(!is.na(.SD)) == 9, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:9)]
selfrep_all[, phq8_total := ifelse(rowSums(!is.na(.SD)) == 8, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:8)]
selfrep_all[, gad7_total := ifelse(rowSums(!is.na(.SD)) == 7, rowSums(.SD), NA_real_), .SDcols = paste0("GAD", 1:7)]
selfrep_all[, phq_ads16_total := ifelse(complete16, phq9_total + gad7_total, NA_real_)]
selfrep_all[, phq_ads15_total := ifelse(complete16, phq8_total + gad7_total, NA_real_)]

# 4. SPAIN PSYCHIATRIC OUTPATIENTS (Figshare 30944546 - Bipolar Trap empirical sample)
cat("\n================ 4. SPAIN PSYCHIATRIC OUTPATIENTS (Figshare 30944546) ================\n")
d_cl <- as.data.table(readxl::read_excel(file.path(RAW_DIR, "es_clin_outpatients_30944546.xlsx"),
                                         sheet = "Respuestas de formulario 1", skip = 2))
clin_out <- data.table(
  cohort_id = "ES_CLIN_OUT",
  country = "ES",
  mode = "Clinical_outpatient",
  dx_icd10 = as.character(d_cl$Dx),
  dx2_icd10 = as.character(d_cl$Dx2),
  unipolar_dep = as.integer(!is.na(d_cl[[3]]) & suppressWarnings(as.numeric(d_cl[[3]])) == 1),
  bipolar_tab  = as.integer(!is.na(d_cl$TAB) & suppressWarnings(as.numeric(d_cl$TAB)) == 1),
  bipolar_dep  = as.integer(!is.na(d_cl[[5]]) & suppressWarnings(as.numeric(d_cl[[5]])) == 1),
  age = suppressWarnings(as.numeric(d_cl$Edad)),
  sex = ifelse(suppressWarnings(as.numeric(d_cl$Sexo)) == 1, "F",
               ifelse(suppressWarnings(as.numeric(d_cl$Sexo)) == 0, "M", NA_character_)),
  phq9_total = suppressWarnings(as.numeric(d_cl$PHQtotal)),
  gad7_total = suppressWarnings(as.numeric(d_cl$GADtotal)),
  hcl32_total = suppressWarnings(as.numeric(d_cl$HCLtotal)),
  mdq_total = suppressWarnings(as.numeric(d_cl$MDQtotal))
)
stopifnot(all(na.omit(clin_out$phq9_total) >= 0 & na.omit(clin_out$phq9_total) <= 27))
stopifnot(all(na.omit(clin_out$gad7_total) >= 0 & na.omit(clin_out$gad7_total) <= 21))
clin_out[, phq_ads16_total := phq9_total + gad7_total]
cat(sprintf("Spain Clinical Outpatients n=%d | Bipolar TAB=%d | Bipolar Dep=%d | Unipolar Dep=%d\n",
            nrow(clin_out), sum(clin_out$bipolar_tab), sum(clin_out$bipolar_dep), sum(clin_out$unipolar_dep)))

saveRDS(selfrep_all, file.path(OUT_DIR, "latam_selfreport_cohorts.rds"))
saveRDS(clin_out, file.path(OUT_DIR, "spain_clinical_outpatients.rds"))
cat("\n>>> SAVED latam_selfreport_cohorts.rds & spain_clinical_outpatients.rds\n")
