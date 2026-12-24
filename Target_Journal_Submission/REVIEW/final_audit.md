# Final audit

## Decision: READY FOR SUBMISSION
The experiments support the claims as written. This is not a prediction of acceptance; the main risks are in
`rejection_risk_report.md`. The authors must complete the items below first. The AI system that prepared this package cannot do them.

## Only the authors can do these
1. Read and check the manuscript, and confirm the responsibility statement in the AI declaration.
2. Confirm the names, affiliation and corresponding author, which were copied from the public record of the authors' earlier
   Talanta paper. Check the CRediT roles: at the user's request both authors have equal roles; the list was shortened to four roles (conceptualization, methodology, validation, review and editing). The AI system chose them, and both authors must confirm that each is true. (No funding and no competing
   interests: stated by the user; both authors should confirm.)
3. Compare the manuscript with Talanta's current Guide for Authors, which could not be read automatically.
4. Confirm the quartile in JCR and the publication charge.
5. Check whether their institution requires approval for the secondary use of public, coded patient data.
6. Deposit the code and results, for example on Zenodo, and add the link.
7. Complete the bracketed confirmation and the signature in the cover letter.

## Checks made on this version
| Check | Result |
|---|---|
| Unit tests | 23 passed, including the spreadsheet against the script |
| Pipeline from a fresh copy, quick mode | Completed without errors, extension included, starting from the processed data |
| Headline numbers of the first study recomputed with separate code | Largest difference 0.24 percentage points over ten numbers |
| Headline numbers of the extension recomputed with separate code | Raman 36.7 (paper 36.8), SERS 12.9 (12.9), AfSIS 44.2 (44.2), per-patient test 4.5 and 4.7 (4.4 and 4.8), two-scale rule 3.1 (3.2), prostate tissue 7.3 (7.1), tissue maps 23.9 (24.1) and 5.1 (5.1); AUC with DeLong's test: urine Raman 40.9 (41.5), SERS 21.7 (21.8, both lasers), prostate 7.3 (8.3), maps 32.8 (32.6); sensitivity and specificity, first seed: urine Raman 28.1 and 30.6 (27.6 and 30.5), maps 28.2 and 16.7 (28.1 and 16.8) |
| Classifiers trained again | All 15 sets (five data sets, three seeds): identical class decisions |
| References | 33 journal DOIs match Crossref, 4 data DOIs match DataCite, 4 arXiv entries |
| Numbers in the text | Read from result files; the few design constants are typed |
| Data leakage | No shared groups between training and test; no spectrum in two groups of the extension data |
| Criteria fixed before training the extension models | First extension 4 of 6 met, second 1 of 4, third 5 of 5, AUC 3 of 4, sensitivity and specificity 3 of 4; all failures reported |
| Hypotheses of the first study | 2 of 5 supported; all reported |
| Fresh copy in **full** mode | Completed from the processed data. All simulations and analyses were repeated and all 45 regenerated result files are identical to the stored ones (the literature audit and the raw-data leakage audit of the first study were not repeated). Four of 60 model sets were deleted and retrained (tissue, SERS, soil, milk); their predictions are identical on this processor. The other sets were not retrained. A first attempt failed: three first-study scripts read extension files as well. This was corrected before the run reported here |
| Third extension from a fresh copy | Quick mode of the whole pipeline completed. One of the three new model sets was deleted and retrained: identical predictions. The seven new result files were deleted and computed again: all identical. The full mode was not repeated for the older parts, which did not change |
| AUC and spectral analyses from a fresh copy | The six result files were deleted and computed again: all identical. Quick mode of the pipeline also completed without errors, but it does not include these two analyses; they were run as separate commands. The full mode, which does include them, was not run again |
| Sensitivity and specificity from a fresh copy | The three result files were deleted and computed again: all identical |

## Claims and evidence
| Claim | Evidence | Strength |
|---|---|---|
| Tests over spectra give 9 to 40% false claims in small studies with distinct spectra, but only 2% in prostate tissue with four spectra per core | Fig. 3, `extension_checks.json`, `distinct_soil.json` | Strong for these data; the size differs between collections |
| The design effect predicts where this happens | Fig. 5b, Fig. 6a, `design_effect.json`, `dense_maps.json`, `auc.json` | Strong for classes, confirmed by two preset tests (criteria G1 and A2); moderate for concentrations and exploratory there. Unreliable when estimated from five groups |
| Many significant differences in complete real data are lost when groups are counted | Fig. 5a, `whole_data.json` | Strong; lost does not mean false |
| The test over groups makes fewer contradicted claims | `replication.json` | Strong in five of six collections, **not in prostate tissue**; not studied for the tissue maps; per claim hardly more reliable for classes |
| Grouping is the main cause | Control without grouping, Fig. 3 | Strong |
| One error rate per patient keeps false claims near 5% | Figs. 4 and 6, criteria E6, F2 and G3 | Strong for four data sources |
| The two-scale rule controls false claims about the mean squared error and the typical ratio | Table 2, criterion E3 | Strong |
| The two-scale rule loses little sensitivity | Criterion E4 | **Not supported on the new soil data** (72% of the simpler test) |
| Patient numbers for planning | Table 4, `planning_corrected.json` | Good: 82 to 86% detection for four collections where 80% was planned |
| Measuring a patient at several centres does not replace further patients | Criterion G4, Fig. 6b | Strong for this data set |
| DeLong's test over spectra gives 8 to 42% false claims; the clustered test about 4% | Table 3, criteria A1 to A3 | Strong for these data |
| The McNemar test over spectra gives false claims for sensitivity and specificity (16 to 30% in urine Raman and tissue maps) | Table S39, criteria B1 to B3 | Good; only 18 patients with neoplasia, three seeds differ (13 to 28%) |
| The correlation of the spectra is usually an upper limit | Fig. 7 | Moderate: exploratory, ten partly related data sets |
| Few recent papers test differences between algorithms | Section 3.12 | Moderate; one reader, open-access papers only |

## Known limits of this review process
All 25 reviews were written by the same AI system that did the work. They found real faults and changed several headline numbers,
but they do not replace a reading by a statistician and an analytical chemist.
