# Reproducibility package validation — 23 December 2026

## Acquisition and integrity

- Downloaded 173 files from the thesis project Drive: 12 original notebooks, 12 processed data/manifest files, and 149 original output files.
- Verified the downloaded byte counts against Drive metadata for all 173 files; retained original files without alteration. Output files comprise 116 CSV and 33 PNG.
- Preserved all 12 original notebooks under `00_Original_Notebooks/`. The 12 corresponding portable copies change environment setup, paths, installation handling and cell-output metadata only.
- Validated notebook formats, compiled all portable Python code cells, and removed dependency on hard-coded Colab/Drive paths.
- Verified the science dataset (7,250 students; 196 schools; 111 columns; all 80 BRR weights and 10 science PV columns).
- Compared all five processed CSV/Parquet pairs: corresponding schemas (column names and dimensions) and values match when reading string codes as strings to retain leading zeros. The freshly regenerated NB03 analysis-ready Parquet also matched the supplied snapshot.
- NB10's original notebook has distinct accumulator-list and per-PV variance variable names, i.e. the prior append/name collision is repaired.

## Actual computational verification

The Python-only path was executed from the included data and retained prerequisite outputs in a separate workspace. The ordinary Jupyter kernel could not start because the validation host blocks local TCP/IPC kernel sockets; the plain Python cell engine was used instead. No statistical code changes were required to make the tests pass.

| Notebook | Status | CSV result files compared |
|---|---|---:|
| NB01 | Not rerun; requires raw OECD archives | — |
| NB02 | PASS | 13/13 |
| NB03 | PASS | 8/8 |
| NB04 | PASS | 7/7 |
| NB05 | PASS | 11/11 |
| NB06 | Not rerun; R/WeMix unavailable in this host | — |
| NB07 | PASS using saved NB06 outputs | 8/8 |
| NB08 | Not rerun; requires large raw student archive | — |
| NB09 | PASS using supplied science extension | 15/15 |
| NB10 | PASS using supplied science extension | 12/12 |
| NB11 | PASS using supplied science extension | 14/14 |
| NB12 | PASS using saved NB08 QC and regenerated NB09–11 outputs | 9/9 |
| **Total** | **9 rerun, 9 successful** | **97/97 match** |

The comparison uses rtol=1e-6 and atol=1e-8 for numerical values and exact text/column/shape equality for other fields. It is not a bit-for-bit floating-point comparison. The untouched remaining 19 CSV reference outputs from NB01, NB06 and NB08 are included; they were not independently regenerated. See `validation/python_run_log.json` and `validation/csv_comparison.txt`.

## Qualification

Full end-to-end raw-data execution, the exact original Python package lockfile, and independent R/WeMix refitting remain unverified. The original R/WeMix notebook records the actual R and WeMix versions; the reproduction instructions specify them. Source OECD ZIP files are intentionally not included; obtain them from OECD. The data and original notebooks are preserved and the package does not update thesis text or infer a code license. No GitHub upload was performed as part of package creation.
