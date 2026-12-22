# Review 6: Practising analytical chemist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: laboratory scientist who validates methods. State of the manuscript: after round 5.*

**Verdict at this stage:** Minor revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | How many batches do I need? | Major | Planning table added: detection rate by true RMSEP ratio and number of groups. | Table 4 | Fixed |
| 2 | Which grouping do I use when there are two, such as cow and day? | Major | Wrong grouping tested. | 6.8% instead of 4.8%; Section 3.4 | Fixed |
| 3 | I cannot apply this without code. | Moderate | Command-line script with example data and a unit test. | `code/compare_models.py`, `code/example/example.csv` | Fixed |
| 4 | No worked example. | Moderate | One added, chosen by rule. Its interval happens to miss the true value, and this is reported. | Section S4 | Fixed |

Remaining weakness: no new laboratory measurement.
