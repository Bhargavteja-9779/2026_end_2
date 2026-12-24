# Counting spectra or counting samples?

Code for the study of how often standard significance tests claim that one model is better than another when it is not,
because test spectra come in groups (patient, specimen, batch, site, day). Infrared, Raman and SERS data.

## Install
Python 3.13, CPU only. No GPU is used or needed.

    python -m venv .venv && . .venv/bin/activate
    pip install -r requirements.txt
    python -m pytest tests

On Linux, `pip install torch --index-url https://download.pytorch.org/whl/cpu` first avoids a large CUDA download.

## Data (not redistributed here)
| File | Source | Licence |
|---|---|---|
| `ossl_all_L0_v1.2.csv.gz` (992 MB) | https://storage.googleapis.com/soilspec4gg-public/ossl_all_L0_v1.2.csv.gz | KSSL part: CC-BY |
| `data_table.csv` (11 MB) | https://doi.org/10.5281/zenodo.8263430 | CC-BY 4.0 |
| `data_urine_raw_n1979.tsv` (as `raw.tsv`) and its metadata table (as `meta.tsv`) | https://doi.org/10.5281/zenodo.7343559 | CC-BY |
| SERS archive, unpacked | https://doi.org/10.5281/zenodo.19369604 | CC-BY 4.0 |
| Prostate tissue archive, unpacked | https://doi.org/10.5061/dryad.cjsxksn3p (also Zenodo 3962649) | CC0 |
| Oesophageal tissue maps, all CSV files of the record (8.4 GB) | https://doi.org/10.5281/zenodo.10405264 | CC-BY 4.0 |

Convert the first file to Parquet, then build the modelling tables:

    python scripts/ossl_to_parquet.py ossl_all_L0_v1.2.csv.gz ossl.parquet
    python -m src.data ossl.parquet data_table.csv data/processed

The first study uses the KSSL records of the OSSL file, the extension its AfSIS and ICRAF-ISRIC records. `run_all.py` builds the
extension data when `--raw-ossl`, `--raw-urine`, `--raw-sers`, `--raw-tissue` and `--raw-oes` are given; `--first-study-only` leaves the
extensions out. Building the oesophageal data reads the 8.4 GB file line by line (about two minutes, little memory).

## Run
    python run_all.py --mode quick     # checks the pipeline; its numbers are not results
    python run_all.py --mode full      # the complete study
    python experiments/leakage_audit.py ossl.parquet

Stages are `data`, `train`, `simulate`, `analyse`; `--from simulate` starts part-way. Finished outputs are reused.

## Layout
- `src/comparison.py` the significance tests, including the moderated group t-test
- `src/models.py` the eight calibration models and grouped tuning
- `src/extra_data.py`, `experiments/classify.py`, `experiments/extension*.py` the extension: data, classifiers, virtual studies, criteria
- `experiments/replication.py`, `whole_data.py`, `design_effect.py`, `planning_corrected.py` the second extension
- `experiments/dense_maps.py` the third extension; `dense_maps_check.py` recomputes it without the project code
- `experiments/auc.py`, `auc_check.py` area under the ROC curve, and its recomputation without the project code
- `experiments/class_rates.py`, `class_rates_check.py` sensitivity and specificity, and their recomputation without the project code
- `experiments/spectral_correlation.py` correlation within groups in the spectra themselves (needs the processed spectra)
- `experiments/matrix_effects.py` which soil groups favour which model (needs the processed spectra, not only the predictions)
- `experiments/make_workbook.py` writes the spreadsheet tool in `../supplementary/` (recalculate it once in a spreadsheet program)
- `experiments/practice_audit.py` search and sampling rules of the audit of published papers
- `experiments/` training, simulation, controls, sensitivity and review checks, analysis, figures, leakage audit
- `compare_models.py` the comparison tool for other data
- `../supplementary/protocol.md` the analysis protocol, committed before any model was trained
- `../results/` machine-written results; every number in the manuscript is read from here

## Compare two models on your own data
One row per test spectrum or sample, with the reference value or class, both predictions and the group:

    python compare_models.py example/example.csv --y reference --a pls --b cnn --group project
    python compare_models.py example/example_classes.csv --y label --a plsda --b svm --group patient --classes
    python compare_models.py example/example_scores.csv --y label --a plsda --b svm --group patient --auc stroke

The same tests, except the one for the area under the ROC curve, are in `../supplementary/Model_comparison_tool.xlsx`. For concentrations the script shows the t-test on group means and
the stricter two-scale rule: a lower error is claimed only if the t-test on group means and the
t-test on group error ratios are both significant in the same direction. For classes it compares the error rates of the two
models patient by patient (add `--only CLASS` for the sensitivity or specificity alone), and with `--auc` the areas under the ROC curve by the clustered test of Obuchowski (1997). The moderated test in `src/comparison.py` made too many false claims in this study and is kept only
to reproduce that result.

## Checks
    python scripts/independent_check.py                      # headline numbers recomputed without the project code
    python scripts/check_references.py ../manuscript/build   # references against Crossref
    bash ../manuscript/build/build.sh python soffice         # all documents from the result files

Seeds 11, 22 and 33 were fixed in advance. Neural-network results can differ slightly between CPU types.
