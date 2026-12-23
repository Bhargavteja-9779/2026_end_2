# Final audit

## Decision: READY FOR SUBMISSION
The experiments support the claims as written. This is not a prediction of acceptance; the main risks are in
`rejection_risk_report.md`. The authors must complete the items below first. The AI system that prepared this package cannot do them.

## Only the authors can do these
1. Read and check the manuscript, and confirm the responsibility statement in the AI declaration.
2. Confirm the names, affiliation and corresponding author, which were copied from the public record of the authors' earlier
   Talanta paper. Add CRediT roles. (No funding and no competing
   interests: stated by the user; both authors should confirm.)
3. Compare the manuscript with Talanta's current Guide for Authors, which could not be read automatically.
4. Confirm the quartile in JCR and the publication charge.
5. Check whether their institution requires approval for the secondary use of public, coded patient data.
6. Deposit the code and results, for example on Zenodo, and add the link.
7. Complete the bracketed confirmation and the signature in the cover letter.

## Checks made on this version
| Check | Result |
|---|---|
| Unit tests | 20 passed, including the spreadsheet against the script |
| Pipeline from a fresh copy, quick mode | Completed without errors, extension included, starting from the processed data |
| Headline numbers of the first study recomputed with separate code | Largest difference 0.24 percentage points over ten numbers |
| Headline numbers of the extension recomputed with separate code | Raman 36.7 (paper 36.8), SERS 12.9 (12.9), AfSIS 44.2 (44.2), per-patient test 4.5 and 4.7 (4.4 and 4.8), two-scale rule 3.1 (3.2), tissue 7.3 (7.1) |
| References | 29 journal DOIs match Crossref, 3 data DOIs match DataCite, 4 arXiv entries |
| Numbers in the text | Read from result files; the few design constants are typed |
| Data leakage | No shared groups between training and test; no spectrum in two groups of the extension data |
| Criteria fixed before training the extension models | First extension 4 of 6 met, second 1 of 4; all failures reported |
| Hypotheses of the first study | 2 of 5 supported; all reported |
| Fresh copy in **full** mode | Completed from the processed data. All simulations and analyses were repeated and all 45 regenerated result files are identical to the stored ones (the literature audit and the raw-data leakage audit of the first study were not repeated). Four of 60 model sets were deleted and retrained (tissue, SERS, soil, milk); their predictions are identical on this processor. The other sets were not retrained. A first attempt failed: three first-study scripts read extension files as well. This was corrected before the run reported here |

## Claims and evidence
| Claim | Evidence | Strength |
|---|---|---|
| Tests over spectra give 9 to 40% false claims in small studies with distinct spectra, but only 2% in tissue | Fig. 3, `extension_checks.json`, `distinct_soil.json` | Strong for these data; the size differs between collections |
| The design effect predicts where this happens | Fig. 6b, `design_effect.json` | Strong for classes, moderate for concentrations; exploratory. Unreliable when estimated from five groups |
| Many significant differences in complete real data are lost when groups are counted | Fig. 6a, `whole_data.json` | Strong; lost does not mean false |
| The test over groups makes fewer contradicted claims | `replication.json` | Strong in five of six collections, **not in tissue**; per claim hardly more reliable for classes |
| Grouping is the main cause | Control without grouping, Fig. 3 | Strong |
| One error rate per patient keeps false claims near 5% | Fig. 5, criterion E6 | Strong for three data sources |
| The two-scale rule controls false claims about the mean squared error and the typical ratio | Table 2, criterion E3 | Strong |
| The two-scale rule loses little sensitivity | Criterion E4 | **Not supported on the new soil data** (72% of the simpler test) |
| Patient numbers for planning | Table 4, `planning_corrected.json` | Good: 82 to 86% detection where 80% was planned |
| Few recent papers test differences between algorithms | Section 3.9 | Moderate; one reader, open-access papers only |

## Known limits of this review process
All 20 reviews were written by the same AI system that did the work. They found real faults and changed several headline numbers,
but they do not replace a reading by a statistician and an analytical chemist.
