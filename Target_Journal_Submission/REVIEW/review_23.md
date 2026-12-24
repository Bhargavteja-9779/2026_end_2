# Review 23: Clinical spectroscopist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: author of diagnostic Raman studies who reports ROC curves. State of the manuscript: before AUC was studied.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Clinical papers compare AUC, not accuracy. The paper says nothing about DeLong's test. | Critical | AUC studied in four sources with four criteria committed before any score was stored. False claims reach 41.5%. The clustered test of Obuchowski (1997) keeps 3.6 to 4.2%. | Section 3.5, Table 3 | Fixed |
| 2 | If the classifiers are trained again, the results may change quietly. | High | All 15 sets were compared with the stored ones. Not one class decision differs. | Protocol, supplement S6 | Fixed |
| 3 | An author cannot apply the clustered AUC test without programming. | High | Added to the script, with an example file and two tests against scikit-learn and the analysis code. The spreadsheet does not contain it, which the paper and README say. | `compare_models.py --auc` | Fixed |
| 4 | One of the four predictions failed (A4). | Medium | Reported as not met in Section 3.6 and Table S42. | Table S42 | Disclosed |
| 5 | Forty-two prostate cores contain both classes and cannot be drawn by class. | Medium | Noticed before any score was read; the rule was added to the protocol at that time. | Protocol | Fixed |
| 6 | The number of patients per class is ten. Real studies are often unbalanced. | Low | Stated. For fewer patients in one class the usual test cannot be expected to do better. | Section 2.8 | Disclosed |
