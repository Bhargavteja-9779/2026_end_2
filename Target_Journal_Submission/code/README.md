# Comparing calibration models when test samples come in groups

Code for the study of how often standard significance tests claim a difference between two calibration models that does
not exist, when test samples are grouped by project, day or animal.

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

Convert the first file to Parquet, then build the modelling tables:

    python scripts/ossl_to_parquet.py ossl_all_L0_v1.2.csv.gz ossl.parquet
    python -m src.data ossl.parquet data_table.csv data/processed

Only KSSL records of the OSSL file are used.

## Run
    python run_all.py --mode quick     # checks the pipeline; its numbers are not results
    python run_all.py --mode full      # the complete study
    python experiments/leakage_audit.py ossl.parquet

Stages are `data`, `train`, `simulate`, `analyse`; `--from simulate` starts part-way. Finished outputs are reused.

## Layout
- `src/comparison.py` the significance tests, including the moderated group t-test
- `src/models.py` the eight calibration models and grouped tuning
- `experiments/` training, simulation, controls, sensitivity and review checks, analysis, figures, leakage audit
- `compare_models.py` the comparison tool for other data
- `../supplementary/protocol.md` the analysis protocol, committed before any model was trained
- `../results/` machine-written results; every number in the manuscript is read from here

## Compare two models on your own data
One row per test sample, with the reference value, both predictions and the group (batch, animal, day, site):

    python compare_models.py example/example.csv --y reference --a pls --b cnn --group project

Decide first which question matters. The test on error ratios asks which model is usually better in a new group. The test on
group means asks about the mean squared error. They can disagree when a few groups have very large errors. The moderated
test in `src/comparison.py` made too many false claims in this study and is kept only to reproduce that result.

## Checks
    python scripts/independent_check.py                      # headline numbers recomputed without the project code
    python scripts/check_references.py ../manuscript/build   # references against Crossref
    bash ../manuscript/build/build.sh python soffice         # all documents from the result files

Seeds 11, 22 and 33 were fixed in advance. Neural-network results can differ slightly between CPU types.
