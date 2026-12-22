# Analysis protocol (written before any model was trained)

Status when written: only metadata, group sizes and target summary statistics had been inspected. No spectra had been modelled.

## Problem
Calibration papers commonly claim that model A predicts better than model B from a paired test over individual test
samples. Test samples come in groups (project, batch, day, animal). If paired loss differences correlate within groups,
sample-level tests overstate the evidence.

## Data
- D1 KSSL mid-infrared soil spectra (OSSL v1.2, CC-BY). Groups: projects with >= 20 eligible samples.
  Targets: organic carbon (log1p), clay (%), pH (water).
- D2 KSSL visible/near-infrared, total carbon (log1p). Groups: projects.
- D3 Milk NIR transmittance (Zenodo 8263430, CC-BY). Targets: fat, protein, lactose. Groups: date; cow (secondary).

## Models
PLSR, ridge, SVR-RBF, random forest, LightGBM, MLP, and a 1D-CNN if it is feasible on CPU. All tuned by grouped
cross-validation inside the training projects, with the same training samples and a stated tuning budget.

## Splits
Whole projects go to training or to the reference population, 50/50, seeds 11, 22, 33. No project appears in both.
Preprocessing is fitted on training data only. Exact duplicate spectra are searched for across the split.

## Estimand
delta = mean over groups of the group-mean difference in squared error (A - B). Computed on the whole reference
population it is treated as the truth. Sensitivity: sample-weighted delta; absolute error.

## Virtual studies
Draw K groups from {2,3,4,5,8,10,15,20,30} and m samples per group from {5,10,20}; 2000 draws per setting.
False-claim rate = rejection rate of H0: delta = delta_true, i.e. 1 - CI coverage. Also: rate of significant claims with
the wrong sign, and power against delta = 0.

## Procedures compared
Sample level: paired t, Wilcoxon signed-rank, sign-flip randomisation test, F-test on MSE ratio, sample bootstrap.
Group level: t on group means, group sign-flip, cluster bootstrap.
Proposed: moderated group t. The between/within variance ratio is shrunk towards a prior learned from other
targets/datasets (never from the target being evaluated).
Ablations of the proposed test: no shrinkage; fixed ratio without shrinkage; prior from the same vs another matrix.

## Hypotheses
- H1 Sample-level tests at nominal 5% have false-claim rates above 15% at K = 5, m = 20.
- H2 The group t-test stays within 3-7.5% for K >= 5.
- H3 For K <= 5 the moderated test has higher power than the group t-test with a false-claim rate <= 7.5%.
- H4 At fixed K*m, more groups with fewer samples give higher power than the reverse.
- H5 H1-H3 hold on D2 and D3.

A hypothesis that fails will be reported as failed. Unit of inference for summaries: (target, model pair, seed), with
intervals by bootstrap over targets and pairs. Any deviation is logged below with its reason.

## Deviations
None yet.
