# Review 14: Clinical study planner

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: biostatistician who plans diagnostic studies. State of the manuscript: after review 13.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | The patient numbers in Table 4 were checked only at low detection rates, not at the 80% they promise. | Critical | Populations with a true gain of exactly 10 or 15 points were formed and the planned studies carried out. Detection was 76% (Raman) and 70% (SERS) instead of 80% for 10 points. | `code/experiments/planning_classes.py` | Fixed: the numbers are now called lower limits in the abstract, text, table note and cover letter |
| 2 | The formula for calibration models was not checked either. | High | Compared with virtual studies: 80% predicted, 81% observed. | `results/planning_check.json` | Passed |
| 3 | Only accuracy is covered, not sensitivity or area under the curve. | Medium | Added to the limitations. | Section 4.3 | Disclosed |
