# Final audit

## Decision: READY FOR SUBMISSION
No further experiment is needed to support the claims as written. This is not a prediction of acceptance. The authors must
complete the items below first; none of them can be done by the AI system that prepared this package.

## Only the authors can do these
1. Read and check the manuscript, and confirm the responsibility statement in the AI declaration.
2. Add names, affiliations, corresponding author, CRediT roles, funding and competing interests.
3. Compare the manuscript with Talanta's current Guide for Authors, which could not be read automatically.
4. Confirm the quartile in JCR and the publication charge.
5. Deposit the code and results, for example on Zenodo, and add the link.
6. Complete the bracketed confirmation and the signature in the cover letter.

## Checks made
| Check | Result |
|---|---|
| Unit tests | 14 passed |
| Fresh clone, data rebuilt from source, whole pipeline in quick mode | Completed without errors; processed data bit-identical |
| Headline numbers recomputed with separate code and new random draws | Largest difference 0.24 percentage points over ten numbers |
| References | 27 DOIs match Crossref; 3 arXiv entries checked on arXiv |
| Numbers in the text | Generated from result files; reviewed page by page in the PDF |
| Data leakage | No shared projects between training and test; 2 of 20,716 sites occur in two projects |
| Hypotheses fixed before training | 2 supported, 3 not supported; all reported in Table 2 |
| Confirmatory criteria | 3 of 3 met; the interval for the detection gain reaches zero, and this is stated |
| Fresh copy in **full** mode | **Not done.** The full study ran in stages; only quick mode ran from a fresh copy |

## Claims and evidence
| Claim | Evidence | Strength |
|---|---|---|
| Sample-level tests make 24 to 42% false claims with 5 groups of 20 | Table 2, Fig. 4 | Strong for these data |
| Most of the excess is due to grouping | Ungrouped control, Fig. 3 | Strong; control added after the main results |
| A test on error ratios stays near 5% for its own question | Table 3, Tables S8 and S11 | Strong; confirmed on three properties |
| It detects more differences than group means | Table 3 | Moderate; partly because it asks another question |
| More groups are worth more than more samples | Fig. 6 | Strong |
| The moderated test should not be used | Table 2, Fig. 5 | Strong; negative result |

## Known limits of this review process
The ten reviews were written by the same AI system that did the work. They found real faults, and one changed the main
recommendation, but they do not replace a reading by a statistician and an analytical chemist.

Risks are listed in `rejection_risk_report.md`.
