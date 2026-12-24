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

## Extension study (written and committed before any extension model was trained at full size)
Why: the first study used one soil laboratory, one milk instrument and regression only. Most recent papers that compare models
in analytical journals classify Raman or SERS spectra of patients. The extension asks whether the findings carry over.

New data, none of it used before:
- AfSIS-I (Africa, mid-infrared, another laboratory and instrument than KSSL): total carbon, clay, pH. Groups: 58 sampling sites,
  formed by linking points at most 5 km apart (chosen from the coordinates only; 5, 10, 20 and 50 km give the same sites).
- ICRAF-ISRIC (world soil profiles, mid-infrared): clay, pH, cation exchange capacity. Groups: soil profiles with at least 5 samples.
- Urine Raman spectra (Zenodo 7343559): diabetic against non-diabetic kidney patients. Groups: urine samples, about 10 scans each.
- Urine SERS spectra (Zenodo 19369604) at 532 nm and 633 nm: ischaemic stroke against controls. Groups: 101 participants, 40 random
  spectra each. The two wavelengths come from the same participants and are not independent evidence.
Five-fold cross-validation by group, tuning inside the training groups, eight models, seeds 11, 22, 33. A full-size training run is
used whatever its accuracy; near-chance models stay in.

New tests:
- Two-scale rule: report a lower error only if the t-test on group differences AND the t-test on log error ratios are both
  significant in the same direction. This is an intersection-union test (Berger, 1982), not a new principle. It was chosen on the
  tasks of the first study, seeds 11 and 22, out of seven candidates. The others (jackknife and delta-method tests of the log ratio
  of mean errors, Johnson's skewness-corrected t-test, a jackknife version of the rule) gave more false claims at equal MSE or no
  gain; all are reported in the supplement.
- Classification: exact McNemar test over all spectra (usual practice), paired t-test over spectra, clustered McNemar test
  (Durkalski et al., 2003), t-test on per-patient error rates, McNemar test on one majority vote per patient.
New null for classification: "balanced". Patients are drawn with unequal probabilities, as close to equal as possible, so that both
models have exactly the same mean error rate in the population. No prediction is changed. Pairs in which one model is at least as
good for every patient have no such population and are left out; their number is reported.

Criteria, averaged over model pairs, targets and seeds; alpha = 0.05:
- E1 AfSIS, K = 5, m = 20: paired t-test over samples, centred on the truth, gives more than 15% false claims.
- E2 AfSIS and ICRAF-ISRIC, K = 5 (m = 20 and m = 5): error-ratio t-test, centred on its own truth, gives at most 7.5%.
- E3 Same settings: two-scale rule gives at most 7.5% false claims both at equal MSE and at equal typical ratio.
- E4 Same settings: two-scale rule detects at least 80% as many real differences as the t-test on group differences.
- E5 Raman and SERS, K = 20, m = 10: McNemar test over spectra gives more than 15% false claims in the balanced population, in
  each of the two data sources.
- E6 Same setting: t-test on per-patient error rates gives at most 7.5%.
All results are reported whether or not a criterion is met.

Practice audit: open-access full texts (Europe PMC) from analytical journals, 2024-2026, that combine Raman, SERS or infrared
spectra with machine learning or chemometrics. Papers are drawn at random with a fixed seed. Recorded per paper: are predictive
models compared; is a test or interval used for that comparison; are there several spectra per specimen; is the data split by
specimen stated. The rules are fixed in `experiments/practice_audit.py` before reading; no paper is named as faulty.

### Outcome and additions after the extension results were read
E1, E2, E3 and E6 were met. E4 (72% instead of 80%) and E5 (SERS 12.9%, not above 15%) were not. No setting was changed and no model
was retrained after the results had been seen. Added afterwards and exploratory:
- Virtual studies in which no group and no spectrum is drawn twice (`distinct_soil.py`, `extension_checks.py`). They give lower rates
  for tests over spectra (SERS 8.6%), and the abstract uses these lower figures.
- Comparison of the planning formula with virtual studies (`planning_check.py`), and in populations with a known gain in accuracy
  (`planning_classes.py`). The planned numbers of patients gave 70 to 76% instead of 80% detection for a gain of ten points.
- Leakage audit of the new collections (`leakage_audit_extension.py`).

## Second extension (written and committed before any model of it was trained)
Why: internal review named three weaknesses: patients represented by urine only and by classifiers of modest accuracy; all evidence
from virtual studies in which the null was constructed; planned patient numbers that reached 70 to 76% instead of 80%.

Data: Raman spectra of prostate tissue, benign against cancer (Zenodo 3962649, public domain), 4220 raw spectra, about four per tissue
core, three hospitals. Known when this was written: number of spectra, cores, labels and hospitals. The data do not say which cores come
from the same patient. The eight classifiers are therefore always trained on two hospitals and tested on the third, so that no
patient can be on both sides. Tuning by core inside the training hospitals. Groups are cores. Two cores of one patient count as two groups,
so the effect of patients may be underestimated. Fluorescence and substrate background are removed with an iterative polynomial fit
of order 6 to each spectrum, fixed here. Seeds 11, 22, 33.

Replication study, without any constructed null: a small study of K whole groups is drawn without replacement, each with up to m distinct
spectra. The winner it claims (p < 0.05) is compared with the better model in all groups that were not drawn. Settings: classes K = 20, m = 10
(tissue: m = 4); concentrations K = 5, m = 20 (ICRAF-ISRIC m = 5). 500 studies per pair of models. For tissue the remaining groups are
taken from the other two hospitals only.

Planning, corrected: the spread between patients is measured in a population in which the gain exists (patients re-weighted), not in
the original one. This was derived from the urine data; tissue is the test.

Criteria, averaged over pairs and seeds:
- F1 Tissue, K = 20, m = 4, balanced population: McNemar test over spectra gives more than 7.5% false claims.
- F2 Same setting: t-test on error rates per core gives at most 7.5%.
- F3 Replication study: in each of urine Raman, SERS, tissue, AfSIS, ICRAF-ISRIC and KSSL mid-infrared, the usual test claims a winner that
  the other groups contradict more often (per 100 studies) than the t-test on one value per group does.
- F4 Tissue: with the corrected planning, a gain of ten points in accuracy is detected in 75 to 85% of studies.
All results are reported whether or not a criterion is met.

### Outcome of the second extension
F2 was met (2.3%). F1 (7.1%, not above 7.5%), F3 (true in five of six collections, not in tissue) and F4 (86%, not 75 to 85%) were not.
Nothing was changed or retrained after the results had been seen. Added afterwards and exploratory:
- The design effect as a predictor of false claims (`design_effect.py`), prompted by the weak effect in tissue.
- Tests on the complete data without virtual studies (`whole_data.py`).
- In studies with distinct spectra, the McNemar test made 2.4% false claims for tissue (`extension_checks.py`).
- The planning numbers for classes in the main text now come from the corrected calculation (`planning_corrected.py`).

## Third extension (written and committed before any model of it was trained and before the spectra had been read)
Why: the design effect as a predictor of false claims was found after the data had been seen, dense maps were missing, and no data showed what
repeated measurement of one patient in several laboratories is worth.

Data: Raman maps of oesophageal tissue, 560,819 spectra of 50 patients, each patient measured in three centres on adjacent slices (Zenodo
10405264, CC-BY). Known when this was written: patients, maps, centres, labels and spectra per map. Up to 200 spectra per patient are drawn at
random, evenly over its maps (seed 20261223). Classes: neoplasia (low-grade and high-grade dysplasia, adenocarcinoma) against none (normal
squamous, intestinal metaplasia). Range 500 to 1800 cm^-1, polynomial background of order 6 as for prostate tissue. The eight classifiers with
unchanged settings, five folds by patient, seeds 11, 22, 33.

Virtual studies: 20 patients drawn with replacement (balanced population: with unequal probability); within a patient, all spectra of a study
are distinct. m = 10, 50 and 100. 1000 studies per pair.

Criteria, averaged over pairs and seeds:
- G1 Prediction: for the paired t-test over spectra (centred), the rate expected from Eq. (4), with the intraclass correlation from all data, differs from
  the observed rate by at most 5 percentage points on average (mean absolute deviation over pairs, seeds and the three values of m).
- G2 McNemar test over spectra, m = 50, balanced population: more than 15% false claims.
- G3 t-test on error rates per patient, m = 50, balanced population: at most 7.5%.
- G4 Wrong level: a t-test on error rates per map (three centres per patient counted as independent, 16 to 17 spectra per map), balanced population:
  more than 7.5% false claims.
- G5 Corrected planning: a gain of ten points is detected in 75 to 90% of planned studies (m = 50).
All results are reported whether or not a criterion is met.

Exploratory, for the soil collections: which properties of a group (concentration, spectral distance from the training data) go along with the
difference in error between two models. No criterion.

Notes on the data, written before any result was available: the file holds one line per wavenumber and one column per spectrum; 37 exact
duplicates and one blank spectrum were removed, which leaves 9962 spectra (191 to 200 per patient). The data description names 51 patients;
the identifiers give 50.

Outcome (added after the analysis): all five criteria were met. G1: mean absolute deviation 1.1 points. G2: 24.1%. G3: 5.1%. G4: 11.8%.
G5: 84.1%. An independent program gave 23.9% for G2 and 5.1% for G3. The range of G5 (75 to 90%) was set wider than that of F4 (75 to 85%),
because F4 had been exceeded slightly. The formula in G1 used the correlation from all data, not an estimate from each small study.
Exploratory question on soil groups: concentration and spectral distance explained almost none of the difference between two models
(median cross-validated explained variance 3% for KSSL, 0% for ICRAF-ISRIC, negative for AfSIS).

## Fourth extension (written and committed before any class score had been stored and any area under the curve computed)
Why: classes had been compared by accuracy only, whereas many clinical papers report the area under the ROC curve (AUC). One paper in the audit
used the DeLong test. So far only the class decisions (0 or 1) of the classifiers have been stored, so nothing is known about their AUC.

The eight classifiers are trained again with unchanged data, folds, settings and seeds, now also storing a continuous score. The class
decisions must agree with the stored ones; any difference is reported. The AUC is computed over all pairs of spectra from different classes, each
group having equal weight. Its true difference between two models is the value for the whole collection.

Virtual studies: ten groups of each class, drawn with replacement; within a group all spectra are distinct. m = 8 for urine Raman, 10 for SERS, 4 for
prostate tissue, 50 for oesophageal maps. Groups with fewer than m spectra are left out. 1000 studies per pair of models. The true difference is subtracted
(centred), so that every significant result is a false claim.
Tests: DeLong's test over spectra (normal reference), and the clustered version of Obuchowski (1997) with the t distribution and Welch's degrees of
freedom instead of the normal distribution, because groups are few. The use of the t distribution is decided here, before any result.

Criteria, averaged over pairs and seeds:
- A1 DeLong's test over spectra gives more than 15% false claims in urine Raman and in oesophageal maps (each).
- A2 Eq. (4) carries over: with the intraclass correlation of the structural components (all data), the expected rate differs from the observed one by at
  most 5 percentage points on average over all pairs, seeds and the four collections (each collection with equal weight).
- A3 The clustered test gives at most 7.5% false claims in each of the four collections.
- A4 Complete data, no virtual studies: of the differences in AUC that are significant with DeLong's test over spectra, more than half are no longer
  significant with the clustered test, in urine Raman and in oesophageal maps (each).
Expected but not made a criterion: little excess for prostate tissue, an intermediate one for SERS.

Exploratory, no criterion: is the correlation within groups visible in the spectra themselves? For every collection, the share of the variance of the
preprocessed spectra that lies between groups (within classes) is computed at each wavenumber and compared with the correlation of the loss differences.

Addition, made while the classifiers were being trained and before any score had been read: 42 of the 1012 prostate cores hold spectra of both classes. They
cannot be drawn as a group of one class and are left out of the virtual studies. They stay in the complete-data test, for which
Obuchowski's general formula with its covariance term is used.

### Outcome of the fourth extension
A1 was met (urine Raman 41.5%, oesophageal maps 32.6%), A2 (mean deviation 1.2 points) and A3 (3.6 to 4.2%) as well. A4 was **not** met: in the
complete urine data 37% of the significant differences in AUC were lost, not more than half (oesophageal maps 76%). SERS (21.8%) was intermediate and
prostate tissue (8.3%) low, as expected. All class decisions of the 15 repeated trainings were identical to the first ones. A separate program gave
40.9, 21.7, 7.3 and 32.8%. The correlation of the spectra was examined after the other results were known.

## Fifth extension (written and committed before any sensitivity or specificity had been compared)
Why: diagnostic papers report sensitivity (spectra of diseased patients classified correctly) and specificity (the same for the other class) at the
fixed threshold of the classifier. So far this was named as a limitation. The independent units are the patients of one class only.

What is already known: the stored class decisions are used again, and false claims about accuracy and AUC on the same data have been seen. The models
and data are therefore not new; only the split by class is. No model is trained.

Virtual studies: 20 groups of one class, drawn with replacement; within a group all spectra are distinct. m = 8 for urine Raman, 10 for SERS, 4 for
prostate tissue, 50 for oesophageal maps, as for AUC. Groups with fewer spectra and the 42 mixed prostate cores are left out. 1000 studies per pair, class and seed.
Positive classes: diabetes, stroke, cancer, neoplasia.

Criteria, averaged over pairs and seeds, separately for sensitivity and specificity:
- B1 The exact McNemar test over spectra gives more than 15% false claims (balanced population) in urine Raman and in oesophageal maps, for both measures.
- B2 Eq. (4), with the intraclass correlation within the class, differs from the observed rate of the paired t-test over spectra (centred) by at most 5
  percentage points on average over pairs, seeds, both measures and the four collections (equal weight).
- B3 The t-test on one rate per patient gives at most 7.5% false claims (balanced population) in each of the four collections for both measures.
- B4 Planning as in the corrected form (spread measured in a population that has the gain): the planned number of patients of the class detects a
  ten-point gain in 75 to 90% of studies in each of the four collections (mean of both measures).
Exploratory: share of significant differences lost in the complete data; number of patients needed. All results are reported whether or not a criterion is met.

### Outcome of the fifth extension
B1, B2 and B3 were met, B4 was **not** met. B1: urine Raman 27.1% (sensitivity) and 29.5% (specificity), oesophageal maps 20.1 and 15.9%. B2: mean deviation
1.2 points. B3: 3.0 to 5.4%. B4: detection was 86 to 88% in urine and oesophageal data but 97% in prostate tissue, above the range. Reason, examined after the
result: most cores have only four spectra, and drawing four distinct ones takes all of them, so that no sampling error within the core remains, whereas the
formula allows for it. With spectra drawn with replacement, as in the earlier checks of the formula, detection lay between 81 and 89% for every
collection and measure. A separate program gave 28.1 and 30.6% for urine Raman, 11.4 and 9.0% for SERS at 532 nm, 28.2 and 16.7% for oesophageal maps (first
seed only; for the maps the main program gives 28.1 and 16.8% for that seed). With 18 patients with neoplasia, the three seeds differ widely (13 to 28%).

## Changes after internal review 1 (written before any of the results below was available)
Part A is **post hoc**: the data, the models and most earlier results were known. Part B is new data and was fixed before any model of it was trained.

### Part A. Post hoc analyses of the existing predictions
A-i. *Decision without a test.* Third rule in the replication study: the model with the better observed figure is named the winner, without any test. The studies are
the ones already drawn. Reported: how often this winner is contradicted by the groups not drawn, next to the test over spectra and the test over groups.

A-ii. *Primary drawing scheme.* From now on: groups drawn with replacement, all spectra (samples) of a group in a study distinct. This is the scheme of the third to fifth extensions.
Every collection and setting for which the groups are large enough is computed again (`primary.py`), with the same tests, nulls and number of studies. Groups with fewer
than m spectra are left out, except that urine samples with eight or nine scans enter with the scans they have when m = 10. The results with repeated spectra move
to the supplement. The criteria E1 to E6, F1 and F2 stay as they were judged; their values under the primary scheme are reported next to them, whatever they are.
For concentrations all tests are compared under the same null (equal mean squared error), and the centred rate is reported in addition, for 5, 10, 20 and 30 groups.
The recommended test is one: the t-test on one value per group. The two-scale rule moves to the supplement.

A-iii. *Stability of the winner.* For every collection, property and pair of models: is the same model better (mean over groups of the complete test data) for all three training seeds? And
of the differences that are significant over groups in the complete data for one seed, how many are not significant, or reversed, for another seed?

A-iv. *Design effect estimated inside a study.* Expected rate from Eq. (4) with the design effect estimated in each virtual study, against the observed rate of the pair.
Reported: mean absolute deviation, and how often a design effect above 2 is estimated below 1.25.

A-v. *Planning.* Effective share of groups and range over the three seeds are added for every entry; entries with a median effective share below 50% are marked as extrapolation.

A-vi. *Worked case for the main text.* Rule, fixed before the pair was looked at: oesophageal maps (most spectra per patient), first seed (11); the model with the highest accuracy over
spectra among the six that are not PLS-DA, against PLS-DA on SNV-corrected spectra (the usual chemometric reference, first in the list). Reported: both accuracies, exact McNemar test over all spectra,
t-test and 95% interval over patients, design effect. The same rule is applied to all other classification collections and reported in the supplement, whatever comes out.

### Part B. Sixth extension: classifiers with high published accuracy
Why: all classifiers so far are weak or moderate. With few errors the correlation and spread of the loss differences could be different.

Search: Zenodo was searched on 24 December 2026 with 18 queries on Raman, SERS, infrared and near-infrared classification data. Rule for choosing: two classes; one identified group (patient, animal,
sample) for each spectrum; at least 20 groups per class; at least 20 spectra per group; a licence that permits reuse; published performance of about 0.9 or higher for single spectra. Two collections met the rule, and both
are used. Only identifiers, labels, group sizes and wavenumber axes had been read when this was written.
- Raman spectra of human blood samples, Lyme disease positive or negative by serology (Zenodo 18987524, CC-BY 4.0). The file joins two campaigns. In the older one some spectra are listed under two sample names, and the
  share of positive samples differs between campaigns. Only the newer campaign is therefore used (codes LD104347 to LD104453): 104 samples in the file, 40 and 64 per class, 24 to 60 spectra each. The type codes C and SN
  are read as positive and seronegative because their numbers match the published 42 and 65.
- Raman spectra (488 nm) of the haemolymph of desert locusts kept isolated or crowded (Zenodo 19653302, CC-BY 4.0), file `CvI_Raw.csv`: 200 insects, 100 per class, 25 spectra each. The group is the insect. Insects come from
  several rearing months; both classes occur in most of them. Effects of rearing batches, if any, are not covered by this grouping.
Preparation as for the tissue data (exact duplicates removed, polynomial background of order 6), range 500 to 1800 cm^-1 (locusts: 930 to 1800, where their file starts), step 2. The eight classifiers with unchanged settings,
five folds by group, seeds 11, 22, 33.

Virtual studies: primary scheme, 20 groups, m = 10 and 20, 2000 studies per pair (`primary.py`); AUC, complete data, replication and planning as for the other collections.

Condition (not a criterion): the collections serve their purpose if the best model reaches a balanced accuracy above 0.9. If they do not, this is reported and the statement on accurate classifiers is not made for them.

Criteria, averaged over pairs and seeds:
- C1 Eq. (4), with the intraclass correlation from all data, differs from the observed rate of the paired t-test over spectra (centred, m = 10 and 20) by at most 5 percentage points on average, in each of the two collections.
- C2 McNemar test over spectra, m = 20, balanced population: more than 7.5% false claims in each of the two collections.
- C3 t-test on error rates per group, same setting: at most 7.5% in each.
All results are reported whether or not a criterion is met.
