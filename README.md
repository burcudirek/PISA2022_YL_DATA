# PISA 2022 Türkiye — Yüksek lisans tezi yeniden üretilebilirlik paketi

**Çalışma:** Burcu Direk, PISA 2022 Türkiye örneklemi; yaratıcı düşünmeyle ilişkili öz-bildirim indeksleri, sosyoekonomik durum ve fen başarısı. Bu depo, tez analizlerinin kodunu, işlem görmüş verilerini ve referans çıktılarını arşivler. Tezin Word/PDF metni bu pakete dahil edilmemiştir.

English summary: This repository archives the computational workflow of the Türkiye PISA 2022 thesis. It includes all twelve original notebooks, portable notebook editions, analysis data and reference results. It distinguishes survey-weighted BRR-Fay inference, multilevel robustness, and the science-achievement PV analyses. Cross-sectional indirect associations are not causal mediation effects.

## 1. Repository structure / Depo yapısı

| Folder | Content |
|---|---|
| `00_Original_Notebooks/` | NB01–NB12: the exact executed notebooks saved in the project Drive (including their original outputs). |
| `01_Raw_OECD/01_Data_Files/` | OECD source-data acquisition instructions; international SPSS ZIP archives excluded. |
| `02_Processed_Data/` | Türkiye-only CSV and Parquet datasets, variable and science-extension manifests. |
| `03_Notebooks/` | Portable NB01–NB12: Drive mount removed; repository-relative paths and installation handling adapted. |
| `04_Outputs/01_Tables/` | Original numerical result tables (CSV), including reference synthesis tables for NB07 and NB12. |
| `04_Outputs/02_Figures/` | Original figures (PNG). |
| `04_Outputs/03_Diagnostics/` | Original numerical QC tables and diagnostic plots. |
| `scripts/` | Run, compare, validate, and R dependency setup helpers. |
| `VALIDATION.md` | Package validation scope and observed results. |
| `SHA256SUMS.txt` | File checksums for integrity verification. |

The original Drive hierarchy is retained for data and outputs so the notebook dependencies are explicit. Portable notebooks preserve the statistical analysis code; the environment setup is adapted and existing cell outputs are cleared. They run in a clone or a separately staged run directory, not in the authors' Drive. Original notebooks remain unmodified.

## 2. Notebook sequence and dependencies

| Notebook | Analysis | Primary inputs |
|---|---|---|
| NB01 | Data preparation; Türkiye selection, variable and school-type construction | OECD student and school SPSS archives |
| NB02 | Data quality, missingness, sample characterization | NB01 analysis-base dataset; supplied as CSV/Parquet |
| NB03 | BRR-Fay weighted descriptive statistics | NB01 analysis-base dataset; writes analysis-ready data |
| NB04 | Bivariate correlations and group tests with BRR-Fay | NB03 analysis-ready dataset |
| NB05 | Multivariable hierarchical regression with BRR-Fay | NB03 analysis-ready dataset |
| NB06 | Survey-weighted multilevel models (WeMix), ICC, within/between-school decomposition | NB03 analysis-ready CSV; NB05 key predictor table; R + WeMix |
| NB07 | Synthesis of creative-thinking index results | NB03–NB06 result CSV files |
| NB08 | Science PV augmentation and PV/BRR-Fay quality control | OECD student SPSS archive + NB03 analysis-ready Parquet |
| NB09 | Direct associations with science achievement and hierarchical models | NB08 science analysis-ready Parquet |
| NB10 | Moderation of the ESCS–science association | NB08 science analysis-ready Parquet |
| NB11 | Simple and parallel indirect statistical associations | NB08 science analysis-ready Parquet |
| NB12 | Synthesis of the science extension | NB08–NB11 results and QC CSVs |

## 3. Data provenance / Veri kaynağı

Source: OECD, **PISA 2022 Database**, public-use files: https://www.oecd.org/en/data/datasets/pisa-2022-database.html

See [source archive instructions](01_Raw_OECD/01_Data_Files/README.md). The student and school SPSS archive files were not committed: the international student archive alone is more than 680 MB. They must be obtained separately from OECD for a raw-data rebuild. The Türkiye filtered and analysis-ready snapshots required by subsequent notebooks are provided in the repository in both CSV and Parquet formats. CSV output/header structure and original file names are retained.

| Dataset (CSV and Parquet unless stated) | Rows | Columns | Role |
|---|---:|---:|---|
| PISA2022_TUR_STU_selected_raw | 7,250 | 95 | Türkiye student selection |
| PISA2022_TUR_SCH_full | 196 | 431 | Türkiye school questionnaire records |
| PISA2022_TUR_analysis_base | 7,250 | 95 | Base analysis variables |
| PISA2022_TUR_analysis_ready | 7,250 | 101 | Core analysis-ready data |
| PISA2022_TUR_analysis_ready_science | 7,250 | 111 | Analysis-ready data plus 10 science PVs |

Actual model sample sizes differ according to the notebook's complete-case and school-type criteria. Refer to each sample-flow file. The full analysis-ready science dataset has 7,250 distinct student IDs, 196 schools, final student weight `W_FSTUWT`, 80 replicate weights `W_FSTURWT1–80`, and `PV1SCIE–PV10SCIE`. Original PISA public-use identifiers are needed for grouping and joining; do not attempt to re-identify participants. Source data remain subject to OECD's applicable terms; this package does not assign a new license to them or grant rights beyond the source terms. The thesis author should confirm the public repository's data-sharing and code-license decisions before publication.

## 4. Environment and how to execute / Çalıştırma

Python 3.12 was used to validate the portable package. See `requirements.txt` for the validation environment's package versions. A complete original Colab package lockfile was not recorded, so these are not claimed to be the exact historical Python versions. NB06 original output records **R 4.6.1** and **WeMix 4.0.3**.

After downloading/extracting this repository, open its root in a terminal. On a new environment:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell instead: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/verify_package.py
```

Install R separately (and make `Rscript` available on PATH), then:
```bash
Rscript scripts/install_wemix.R
```

### A. Rebuild from original PISA files (all 12 notebooks)

Place the two OECD archives in `01_Raw_OECD/01_Data_Files/`, then:
```bash
python scripts/run_notebooks.py --mode full
```
This copies the project to a new `runs/<timestamp>/` folder, clears the copied processed data/outputs and runs NB01–NB12 in chronological order. Raw SPSS extraction requires substantial temporary disk space and RAM. NB01 and NB08 use the raw international student data. The source repository is unchanged.

### B. Reproduce statistical analyses with included Türkiye datasets

```bash
python scripts/run_notebooks.py --mode processed
```
This executes NB02–NB07 and NB09–NB12, using the supplied NB01 processed data and NB08 science extension and QC reference files. NB06 still requires R + WeMix. The processed workflow is **not** a raw-data rebuild.

### C. Python-only path (when R is unavailable)

```bash
python scripts/run_notebooks.py --mode python
```
This executes NB02–NB05, NB07, NB09–NB12, using the supplied NB06 multilevel outputs and NB08 QC. It does not independently re-fit the WeMix models.

### D. Synthesis and targeted checks

```bash
python scripts/run_notebooks.py --mode synthesis
python scripts/run_notebooks.py --stages 9 10 11 --workdir runs/science_check
python scripts/compare_results.py runs/science_check --stages 9 10 11
```
The synthesis mode rebuilds only NB07 and NB12 using reference inputs. The runner defaults to Jupyter kernels. If the execution environment blocks local kernel sockets, use `--engine cells` to execute plain Python cells without capturing rich notebook outputs. The original notebooks contain the original rich outputs. Each run writes CSV/PNG files and a `run_log.json` status file. Specify a new/empty `--workdir` for repeat runs.

Manual execution: open the portable notebook in Jupyter/Colab from the repository tree. If the current directory is not inside that tree, set the environment variable `PISA_PROJECT_ROOT` to the absolute root before executing. Manual execution writes to the chosen root; use a separate copy to protect saved reference results. In Colab, clone/copy this repository first and install dependencies; raw data must also be present if running NB01 or NB08.

## 5. Verify numerical outputs

Reference results are the CSVs in `04_Outputs/` collected from the project Drive. Compare a run to them with:
```bash
python scripts/compare_results.py runs/<timestamp> --stages 2 3 4 5 6 7 9 10 11 12
```
Compare only stages actually re-executed. The comparison checks CSV structure, text equality and numerical closeness (default rtol 1e-6, atol 1e-8); it is not a test of causal validity or inference assumptions. See VALIDATION.md for what was actually rerun when this package was prepared.

PISA plausible values are analyzed separately and then pooled; the final sample weight and all 80 replicate weights are retained. NB06 is a separate multilevel robustness layer; it is not a replacement for the primary BRR-Fay models. The cross-sectional nature of this study limits interpretation to statistical associations.

## 6. Citation

Cite the thesis with bibliographic details supplied by its author, and cite OECD as the original data provider. When the GitHub deposit is published, cite a fixed commit or tagged release as well as the repository URL for a permanent record. No thesis title, year of degree award, DOI or code license has been guessed.
