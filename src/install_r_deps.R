# Install all required CRAN psychometric/econometric packages (Windows binaries)
ulib <- Sys.getenv("R_LIBS_USER")
if (!nzchar(ulib)) {
  ulib <- file.path(Sys.getenv("USERPROFILE"), "AppData", "Local", "R", "win-library", "4.5")
}
dir.create(ulib, recursive = TRUE, showWarnings = FALSE)
.libPaths(c(ulib, .libPaths()))
cat("R version:", R.version.string, "\n")
cat("Library path:", ulib, "\n")

needed <- c(
  "lavaan", "mirt", "survey", "psych", "qgraph", "sirt",
  "metafor", "quantreg", "boot", "data.table", "readxl",
  "stringr", "tidyr", "purrr", "ggplot2", "svglite",
  "jsonlite", "haven", "readr", "dplyr", "Matrix",
  "gamlss", "cNORM", "arrow", "foreign"
)
ip <- rownames(installed.packages())
to_install <- setdiff(needed, ip)
cat("Missing packages (", length(to_install), "): ", paste(to_install, collapse = ", "), "\n", sep = "")

if (length(to_install) > 0) {
  install.packages(
    to_install,
    lib = ulib,
    repos = "https://cloud.r-project.org",
    type = "binary",
    Ncpus = 4
  )
}

ip2 <- rownames(installed.packages())
cat("\n=== VERIFICATION ===\n")
for (p in needed) {
  cat(sprintf("  %-14s : %s\n", p, ifelse(p %in% ip2, "OK", "MISSING")))
}
