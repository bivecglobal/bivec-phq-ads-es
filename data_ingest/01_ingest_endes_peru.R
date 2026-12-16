# ==============================================================================
# data_ingest/01_ingest_endes_peru.R
# Official INEI Peru ENDES (2018, 2020, 2022, 2023, 2024, 2025)
# Verified dictionary mapping (Diccionario - CSALUD01.pdf):
#   PHQ1=QS700A, PHQ2=QS700B, PHQ3=QS700C, PHQ4=QS700D, PHQ5=QS700E,
#   PHQ6=QS700I (Sentirse mal), PHQ7=QS700F (Concentracion),
#   PHQ8=QS700G (Moverse/psicomotor), PHQ9=QS700H (Ideacion muerte/autolesion),
#   DIFF=QS702
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(haven)
  library(dplyr)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
RAW_ENDES <- file.path(ROOT, "data", "raw", "endes")
OUT_DIR <- file.path(ROOT, "data", "clean")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

clean_phq_val <- function(x) {
  xn <- suppressWarnings(as.numeric(trimws(as.character(x))))
  # Recode INEI special missing codes (8, 9, 98, 99, -1) to NA
  xn[xn %in% c(7, 8, 9, 98, 99, -1, -9)] <- NA_real_
  xn
}

read_endes_wave <- function(yr) {
  cat(sprintf("\n================ INGEST ENDES PERU %d ================\n", yr))
  td <- tempfile(pattern = paste0("endes_", yr, "_"))
  dir.create(td)
  on.exit(unlink(td, recursive = TRUE), add = TRUE)

  if (yr == 2018) {
    unzip(file.path(RAW_ENDES, "endes_2018_salud_spss.zip"), exdir = td)
    unzip(file.path(RAW_ENDES, "endes_2018_hogar_spss.zip"), exdir = td)
    f_sal <- list.files(td, pattern = "CSALUD01\\.SAV$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
    f_hog <- list.files(td, pattern = "RECH0\\.SAV$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
    sal <- as.data.table(haven::read_sav(f_sal))
    hog <- as.data.table(haven::read_sav(f_hog))
  } else {
    unzip(file.path(RAW_ENDES, sprintf("endes_%d_salud_csv.zip", yr)), exdir = td)
    unzip(file.path(RAW_ENDES, sprintf("endes_%d_hogar_csv.zip", yr)), exdir = td)
    f_sal <- list.files(td, pattern = "CSALUD01.*\\.csv$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
    f_hog <- list.files(td, pattern = "RECH0.*\\.csv$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
    sal <- fread(f_sal, encoding = "Latin-1", colClasses = list(character = "HHID"), showProgress = FALSE)
    hog <- fread(f_hog, encoding = "Latin-1", colClasses = list(character = "HHID"), showProgress = FALSE)
  }

  setnames(sal, toupper(names(sal)))
  setnames(hog, toupper(names(hog)))
  n_raw <- nrow(sal)
  cat(sprintf("Raw rows CSALUD01_%d: %d\n", yr, n_raw))

  # Print PRE-recoding tables for PHQ1 (QS700A) and PHQ9 (QS700H) and PHQ6 (QS700I)
  cat("PRE-recode QS700A (PHQ1):\n"); print(table(sal$QS700A, useNA = "always"))
  cat("PRE-recode QS700H (PHQ9 suicide):\n"); print(table(sal$QS700H, useNA = "always"))
  cat("PRE-recode QS700I (PHQ6 guilt):\n"); print(table(sal$QS700I, useNA = "always"))

  # Join household design vars (HV001 PSU, HV022 strata, HV024 dept, HV025 urban/rural)
  sal[, HHID_KEY := trimws(as.character(HHID))]
  hog[, HHID_KEY := trimws(as.character(HHID))]
  hog_sub <- unique(hog[, .(HHID_KEY,
                            PSU = suppressWarnings(as.numeric(HV001)),
                            STRATA = suppressWarnings(as.numeric(HV022)),
                            DEPT = suppressWarnings(as.numeric(HV024)),
                            AREA_UR = suppressWarnings(as.numeric(HV025)))],
                    by = "HHID_KEY")
  dt <- merge(sal, hog_sub, by = "HHID_KEY", all.x = TRUE, sort = FALSE)

  # Exact verified official mapping from Diccionario - CSALUD01.pdf
  out <- data.table(
    cohort_id = sprintf("ENDES_PE_%d", yr),
    wave_year = as.integer(yr),
    country = "PE",
    mode = "CAPI_interview",
    hhid = dt$HHID_KEY,
    age = suppressWarnings(as.numeric(dt$QS23)),
    sex = ifelse(suppressWarnings(as.numeric(dt$QSSEXO)) == 1, "M",
                 ifelse(suppressWarnings(as.numeric(dt$QSSEXO)) == 2, "F", NA_character_)),
    educ_level = suppressWarnings(as.numeric(dt$QS25N)),
    urban_rural = ifelse(dt$AREA_UR == 1, "Urbano", ifelse(dt$AREA_UR == 2, "Rural", NA_character_)),
    dept = dt$DEPT,
    weight = suppressWarnings(as.numeric(gsub(",", ".", trimws(as.character(dt$PESO15_AMAS))))) / 1e6,
    psu = ifelse(!is.na(dt$PSU), dt$PSU, suppressWarnings(as.numeric(dt$QHCLUSTER))),
    strata = dt$STRATA,
    PHQ1 = clean_phq_val(dt$QS700A),
    PHQ2 = clean_phq_val(dt$QS700B),
    PHQ3 = clean_phq_val(dt$QS700C),
    PHQ4 = clean_phq_val(dt$QS700D),
    PHQ5 = clean_phq_val(dt$QS700E),
    PHQ6 = clean_phq_val(dt$QS700I),
    PHQ7 = clean_phq_val(dt$QS700F),
    PHQ8 = clean_phq_val(dt$QS700G),
    PHQ9 = clean_phq_val(dt$QS700H),
    DIFF_FUNC = clean_phq_val(dt$QS702)
  )

  # Assert valid domain {0, 1, 2, 3, NA}
  phq_cols <- paste0("PHQ", 1:9)
  for (cc in phq_cols) {
    vals <- unique(na.omit(out[[cc]]))
    stopifnot(all(vals %in% c(0, 1, 2, 3)))
  }
  cat("POST-recode PHQ1 (QS700A):\n"); print(table(out$PHQ1, useNA = "always"))
  cat("POST-recode PHQ9 (QS700H):\n"); print(table(out$PHQ9, useNA = "always"))

  # Complete 9-item PHQ-9 + valid positive weight + age >= 15
  out[, n_phq_valid := rowSums(!is.na(.SD)), .SDcols = phq_cols]
  out[, phq9_total := ifelse(n_phq_valid == 9, rowSums(.SD), NA_real_), .SDcols = phq_cols]
  out[, phq8_total := ifelse(rowSums(!is.na(.SD)) == 8, rowSums(.SD), NA_real_), .SDcols = paste0("PHQ", 1:8)]

  n_complete <- sum(out$n_phq_valid == 9 & !is.na(out$weight) & out$weight > 0 & !is.na(out$age) & out$age >= 15)
  n_complete_18 <- sum(out$n_phq_valid == 9 & !is.na(out$weight) & out$weight > 0 & !is.na(out$age) & out$age >= 18)
  cat(sprintf("Clean complete PHQ-9 (>=15y with valid weight): %d | (>=18y): %d\n", n_complete, n_complete_18))

  list(data = out, strobe = list(
    cohort_id = sprintf("ENDES_PE_%d", yr),
    wave_year = yr,
    n_raw = n_raw,
    n_complete_15plus = n_complete,
    n_complete_18plus = n_complete_18
  ))
}

waves <- c(2018, 2020, 2022, 2023, 2024, 2025)
res_list <- lapply(waves, read_endes_wave)
endes_all <- rbindlist(lapply(res_list, `[[`, "data"), fill = TRUE)
endes_strobe <- lapply(res_list, `[[`, "strobe")

saveRDS(endes_all, file.path(OUT_DIR, "endes_peru_2018_2025.rds"))
jsonlite::write_json(endes_strobe, file.path(OUT_DIR, "endes_strobe.json"), auto_unbox = TRUE, pretty = TRUE)
cat(sprintf("\n>>> SAVED endes_peru_2018_2025.rds: %d total rows (%d complete PHQ-9 >=15y)\n",
            nrow(endes_all), sum(endes_all$n_phq_valid == 9 & endes_all$weight > 0 & endes_all$age >= 15, na.rm = TRUE)))
