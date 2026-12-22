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
Logged after a reduced smoke test of the training code, before any full training run and before any virtual study:
1. Virtual studies draw groups, and samples within groups, with replacement, so that the reference set acts exactly as the
   population and delta_true is known without a finite-population correction.
2. The shifted null (delta = delta_true) is only defined for tests on the mean difference. A second null is added that is
   valid for every test, including Wilcoxon and the F-test: the labels A and B are swapped at random for whole groups, so
   the two models are exchangeable while within-group correlation is preserved. Both nulls are reported.
3. Milk has 23 dates, too few for a 50/50 split. Its predictions come from leave-one-date-out training with nested tuning.
4. The prior of the moderated test is fitted by moment matching to virtual studies from the other targets.
5. PLS appears twice (raw spectra; first derivative + SNV), giving 8 models and 28 pairs per task.
6. Tuning uses at most 1500 training samples (700 for milk); PLS uses all of them. Final fits use up to 6000 samples.
7. Pitman-Morgan test for equal error variances added as a sample-level comparator, because Fearn's 2024 tutorial
   (J. Chemometrics, e3549) recommends it over the F-test for paired predictions. Added before any virtual study was run.
8. Milk is additionally analysed with cows as groups (predictions still from leave-one-date-out training).
9. Tuning ranges widened. A check of the trained models, made before any false-claim or power result was read, showed
   choices at the edge of the grid (PLS on raw spectra: 30 components in 100% of fits; MLP regularisation 98%; LightGBM
   leaves 85%; SVR kernel width 76%). All models except the CNN were retrained with wider grids and all virtual studies
   were rerun. The CNN grid had two values per setting, both chosen often. Group correlations from the first fits had been
   seen at this point; no test result had been.
10. Post-hoc controls added after the main results were read (`experiments/controls.py`). Reason: false claims of sample-level
    tests were about 14% for milk dates although the within-date correlation is near zero, so grouping cannot be the only
    cause; and null 2 adds correlation of its own when two models differ strongly. The controls separate the effect of
    grouping from that of the loss distribution. A t-test on per-group log MSE ratios is also examined. All of this is
    exploratory and is labelled so in the manuscript.

## Confirmatory study (written before the models below were trained)
The t-test on per-group ln(MSE_A/MSE_B) was found after the main results were read. It is therefore tested on three
properties not modelled so far: soil cation exchange capacity and total nitrogen (mid-infrared, projects) and milk urea
(dates; cows secondary), with the same models, seeds and virtual-study design. Criteria, at K = 5 and m = 20, averaged over
pairs, properties and seeds:
- C1 False claims of the log-ratio t-test, centred on its own true mean log ratio, are <= 7.5%.
- C2 It detects more differences than the t-test on group mean differences.
- C3 The paired sample-level t-test exceeds 15% false claims.
The same spectra and projects are used as before, so this confirms transfer to new properties, not to new laboratories.
The log ratio has its own target: the typical proportional difference per group, not the mean difference in squared error.
How often the two targets disagree in sign is reported.

## Further additions after the main results (exploratory)
11. Sensitivity checks (`experiments/sensitivity.py`): very small and unequal groups, distinct samples, absolute errors, families
    of comparisons.
12. Checks prompted by internal review (`experiments/review_checks.py`, `seed_ranking.py`, `pls_components.py`): equal mean squared
    errors, distinct groups, cluster-robust and mixed-model tests, wrong grouping variable, stability over training seeds, PLS
    component limit. The equal-error check showed that the log-ratio test can report a difference when mean squared errors are
    equal. The recommendation was changed because of this result.
13. The sample-weighted true difference named under "Estimand" was computed late, during the review rounds.
