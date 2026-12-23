# R version used in the original NB06 output: 4.6.1; WeMix: 4.0.3.
# Install dependencies via CRAN; use the recorded WeMix version when available.
options(repos = c(CRAN = "https://cloud.r-project.org"))
if (!requireNamespace("remotes", quietly = TRUE)) install.packages("remotes")
if (!requireNamespace("WeMix", quietly = TRUE) ||
    as.character(packageVersion("WeMix")) != "4.0.3") {
  remotes::install_version("WeMix", version = "4.0.3", upgrade = "never")
}
cat(R.version.string, "\nWeMix:", as.character(packageVersion("WeMix")), "\n")
