# ==============================================================================
# data_ingest/04_ingest_nhanes_cdc.R
# Official CDC NCHS NHANES 2013-2023 (Cycles H, I, J, L: DEMO + DPQ)
# Note: SIALANG (interview language) exists ONLY in cycles H, I, J (2013-2018);
# Cycle L (2021-2023) lacks SIALANG and enters extended Hispanic pool only.
# Preserves complex survey design variables: WTMEC2YR, SDMVSTRA, SDMVPSU.
# Explicitly distinguishes observed DPQ100 vs. skip-0 (PHQ-9 == 0).
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(haven)
  library(jsonlite)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
RAW_DIR <- file.path(ROOT, "data", "raw")
OUT_DIR <- file.path(ROOT, "data", "clean")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

clean_dpq <- function(x) {
  xn <- suppressWarnings(as.numeric(x))
  xn[xn %in% c(7, 9, 77, 99, -1)] <- NA_real_
  xn[!(xn %in% c(0, 1, 2, 3))] <- NA_real_
  xn
}

cycles <- list(
  list(code = "H", label = "2013-2014", has_sialang = TRUE),
  list(code = "I", label = "2015-2016", has_sialang = TRUE),
  list(code = "J", label = "2017-2018", has_sialang = TRUE),
  list(code = "L", label = "2021-2023", has_sialang = FALSE)
)

res_list <- list()
strobe_list <- list()

for (cy in cycles) {
  cat(sprintf("\n================ INGEST NHANES %s (%s) ================\n", cy$code, cy$label))
  demo <- as.data.table(haven::read_xpt(file.path(RAW_DIR, sprintf("DEMO_%s.xpt", cy$code))))
  dpq  <- as.data.table(haven::read_xpt(file.path(RAW_DIR, sprintf("DPQ_%s.xpt", cy$code))))
  setnames(demo, toupper(names(demo)))
  setnames(dpq, toupper(names(dpq)))

  cat("PRE-recode DPQ010:\n"); print(table(dpq$DPQ010, useNA = "always"))
  cat("PRE-recode DPQ090 (Item 9):\n"); print(table(dpq$DPQ090, useNA = "always"))
  cat("PRE-recode DPQ100 (Difficulty):\n"); print(table(dpq$DPQ100, useNA = "always"))

  dt <- merge(dpq, demo, by = "SEQN", all.x = TRUE, sort = FALSE)
  # Hispanic ethnicity: RIDRETH1 %in% c(1, 2) (Mexican American or Other Hispanic)
  is_hisp <- dt$RIDRETH1 %in% c(1, 2)
  is_sp   <- if (cy$has_sialang && "SIALANG" %in% names(dt)) (!is.na(dt$SIALANG) & dt$SIALANG == 2) else rep(FALSE, nrow(dt))

  # Save full-US cycle weighted PHQ-9>=10 (age >= 18) for CDC benchmark check
  w_all <- suppressWarnings(as.numeric(dt$WTMEC2YR))
  p_mat_all <- sapply(sprintf("DPQ%03d", seq(10, 90, 10)), function(c) clean_dpq(dt[[c]]))
  p_tot_all <- ifelse(rowSums(!is.na(p_mat_all)) == 9, rowSums(p_mat_all), NA_real_)
  ok_us <- !is.na(p_tot_all) & !is.na(w_all) & w_all > 0 & dt$RIDAGEYR >= 18
  us_prev_18 <- 100 * sum(w_all[ok_us & p_tot_all >= 10]) / sum(w_all[ok_us])

  keep <- (is_hisp | is_sp) & dt$RIDAGEYR >= 18
  sub <- dt[keep]

  out <- data.table(
    cohort_id = sprintf("NHANES_US_%s", cy$code),
    cycle = cy$label,
    country = "US_HISP",
    mode = "NHANES_CAPI_interview",
    seqn = as.integer(sub$SEQN),
    hispanic = as.integer(sub$RIDRETH1 %in% c(1, 2)),
    spanish_interview = as.integer(if (cy$has_sialang && "SIALANG" %in% names(sub)) (!is.na(sub$SIALANG) & sub$SIALANG == 2) else FALSE),
    age = suppressWarnings(as.numeric(sub$RIDAGEYR)),
    sex = ifelse(sub$RIAGENDR == 1, "M", ifelse(sub$RIAGENDR == 2, "F", NA_character_)),
    weight_2yr = suppressWarnings(as.numeric(sub$WTMEC2YR)),
    strata = suppressWarnings(as.numeric(sub$SDMVSTRA)),
    psu = suppressWarnings(as.numeric(sub$SDMVPSU))
  )
  for (i in 1:9) out[[paste0("PHQ", i)]] <- clean_dpq(sub[[sprintf("DPQ%03d", i * 10)]])
  out[, DPQ100_obs := clean_dpq(sub$DPQ100)]

  for (cc in paste0("PHQ", 1:9)) {
    stopifnot(all(na.omit(out[[cc]]) %in% c(0, 1, 2, 3)))
  }
  stopifnot(all(na.omit(out$DPQ100_obs) %in% c(0, 1, 2, 3)))

  out[, n_phq_valid := rowSums(!is.na(.SD)), .SDcols = paste0("PHQ", 1:9)]
  out[, phq9_total := ifelse(n_phq_valid == 9, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:9)]
  out[, phq8_total := ifelse(rowSums(!is.na(.SD)) == 8, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:8)]
  # Explicit NHANES skip pattern: DPQ100 is ONLY asked when PHQ-9 > 0; record BOTH observed and skip-imputed
  out[, DPQ100_skip0 := ifelse(is.na(DPQ100_obs) & !is.na(phq9_total) & phq9_total == 0, 0, DPQ100_obs)]

  cat(sprintf("NHANES %s: US>=18 weighted PHQ9>=10=%.2f%% | Hisp complete n=%d | Strict ES complete n=%d\n",
              cy$label, us_prev_18,
              sum(out$n_phq_valid == 9 & out$hispanic == 1),
              sum(out$n_phq_valid == 9 & out$spanish_interview == 1)))

  res_list[[cy$code]] <- out
  strobe_list[[cy$code]] <- list(
    cycle = cy$label,
    us_all_18plus_weighted_phq9_ge10 = round(us_prev_18, 2),
    n_hisp_complete = sum(out$n_phq_valid == 9 & out$hispanic == 1),
    n_spanish_strict_complete = sum(out$n_phq_valid == 9 & out$spanish_interview == 1)
  )
}

nhanes_all <- rbindlist(res_list, fill = TRUE)
# Combined 4-cycle MEC weight (dividing by number of cycles = 4; strict ES uses 3 cycles H/I/J = 3)
nhanes_all[, weight_4cy := weight_2yr / 4]
nhanes_all[, weight_3cy_es := ifelse(spanish_interview == 1, weight_2yr / 3, NA_real_)]

saveRDS(nhanes_all, file.path(OUT_DIR, "nhanes_us_2013_2023.rds"))
write_json(strobe_list, file.path(OUT_DIR, "nhanes_strobe.json"), auto_unbox = TRUE, pretty = TRUE)
cat(sprintf("\n>>> SAVED nhanes_us_2013_2023.rds: %d rows\n", nrow(nhanes_all)))
