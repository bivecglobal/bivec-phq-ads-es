# ==============================================================================
# data_ingest/03_ingest_nhis_cdc.R
# Official CDC NCHS NHIS 2019, 2022, 2025 (Sample Adult + Paradata)
# Recodes 7/8/9 -> NA BEFORE subtracting 1 (1..4 -> 0..3).
# Preserves complex survey design variables: WTFA_A, PSTRAT, PPSU, INTLANGSA.
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(jsonlite)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
RAW_DIR <- file.path(ROOT, "data", "raw")
OUT_DIR <- file.path(ROOT, "data", "clean")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

recode_nhis_item <- function(x) {
  xn <- suppressWarnings(as.numeric(x))
  # CDC NHIS coding: 1=Not at all, 2=Several days, 3=More than half, 4=Nearly every day; 7=Refused, 8=Not ascertained, 9=Don't know
  xn[xn %in% c(7, 8, 9, 97, 98, 99, -1)] <- NA_real_
  xn <- xn - 1
  xn[!(xn %in% c(0, 1, 2, 3))] <- NA_real_
  xn
}

ingest_nhis_year <- function(yr) {
  yy <- yr %% 100
  cat(sprintf("\n================ INGEST CDC NHIS %d ================\n", yr))
  td <- tempfile(pattern = paste0("nhis_", yr, "_"))
  dir.create(td)
  on.exit(unlink(td, recursive = TRUE), add = TRUE)

  unzip(file.path(RAW_DIR, sprintf("adult%02dcsv.zip", yy)), exdir = td)
  unzip(file.path(RAW_DIR, sprintf("paradata%02dcsv.zip", yy)), exdir = td)
  f_ad <- list.files(td, pattern = sprintf("adult%02d\\.csv$", yy), ignore.case = TRUE, full.names = TRUE)[1]
  f_pa <- list.files(td, pattern = sprintf("paradata%02d\\.csv$", yy), ignore.case = TRUE, full.names = TRUE)[1]

  ad <- fread(f_ad, showProgress = FALSE)
  pa <- fread(f_pa, showProgress = FALSE)
  setnames(ad, toupper(names(ad)))
  setnames(pa, toupper(names(pa)))

  cat(sprintf("Raw rows adult%02d: %d | paradata%02d: %d\n", yy, nrow(ad), yy, nrow(pa)))
  cat("PRE-recode PHQ81_A:\n"); print(table(ad$PHQ81_A, useNA = "always"))
  cat("PRE-recode GAD71_A:\n"); print(table(ad$GAD71_A, useNA = "always"))
  cat("PRE-recode INTLANGSA:\n"); print(table(pa$INTLANGSA, useNA = "always"))

  pa_sub <- unique(pa[, .(HHX, INTLANGSA = suppressWarnings(as.integer(INTLANGSA)))], by = "HHX")
  dt <- merge(ad, pa_sub, by = "HHX", all.x = TRUE, sort = FALSE)

  # Keep ALL Hispanics (HISP_A == 1) and ALL Spanish-interviewed (INTLANGSA %in% c(2, 3))
  # Note: CDC NHIS INTLANGSA: 1=English, 2=Spanish, 3=English and Spanish, 4=Other, 8=Not ascertained
  # Strict Spanish interview = INTLANGSA == 2; Extended Hispanic = HISP_A == 1
  dt_hisp <- dt[HISP_A == 1 | INTLANGSA == 2]

  out <- data.table(
    cohort_id = sprintf("NHIS_US_%d", yr),
    wave_year = as.integer(yr),
    country = "US_HISP",
    mode = "NHIS_CAPI_interview",
    hhx = as.character(dt_hisp$HHX),
    hispanic = as.integer(dt_hisp$HISP_A == 1),
    spanish_interview = as.integer(!is.na(dt_hisp$INTLANGSA) & dt_hisp$INTLANGSA == 2),
    bilingual_interview = as.integer(!is.na(dt_hisp$INTLANGSA) & dt_hisp$INTLANGSA == 3),
    age = suppressWarnings(as.numeric(dt_hisp$AGEP_A)),
    sex = ifelse(dt_hisp$SEX_A == 1, "M", ifelse(dt_hisp$SEX_A == 2, "F", NA_character_)),
    weight = suppressWarnings(as.numeric(dt_hisp$WTFA_A)),
    strata = suppressWarnings(as.numeric(dt_hisp$PSTRAT)),
    psu = suppressWarnings(as.numeric(dt_hisp$PPSU))
  )
  out[age >= 97, age := NA_real_] # 97=Refused, 98=Not ascertained, 99=Don't know (85+ topcoded at 85)

  for (i in 1:8) out[[paste0("PHQ", i)]] <- recode_nhis_item(dt_hisp[[sprintf("PHQ8%d_A", i)]])
  for (i in 1:7) out[[paste0("GAD", i)]] <- recode_nhis_item(dt_hisp[[sprintf("GAD7%d_A", i)]])

  # Domain assertions
  for (cc in c(paste0("PHQ", 1:8), paste0("GAD", 1:7))) {
    vals <- unique(na.omit(out[[cc]]))
    stopifnot(all(vals %in% c(0, 1, 2, 3)))
  }
  cat("POST-recode PHQ1 (Hispanic/ES):\n"); print(table(out$PHQ1, useNA = "always"))
  cat("POST-recode GAD1 (Hispanic/ES):\n"); print(table(out$GAD1, useNA = "always"))

  out[, n_phq8_valid := rowSums(!is.na(.SD)), .SDcols = paste0("PHQ", 1:8)]
  out[, n_gad7_valid := rowSums(!is.na(.SD)), .SDcols = paste0("GAD", 1:7)]
  out[, phq8_total := ifelse(n_phq8_valid == 8, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:8)]
  out[, gad7_total := ifelse(n_gad7_valid == 7, rowSums(.SD), NA_real_), .SDcols = paste0("GAD", 1:7)]
  out[, phq_ads15_total := ifelse(n_phq8_valid == 8 & n_gad7_valid == 7, phq8_total + gad7_total, NA_real_)]

  # Also store ALL-US adult official PHQCAT_A / GADCAT_A summary for benchmark audit!
  all_phq_ge10_w <- {
    p1 <- recode_nhis_item(ad$PHQ81_A); p2 <- recode_nhis_item(ad$PHQ82_A)
    p3 <- recode_nhis_item(ad$PHQ83_A); p4 <- recode_nhis_item(ad$PHQ84_A)
    p5 <- recode_nhis_item(ad$PHQ85_A); p6 <- recode_nhis_item(ad$PHQ86_A)
    p7 <- recode_nhis_item(ad$PHQ87_A); p8 <- recode_nhis_item(ad$PHQ88_A)
    tot <- p1+p2+p3+p4+p5+p6+p7+p8
    w <- as.numeric(ad$WTFA_A)
    ok <- !is.na(tot) & !is.na(w) & w > 0
    100 * sum(w[ok & tot >= 10]) / sum(w[ok])
  }
  all_gad_ge10_w <- {
    g1 <- recode_nhis_item(ad$GAD71_A); g2 <- recode_nhis_item(ad$GAD72_A)
    g3 <- recode_nhis_item(ad$GAD73_A); g4 <- recode_nhis_item(ad$GAD74_A)
    g5 <- recode_nhis_item(ad$GAD75_A); g6 <- recode_nhis_item(ad$GAD76_A); g7 <- recode_nhis_item(ad$GAD77_A)
    tot <- g1+g2+g3+g4+g5+g6+g7
    w <- as.numeric(ad$WTFA_A)
    ok <- !is.na(tot) & !is.na(w) & w > 0
    100 * sum(w[ok & tot >= 10]) / sum(w[ok])
  }

  cat(sprintf("NHIS %d: All-US weighted PHQ-8>=10 = %.2f%%, GAD-7>=10 = %.2f%% | Hisp paired15 n=%d | Strict ES paired15 n=%d\n",
              yr, all_phq_ge10_w, all_gad_ge10_w,
              sum(!is.na(out$phq_ads15_total) & out$hispanic == 1),
              sum(!is.na(out$phq_ads15_total) & out$spanish_interview == 1)))

  list(data = out, strobe = list(
    cohort_id = sprintf("NHIS_US_%d", yr),
    wave_year = yr,
    n_us_raw = nrow(ad),
    us_all_weighted_phq8_ge10 = round(all_phq_ge10_w, 2),
    us_all_weighted_gad7_ge10 = round(all_gad_ge10_w, 2),
    n_hisp_paired15 = sum(!is.na(out$phq_ads15_total) & out$hispanic == 1),
    n_spanish_strict_paired15 = sum(!is.na(out$phq_ads15_total) & out$spanish_interview == 1)
  ))
}

res <- lapply(c(2019, 2022, 2025), ingest_nhis_year)
nhis_all <- rbindlist(lapply(res, `[[`, "data"), fill = TRUE)
nhis_strobe <- lapply(res, `[[`, "strobe")

saveRDS(nhis_all, file.path(OUT_DIR, "nhis_us_2019_2022_2025.rds"))
write_json(nhis_strobe, file.path(OUT_DIR, "nhis_strobe.json"), auto_unbox = TRUE, pretty = TRUE)
cat(sprintf("\n>>> SAVED nhis_us_2019_2022_2025.rds: %d rows\n", nrow(nhis_all)))
