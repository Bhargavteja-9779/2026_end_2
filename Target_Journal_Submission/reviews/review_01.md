# Internal review 01: Methodology and significance
AI-assisted internal review; not peer review by the journal.

## Summary (at most 120 words)
The question matters, and the core result is credible: tests that count correlated spectra give too many significant results. Six points need work before submission.
- The paper's own audit shows that authors mostly use no test. The error studied is therefore not "the usual" practice.
- The recommended tests reduce the number of claims, but a single claim is hardly more reliable. The abstract omits this.
- The primary simulations draw the same spectrum repeatedly, which inflates several headline figures.
- "Better algorithm" is claimed, but only fixed trained models are tested.
- The classifiers are weak. Prostate accuracy is also near the majority share, and the paper does not say so.
- The spectral-correlation check, promoted in the abstract, clears almost none of the studied data.

## Comparison with accepted papers
Paper details come from the project's journal profile. For the microplastics paper I also read the abstract in a repository. I did not read the other full texts.

| Accepted Talanta paper | Position of this manuscript |
|---|---|
| [Criteria for automatic identification of microplastics by micro-Raman across instruments](https://doi.org/10.1016/j.talanta.2025.128834) ([abstract](https://iris.inrim.it/handle/11696/88144)). The closest type: a decision criterion tested over instruments. | **Above** in number of collections and in criteria fixed beforehand. **Below** in direct use: that paper ends with one threshold (Pearson 0.6244 for PET, 95% true positives) for a concrete task. This one ends with seven bullet points and no analytical decision that changed. |
| [Mid-infrared machine learning on lipid mixtures](https://doi.org/10.1016/j.talanta.2024.126062). 118 mixtures, 9 spectra each, split by sample, coverage of intervals checked. | **Above** in statistical depth and generality. **Below** in own measurements and in a link to a needed concentration accuracy. |
| [Age of bloodstains by NIR and UV-Vis](https://doi.org/10.1016/j.talanta.2024.126444). 27 stains, 972 spectra, separate session as test set. | **Above** in the treatment of independent units. **Below** in a real-sample demonstration. |
| [SERS for sepsis](https://doi.org/10.1016/j.talanta.2025.129332). 653 cultures, 20 spectra each, own network against four others, external set. | This is the kind of paper the manuscript wants to correct. **Above** in inference between models. **Below** in classification task, external set and own data. |

Overall it is at or above the typical level in statistics, and below it in demonstrated analytical applicability.

## Problems

### P1 [major] The error studied is not the usual practice, and the paper's own audit shows it
**Location**: Abstract lines 18-26; Sections 3.2 and 3.12; Fig. 3 ("Usual test"); `results/practice_audit.csv`.

**Evidence**:
- The abstract says "The usual tests treat every spectrum as independent" and "We measured how often this produces false winners."
- In the audit, 32 of 53 papers compared algorithms and only 6 tested the difference. Only 2 of those 6 counted repeated spectra: one F-test and one DeLong test.
- The one paper with a McNemar test is coded `repeats = no`. So no audited paper used McNemar over repeated spectra, yet this is the headline test for classes.
- Section 3.12 admits that most claims "rested on two figures without any test". The abstract does not mention the audit.

**Why it matters**: A reviewer will ask whom this helps. The common practice is to name the model with the higher figure, and the paper never measures how often that is wrong.

**Exact fix**:
1. Add a third decision rule, "no test: the model with the better figure wins", to the replication study (`replication.py` already computes the sign of the observed difference and the better model in the groups not drawn). Report per collection how often this winner is contradicted, next to the test over spectra and the test over groups.
2. Put this result and the audit counts (32 compared, 6 tested, 2 counted repeats) in the abstract.
3. Replace "usual test" by "test over spectra" in text and figures.

### P2 [major] The remedy makes fewer claims, not more reliable ones; abstract and conclusions omit this
**Location**: Section 3.10 lines 388-394; Tables S25 and S31; Abstract lines 22-24; Conclusions lines 497-500.

**Evidence**:
- Share of claims contradicted, test over spectra against test over groups: urine Raman 32% and 28%, SERS 40% and 40%, prostate 51% and 51% (Table S31).
- The main text gives the first two shares but not the 51% for prostate.
- In the original urine Raman data (20 patients, 10 spectra) the t-test per patient is significant in 6.7% of studies, against 4.4% when no difference exists (Tables S24, S25). It hardly separates the two situations.
- The conclusions still say "One value per group solves most of the problem". The abstract says only that such tests "kept false claims near 5%".

**Why it matters**: Readers will conclude that a significant result over patients can be trusted. The paper's own data say otherwise for small studies with close models. This is the most useful practical message, and it is buried.

**Exact fix**:
1. Add to the abstract and conclusions: "With 20 patients and similar models, a winner found by a test over patients was still contradicted by the remaining patients in 28% to 51% of claims."
2. Give the 51% for prostate in Section 3.10.
3. Change "solves most of the problem" to "controls the rate of false claims, but does not make a small study informative".
4. Show the detection rate next to the false-claim rate for classes in the main text. At present it is only in Table S25.

### P3 [major] The primary simulations draw the same spectrum repeatedly, which inflates the main figures
**Location**: Section 2.3 lines 106-107; Section 3.2; Figs. 3 and 4; Table 2; criteria E1, E5, F1; `comparison.py` `draw`, `extension.py` `pick`.

**Evidence**:
- Spectra within a group are drawn with replacement: 10 from about 10 scans of a urine sample, 4 from about 4 of a prostate core. A real study does not contain duplicate spectra.
- Rates with replacement against distinct groups and spectra: urine 36.8 and 31.9%, SERS 12.9 and 8.7%, prostate 7.1 and 2.4%, ICRAF-ISRIC 27.2 (read from Fig. 3) and 20.8%.
- The text concedes "Repeated drawing adds to the correlation". Still, Fig. 4, Table 2 and most of the text in Sections 3.2 to 3.4 use the inflated scheme.
- For KSSL mid-infrared, vis-NIR and milk, the text gives only rates with replacement (15.1% to 35.2%). Fig. 3 has no open circle for them, although distinct draws were run (Table S12 at m = 10: 22.5, 12.0, 8.6, 16.2%).
- The abstract mixes schemes. For urine and SERS, patients and spectra are distinct. For tissue maps and AUC, patients are drawn with replacement and only spectra are distinct.

**Why it matters**: Part of the reported effect is created by the simulation. For prostate the sign of the conclusion changes, from above to below 5%.

**Exact fix**:
1. Make "groups with replacement, spectra distinct within a group" (already used in the third to fifth extensions) the primary scheme for every collection. Redo Figs. 3 and 4, Table 2 and the figures in the abstract with it.
2. Move the results with repeated spectra to the supplement. Keep the preset criteria as judged, and state each outcome under both schemes.

### P4 [major] Claims concern algorithms, but only fixed trained models are tested
**Location**: Title; Abstract line 18 ("one algorithm outperforms another"); Conclusions line 492 ("declare one algorithm better when it is not"); Limitation five; Section 3.10; `classify.py` `run`; `replication.py`.

**Evidence**:
- The "truth" is the mean loss of stored predictions. A new training set is never drawn inside a virtual study.
- The authors' own check: with other training halves the same model had the lower mean squared error in all three cases for only 80% of pairs. This was done for the first study only.
- In the extensions the best model changes with the seed. Urine Raman: logistic, SVM, logistic. Oesophagus: PLS-DA, logistic, logistic. AfSIS clay: gradient boosting, MLP, MLP (`extension_models.csv`, `dense_maps_models.csv`).
- With five-fold or leave-one-hospital-out prediction, "model A" is several trained models. Groups in one fold share a training set. The complete-data tests (Fig. 5a, Table S30) treat them as independent, and this is not discussed.
- For prostate replication, the claim from one hospital is checked with different trained models in the other two. "Contradicted" therefore mixes sampling error, hospital and training set.

**Why it matters**: Papers claim that an algorithm is better. For that question even the recommended tests can be too optimistic, so "kept false claims near 5%" does not hold for the claim readers want to make.

**Exact fix**:
1. Write "trained model" instead of "algorithm" in the abstract, Section 3.12 and conclusions. State in the abstract or first recommendation that the tests do not cover variation from training.
2. Report for all collections the share of pairs with the same winner in all three seeds, and the share of significant group-test results that reverse or vanish with another seed.
3. Add a sentence on folds sharing training data in Section 3.10, and a recommendation (repeat training, report how stable the winner is).

### P5 [major] All classifiers are weak; transfer to the accurate classifiers of published papers is not shown
**Location**: Section 3.1 lines 206-209; Section 4.3 line 476; Table 1; `code/data/predictions/tissue_cancer_11.json`.

**Evidence**:
- The text names urine Raman and oesophagus as close to the majority share. For prostate it reports 0.81-0.83 without comment, and the limitation speaks of "modest accuracy for urine and oesophagus".
- The stored majority share for prostate is 0.795. Balanced accuracy is only 0.64-0.71 (`extension_models.csv`), and specificity is 0.31-0.53 (Table S39).
- The best accuracy on any balanced task is about 0.74 (SERS).
- The paper justifies this with "the behaviour of the tests, not the diagnosis, is studied here". But the correlation and spread of the loss differences, on which every rate and Table 4 depend, come from these models.

**Why it matters**: Journal papers often report 85-95% accuracy (for example 86% against 74%, or about 95%, in profile entries 16 and 9). With few errors, discordant spectra are rarer and may concentrate in a few patients. The rates could be higher or lower, and the paper cannot say which.

**Exact fix**:
1. Add the majority share and balanced accuracy to Table 1, and correct the prostate statement.
2. Add one public classification collection with replicate spectra and accuracy above 90%, analysed with the unchanged pipeline.
3. If that is impossible, show how the loss correlation varies with accuracy over the existing pairs, and restrict the abstract to "classifiers of modest accuracy".

### P6 [major] The check "before any model was trained" is over-promoted
**Location**: Abstract lines 35-39; Section 3.9 lines 369-375; Recommendation lines 456-459; Table S38.

**Evidence**:
- The rule says counting is probably harmless if (m − 1) times the spectral share is "well below one". With the paper's values:

| Collection | m | (m − 1) × share |
|---|---|---|
| Prostate | 4 | 1.07 |
| ICRAF-ISRIC | 5 | 3.2 |
| SERS | 10 | 3.4-3.8 |
| Urine Raman | 10 | 8.9 |
| Oesophagus | 50 | 9.8 |
| KSSL mid-infrared | 20 | 10.5 |
| AfSIS | 20 | 12.2 |
| Milk dates | 20 | 0.7 |

- It would not clear prostate, where counting did no harm. No collection is clearly cleared; milk is the closest.
- Milk is also where the bound fails most often: 26 of 336 pairs lie above it, with 23 dates.
- The value overstates the loss correlation by a factor of about 2 to 12.
- There is no theoretical reason for a bound. The analysis is post hoc on ten partly related data sets. The abstract does not say it was exploratory.

**Why it matters**: The abstract presents as a practical tool something that gives nearly the same answer ("group your data") everywhere. Analysts could also use it to excuse counting spectra.

**Exact fix**:
1. Remove the sentence from the abstract, or write "In an exploratory comparison, the correlation of the spectra was usually higher than that of the losses".
2. Add the (m − 1) × share values to Table S38 and state which collections the rule would have cleared.
3. Drop the recommendation, or limit it to "a low value does not replace the test over groups".

### P7 [moderate] Fig. 3 compares tests under different nulls, and "recommended test" differs from the recommendation
**Location**: Fig. 3 and caption; Section 4.1 lines 450-453; Section 3.3; Table 2; Table S20; `figures_extension.py` line 22.

**Evidence**:
- For concentrations the figure plots the test over samples under the centred null and the two-scale rule under equal mean squared error. The same test is lower under the second null: AfSIS 44.2 against 38.4%, KSSL 35.2 against 30.7%, milk by cow 29.2 against 23.3% (Tables S18, S20).
- The caption calls the two-scale rule "the recommended test". Section 4.1 recommends the t-test on group mean squared errors and calls the two-scale rule "a stricter option".
- For that recommended t-test, the centred rate gets worse with more groups: AfSIS 11.4% with 5 and 13.3% with 20 groups; KSSL mid-infrared 9.2% and 10.9% (Table S20). The main text and Table 2 give the centred rate for five groups only.

**Why it matters**: The contrast in the main figure is enlarged. Readers are also not told that more groups did not repair the interval they are asked to report.

**Exact fix**:
1. Plot all tests for concentrations under equal mean squared error, and add the t-test on group means as its own marker.
2. Name one recommended test consistently.
3. Add the centred rates for 20 groups to Table 2, and say in Section 4.1 that the interval stayed too narrow with up to 30 groups.

### P8 [moderate] The abstract's rates depend on spectra per patient, which it does not give, and it omits the null case
**Location**: Abstract lines 28-33 and 39-41.

**Evidence**:
- "32% ... for urine Raman, 24% for tissue maps and 9% for SERS" refer to 10, 50 and 10 spectra per patient. Tissue maps give 7.6% with 10 spectra, and SERS gives 23.3% with 20 (repeated drawing).
- The apparent ranking of techniques is therefore largely a choice of m.
- Prostate tissue is missing from the abstract: 2.4% false claims, 0% of significant differences in accuracy lost, and more contradicted claims from the test over groups (2.3 against 1.6 per 100).

**Why it matters**: The design effect is the message, but the abstract reads as a ranking of techniques and leaves out the counterexample.

**Exact fix**: Give the number of spectra with each rate, and add "with four spectra per prostate core, counting spectra did no harm".

### P9 [moderate] The "preset" confirmation of Eq. (4) is weak evidence and covers classes only
**Location**: Abstract lines 33-35; Section 3.8; Conclusions lines 495-497; criteria G1, A2, B2; Fig. 5b.

**Evidence**:
- Eq. (4) follows from the variance formula and approximate normality. The correlation is computed from the same finite population from which the studies are drawn. Agreement within 5 points is close to guaranteed with 20 groups and bounded losses. It checks the arithmetic, not prediction for a new study.
- No preset criterion tested concentrations. There the mean deviation was 7.8 points for KSSL and 8.5 for AfSIS (`design_effect.json`), and Fig. 5b shows rates of 60-80% at design effects below 2.
- Estimated from five groups, the design effect was missed (estimate below 1.25 when truly above 2) in 28% of studies.
- G1 concerns the paired t-test, while the rates quoted just before it in the abstract are for the McNemar test.
- Three preset criteria tested Eq. (4) (G1, A2, B2), not "two tests".

**Why it matters**: "The design effect tells the cases apart, as a preset test on new patients confirmed" is broader than the evidence. Pooling such criteria also makes "Sixteen of 23" uninformative.

**Exact fix**:
1. Limit the claim to classes, and add that for concentrations the rate was often higher than expected.
2. Report as the main result the prediction from the design effect estimated inside each small study: deviation and misses.
3. Replace the count of criteria in the abstract by the important failures (E4, E5, F3).

### P10 [moderate] Planning numbers are presented as firmer than they are
**Location**: Abstract line 47; Table 4; Section 3.11; `dense_maps_planning.csv`; Table S28.

**Evidence**:
- "about 12 to 94 patients": the 12 comes from oesophageal maps. By my count from the file, the median for a ten-point gain is about 22 for seed 11 and 11 for seeds 22 and 33, with single pairs from 5 to 48. The pooled median of 12 hides a twofold effect of training.
- It rests on 50 patients re-weighted so that the gain exists. For many pairs the effective share is below half, that is, fewer than 25 patients.
- Table 4 prints gains of 15 and 20 points, where effective shares fall to 44% and 26% (SERS) and 42% and 24% (prostate). The supplement calls the 15-point SERS row of the first version "less realistic"; the main table has no such warning.
- The virtual checks draw from the same re-weighted population, so they do not test this assumption.

**Why it matters**: Table 4 is what analysts will copy ("Plan with Table 4"). Twelve patients could be cited to justify small studies.

**Exact fix**:
1. In the abstract, give the urine range (46 to 94 patients), or state "12 with 50 mapped spectra each, uncertain".
2. Add the effective share and the range over seeds to Table 4.
3. Remove cells with an effective share below 50%, or mark them as extrapolation.
4. Recommend the upper quartile for planning.

### P11 [moderate] The two-scale rule takes much space for little proven benefit
**Location**: Eq. (3); Sections 2.5 and 3.3; Table 2; Section S4.

**Evidence**:
- The rule was chosen after the first study from seven candidates. It missed its preset sensitivity criterion (72% instead of 80%).
- On the new data with five groups it detected 3.3% of differences, against 2.1% false claims at equal mean squared error. The t-test on group means detected 4.6%, against 3.1%.
- The text itself says that with five groups "its advantage over the t-test on group means is small". The final advice is the simpler test.

**Why it matters**: The key message for a chemist is "one value per group, then a t-test". A second concept with its own equation obscures it.

**Exact fix**: Move Eq. (3), the choice of the rule and its rows to the supplement. Keep one sentence in Section 4.1 for users with 20 or more groups.

### P12 [moderate] No analytical decision is shown to change
**Location**: whole paper; Section S8.

**Evidence**:
- The only worked example is soil organic carbon in the supplement, and there all three tests agree ("All three tests agree here").
- The lost differences in Fig. 5a are anonymous pairs of the authors' own models.
- The journal profile lists "demonstrated analytical applicability" as a criterion, and 19 of 20 comparison papers appear to have own measurements. The authors' own accepted paper on public data alone shows that lack of own data need not be fatal.

**Why it matters**: Without a concrete case, the paper may be judged as statistics applied to public data.

**Exact fix**: Add one short example to the main text from the complete patient data (for example oesophageal maps or SERS). Name two models and give their accuracies, the McNemar p-value over spectra, the p-value and interval over patients, the design effect, and the resulting change of conclusion. Choose the pair by a rule stated in advance (for example best model against PLS-DA, first seed), and give the spreadsheet input for it.

## Not checked
- No code was run (read-only tools). Numbers were compared between text, supplement and some result files only. The medians per seed in P10 were counted by hand from the CSV.
- The commit times of protocol and criteria were not verified. The repository link in the manuscript is still a placeholder, so readers cannot verify them either.
- The audit coding was not compared with the source papers.
- The spreadsheet tool, and Figs. 1, 2, 4, 6, 7 and 8 as images.
- Full texts of the comparison papers. One repository copy returned error 403, and the sepsis preprint page showed only its title.
- Novelty: two general searches found no spectroscopic study of false-claim rates between models. They did show that clustered data are treated in radiology ([example](https://pubs.rsna.org/doi/abs/10.1148/radiol.2212010280)). This is not a complete search.

## Recommendation
**Major revision.** The central finding, that counting correlated spectra raises false claims and that the design effect explains it for classes, stands. The framing as usual practice, the simulations with repeated spectra, the wording about algorithms and the message about the remedy go beyond or hide what the results show. Most fixes use existing predictions and code. Only the accurate classification collection (P5) needs new modelling.
