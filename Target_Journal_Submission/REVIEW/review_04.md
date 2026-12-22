# Review 4: Machine-learning reviewer

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: ML evaluation researcher. State of the manuscript: after round 3.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | The study compares trained models but may be read as comparing methods. | Major | Stability of the ranking over three training seeds computed. | Same winner in all three seeds for 80% of soil pairs; Section 3.5 | Fixed |
| 2 | The error-ratio test was chosen after seeing results. | Critical | Confirmatory study on three untouched properties, criteria committed before training (commit 5d287e5). | All three criteria met; the gain in detection has an interval that reaches zero, and this is stated | Fixed, with residual risk disclosed |
| 3 | Comparing one model with many inflates errors further. | Moderate | Family of seven comparisons with and without Holm. | 57% and 29% (paired t); 4% (error ratio, Holm) | Fixed |

Remaining weakness: confirmation uses the same laboratory and largely the same projects.
