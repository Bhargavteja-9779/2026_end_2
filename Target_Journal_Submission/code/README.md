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
- `experiments/` training, simulation, priors, analysis, figures, leakage audit
- `../supplementary/protocol.md` the analysis protocol, committed before any model was trained
- `../results/` machine-written results; every number in the manuscript is read from here

## Use the test on your own data
    from src.comparison import moderated_t, group_t   # D has shape (1, groups, samples per group)
    # D = squared error of model A minus squared error of model B

Seeds 11, 22 and 33 were fixed in advance. Neural-network results can differ slightly between CPU types.
