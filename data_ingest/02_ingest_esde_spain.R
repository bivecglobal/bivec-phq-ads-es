# ==============================================================================
# data_ingest/02_ingest_esde_spain.R
# Official INE Spain: EESE 2020, ESdE 2023, ESdE 2025
# Verified from official dr_ESdEadulto_2023/2025.json & dr_EESEadulto_2020.xlsx:
#   INE public microdata suppresses individual H1/H2/M47 item columns for
#   statistical secrecy and releases official derived PHQ-8 severity bands
#   (SEVERIDAD_DEPRESIVA: 1..5, 9=NC), active depressive syndrome
#   (CUADROS_DEPRESIVOS: 1=Mayor, 2=Otros, 3=Ninguno, 9=NC), and exact numeric
#   WHO-5 Well-Being Index (INDICE_BIENESTAR: 0..100, 999=NC in ESdE 2023/2025).
# ==============================================================================
ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
.libPaths(c(ulib, .libPaths()))

suppressPackageStartupMessages({
  library(data.table)
  library(arrow)
  library(jsonlite)
})

ROOT <- Sys.getenv("BIVEC_PHQ_ROOT", unset = getwd())
RAW_DIR <- file.path(ROOT, "data", "raw")
OUT_DIR <- file.path(ROOT, "data", "clean")
dir.create(OUT_DIR, recursive = TRUE, showWarnings = FALSE)

ingest_esde <- function(yr) {
  cat(sprintf("\n================ INGEST ESdE SPAIN %d ================\n", yr))
  td <- tempfile(pattern = paste0("esde_", yr, "_"))
  dir.create(td)
  on.exit(unlink(td, recursive = TRUE), add = TRUE)

  unzip(file.path(RAW_DIR, sprintf("esde_%d.zip", yr)), exdir = td)
  inner_zip <- list.files(td, pattern = "adulto.*\\.zip$", ignore.case = TRUE, full.names = TRUE)[1]
  td2 <- file.path(td, "adulto")
  dir.create(td2)
  unzip(inner_zip, exdir = td2)
  pq_file <- list.files(td2, pattern = "\\.parquet$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
  dt <- as.data.table(arrow::read_parquet(pq_file))
  n_raw <- nrow(dt)
  cat(sprintf("Raw rows ESdE_%d: %d\n", yr, n_raw))

  cat("PRE-recode SEVERIDAD_DEPRESIVA:\n"); print(table(dt$SEVERIDAD_DEPRESIVA, useNA = "always"))
  cat("PRE-recode CUADROS_DEPRESIVOS:\n"); print(table(dt$CUADROS_DEPRESIVOS, useNA = "always"))
  who_raw <- suppressWarnings(as.numeric(dt$INDICE_BIENESTAR))
  cat(sprintf("PRE-recode INDICE_BIENESTAR (WHO-5): non-NA=%d, min=%.1f, max=%.1f, n_999=%d\n",
              sum(!is.na(who_raw)), min(who_raw, na.rm = TRUE), max(who_raw, na.rm = TRUE), sum(who_raw == 999, na.rm = TRUE)))

  sev <- suppressWarnings(as.integer(trimws(as.character(dt$SEVERIDAD_DEPRESIVA))))
  sev[!(sev %in% 1:5)] <- NA_integer_
  cua <- suppressWarnings(as.integer(trimws(as.character(dt$CUADROS_DEPRESIVOS))))
  cua[!(cua %in% 1:3)] <- NA_integer_
  who <- who_raw
  who[who < 0 | who > 100] <- NA_real_

  stopifnot(all(na.omit(sev) %in% 1:5))
  stopifnot(all(na.omit(cua) %in% 1:3))
  stopifnot(all(na.omit(who) >= 0 & na.omit(who) <= 100))

  out <- data.table(
    cohort_id = sprintf("ESDE_ES_%d", yr),
    wave_year = as.integer(yr),
    country = "ES",
    mode = ifelse(yr == 2025, "ESdE_2025_mixed_note_INE", "ESdE_CAPI_CATI"),
    ccaa = as.character(dt$CCAA),
    age = suppressWarnings(as.numeric(dt$EDADa)),
    sex = ifelse(trimws(as.character(dt$SEXOa)) == "1", "M",
                 ifelse(trimws(as.character(dt$SEXOa)) == "2", "F", NA_character_)),
    educ_nivest = suppressWarnings(as.integer(trimws(as.character(dt$NIVEST)))),
    proxy = ifelse(trimws(as.character(dt$PROXY_0)) == "2", 1L, 0L),
    dx_dep_med = ifelse(trimws(as.character(dt$C5c_21)) == "1", 1L,
                        ifelse(trimws(as.character(dt$C5c_21)) == "2", 0L, NA_integer_)),
    weight = suppressWarnings(as.numeric(dt$FACTORADULTO)),
    phq8_severity_band = sev,       # 1=Ninguna(0-4), 2=Leve(5-9), 3=Moderada(10-14), 4=ModGrave(15-19), 5=Grave(20-24)
    depressive_syndrome = cua,      # 1=Mayor, 2=Otros, 3=Ninguno
    active_depressive = ifelse(is.na(cua), NA_integer_, as.integer(cua %in% c(1L, 2L))),
    phq8_ge10 = ifelse(is.na(sev), NA_integer_, as.integer(sev >= 3L)),
    who5_score = who                # 0 to 100 exact WHO-5 index
  )

  cat("POST-recode phq8_severity_band:\n"); print(table(out$phq8_severity_band, useNA = "always"))
  cat("POST-recode depressive_syndrome:\n"); print(table(out$depressive_syndrome, useNA = "always"))
  list(data = out, strobe = list(
    cohort_id = sprintf("ESDE_ES_%d", yr),
    wave_year = yr,
    n_raw = n_raw,
    n_valid_phq8_band = sum(!is.na(out$phq8_severity_band)),
    n_valid_who5 = sum(!is.na(out$who5_score)),
    n_valid_both = sum(!is.na(out$phq8_severity_band) & !is.na(out$who5_score))
  ))
}

ingest_eese_2020 <- function() {
  cat("\n================ INGEST EESE SPAIN 2020 ================\n")
  td <- tempfile(pattern = "eese_2020_")
  dir.create(td)
  on.exit(unlink(td, recursive = TRUE), add = TRUE)

  unzip(file.path(RAW_DIR, "eese_2020_individual.zip"), exdir = td)
  f_csv <- list.files(td, pattern = "EESEadulto_2020\\.csv$", ignore.case = TRUE, recursive = TRUE, full.names = TRUE)[1]
  dt <- fread(f_csv, sep = "\t", encoding = "Latin-1", showProgress = FALSE)
  setnames(dt, trimws(gsub('"', '', names(dt))))
  n_raw <- nrow(dt)
  cat(sprintf("Raw rows EESE_2020: %d\n", n_raw))

  cat("PRE-recode SEVERIDAD_DEPRESIVA:\n"); print(table(dt$SEVERIDAD_DEPRESIVA, useNA = "always"))
  cat("PRE-recode CUADROS_DEPRESIVOS:\n"); print(table(dt$CUADROS_DEPRESIVOS, useNA = "always"))

  sev <- suppressWarnings(as.integer(trimws(as.character(dt$SEVERIDAD_DEPRESIVA))))
  sev[!(sev %in% 1:5)] <- NA_integer_
  cua <- suppressWarnings(as.integer(trimws(as.character(dt$CUADROS_DEPRESIVOS))))
  cua[!(cua %in% 1:3)] <- NA_integer_

  stopifnot(all(na.omit(sev) %in% 1:5))
  stopifnot(all(na.omit(cua) %in% 1:3))

  w_col <- suppressWarnings(as.numeric(gsub(",", ".", trimws(as.character(dt$FACTORADULTO)))))
  cat(sprintf("EESE_2020 weight non-NA: %d (min=%.2f, max=%.2f)\n", sum(!is.na(w_col)), min(w_col, na.rm=TRUE), max(w_col, na.rm=TRUE)))

  out <- data.table(
    cohort_id = "EESE_ES_2020",
    wave_year = 2020L,
    country = "ES",
    mode = "EESE_2020_pandemic",
    ccaa = as.character(dt$CCAA),
    age = suppressWarnings(as.numeric(dt$EDADa)),
    sex = ifelse(trimws(as.character(dt$SEXOa)) == "1", "M",
                 ifelse(trimws(as.character(dt$SEXOa)) == "2", "F", NA_character_)),
    educ_nivest = suppressWarnings(as.integer(trimws(as.character(dt$ESTUDIOS)))),
    proxy = if ("PROXY_0" %in% names(dt)) ifelse(trimws(as.character(dt$PROXY_0)) == "2", 1L, 0L) else rep(0L, n_raw),
    dx_dep_med = if ("G25c_20" %in% names(dt)) ifelse(trimws(as.character(dt$G25c_20)) == "1", 1L,
                        ifelse(trimws(as.character(dt$G25c_20)) == "2", 0L, NA_integer_)) else rep(NA_integer_, n_raw),
    weight = w_col,
    phq8_severity_band = sev,
    depressive_syndrome = cua,
    active_depressive = ifelse(is.na(cua), NA_integer_, as.integer(cua %in% c(1L, 2L))),
    phq8_ge10 = ifelse(is.na(sev), NA_integer_, as.integer(sev >= 3L)),
    who5_score = NA_real_
  )
  stopifnot(nrow(out) == n_raw)
  list(data = out, strobe = list(
    cohort_id = "EESE_ES_2020",
    wave_year = 2020L,
    n_raw = n_raw,
    n_valid_phq8_band = sum(!is.na(out$phq8_severity_band)),
    n_valid_who5 = 0L,
    n_valid_both = 0L
  ))
}

r20 <- ingest_eese_2020()
r23 <- ingest_esde(2023)
r25 <- ingest_esde(2025)

spain_all <- rbindlist(list(r20$data, r23$data, r25$data), fill = TRUE)
spain_strobe <- list(r20$strobe, r23$strobe, r25$strobe)

saveRDS(spain_all, file.path(OUT_DIR, "spain_esde_eese_2020_2025.rds"))
write_json(spain_strobe, file.path(OUT_DIR, "spain_strobe.json"), auto_unbox = TRUE, pretty = TRUE)
cat(sprintf("\n>>> SAVED spain_esde_eese_2020_2025.rds: %d total rows\n", nrow(spain_all)))
