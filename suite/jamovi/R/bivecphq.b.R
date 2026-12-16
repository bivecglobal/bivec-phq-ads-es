# ==============================================================================
# suite/jamovi/R/bivecphq.b.R — Jamovi Module Backend (MIT License)
# Uses identical deterministic ROUND_HALF_UP engine as bivecphq R package and
# outputs official APA 7 citation + Pfizer Inc. (2010) public-domain attribution.
# ==============================================================================
bivecphqClass <- if (requireNamespace('jmvcore', quietly = TRUE)) R6::R6Class(
  "bivecphqClass",
  inherit = bivecphqBase,
  private = list(
    .run = function() {
      phq_vars <- self$options$phq_items
      gad_vars <- self$options$gad_items
      if (length(phq_vars) == 0 && length(gad_vars) == 0) return()

      df <- self$data
      n <- nrow(df)
      res_list <- vector("list", n)
      for (i in seq_len(n)) {
        pv <- if (length(phq_vars) %in% c(8L, 9L)) as.numeric(df[i, phq_vars]) else NULL
        gv <- if (length(gad_vars) == 7L) as.numeric(df[i, gad_vars]) else NULL
        res_list[[i]] <- score_phq_ads(phq = pv, gad = gv)
      }

      tbl <- self$results$summary_table
      add_scale_row <- function(key, label, vals, nuc_vec = NULL, i9_vec = NULL) {
        ok <- vals[!is.na(vals)]
        if (length(ok) == 0) return()
        tbl$addRow(rowKey = key, values = list(
          scale = label,
          n_valid = length(ok),
          mean = round(mean(ok), 2),
          sd = round(stats::sd(ok), 2),
          median = stats::median(ok),
          pct_ge10 = round(100 * mean(ok >= 10), 1),
          pct_dsm_nuclear = if (!is.null(nuc_vec)) round(100 * mean(nuc_vec, na.rm = TRUE), 1) else NA_real_,
          pct_item9 = if (!is.null(i9_vec)) round(100 * mean(i9_vec, na.rm = TRUE), 1) else NA_real_
        ))
      }

      if (length(phq_vars) == 9L) {
        p9 <- sapply(res_list, function(r) if (is.null(r$phq9_score)) NA_real_ else r$phq9_score)
        nuc <- sapply(res_list, function(r) isTRUE(!is.na(r$phq9_score) && r$phq9_score >= 10 && r$dsm_nuclear_present))
        i9 <- sapply(res_list, function(r) isTRUE(r$item9_alert))
        add_scale_row("phq9", "PHQ-9 (0–27)", p9, nuc, i9)
      }
      if (length(gad_vars) == 7L) {
        g7 <- sapply(res_list, function(r) if (is.null(r$gad7_score)) NA_real_ else r$gad7_score)
        add_scale_row("gad7", "GAD-7 (0–21)", g7)
      }
      if (length(phq_vars) == 9L && length(gad_vars) == 7L) {
        a16 <- sapply(res_list, function(r) if (is.null(r$phq_ads16_score)) NA_real_ else r$phq_ads16_score)
        add_scale_row("ads16", "PHQ-ADS-16 (0–48)", a16)
      }

      # Validity audit table (Bits 1-64)
      bm <- sapply(res_list, function(r) if (is.null(r$validity_bitmask)) 0L else as.integer(r$validity_bitmask))
      vtbl <- self$results$validity_table
      flags <- list(
        list(k="b2",  bit=2L,  lbl="Bit 2: Cadena idéntica no-cero (straightlining patológico)"),
        list(k="b4",  bit=4L,  lbl="Bit 4: Inconsistencia extrema en pares nucleares (|PHQ1-PHQ2| o |GAD2-GAD3| = 3)"),
        list(k="b8",  bit=8L,  lbl="Bit 8: Puntuación prorrateada por datos faltantes (ROUND_HALF_UP)"),
        list(k="b16", bit=16L, lbl="Bit 16: ALERTA CLÍNICA Ítem 9 >= 1 (nunca suprimida)"),
        list(k="b32", bit=32L, lbl="Bit 32: Ítem 9 omitido (prorrateo PHQ-9 bloqueado, modo PHQ-8)"),
        list(k="b64", bit=64L, lbl="Bit 64: PHQ-9 >= 10 sin criterio nuclear DSM-5 (predominio somático)")
      )
      for (fl in flags) {
        cnt <- sum(bitwAnd(bm, fl$bit) > 0L)
        vtbl$addRow(rowKey = fl$k, values = list(flag_name = fl$lbl, count = cnt, pct = round(100 * cnt / max(n, 1L), 1)))
      }

      # Mandatory APA 7 Citation Footer + Pfizer 2010 Attribution
      self$results$citation_note$setContent(paste0(
        "<div style='font-size:12px; color:#334155; border-left:3px solid #0F172A; padding-left:10px;'>",
        "<strong>Cita recomendada (APA 7):</strong> Imbaquingo Castro, J. A. (2026). ",
        "<em>PHQ-9, GAD-7, PHQ-8 y PHQ-ADS en Español: Manual Técnico Unificado, Baremos Hispanos, ",
        "Equivalencia Internacional y Seguimiento Clínico (Versión 1.0)</em>. BIVEC Open Lab. ",
        "https://somosbivec.com/phq-gad/<br>",
        "<strong>Dominio público de reactivos:</strong> Copyright &copy; Pfizer Inc. Developed by Drs. R. L. Spitzer, ",
        "J. B. W. Williams, K. Kroenke &amp; colleagues (Pfizer release, July 21, 2010). ",
        "No permission required to reproduce, translate, display or distribute. Código del módulo: Licencia MIT.",
        "</div>"
      ))
    }
  )
)
