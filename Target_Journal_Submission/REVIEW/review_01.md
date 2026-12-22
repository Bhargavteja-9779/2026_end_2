# Review 1: Chemometrics methodologist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: chemometrician who uses these tests. State of the manuscript: first full draft.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | The comparison omits two-way ANOVA on absolute errors, the procedure recommended by Cederkvist et al. (2005). | Major | Shown to be identical to a paired t-test on absolute errors for two models; proved in a unit test and evaluated. | 14.5% false claims at K = 5, m = 10; `test_equivalences_stated_in_the_paper`; Section 3.4 | Fixed |
| 2 | The Pitman-Morgan result could read as an attack on Fearn's tutorial, which does warn about outliers. | Moderate | Tutorial re-read; warning now credited; error kurtosis computed. | Median excess kurtosis in `results/seed_ranking.json`; Section 3.2 | Fixed |
| 3 | PLS often chose the largest allowed number of components, so the baseline may be handicapped. | Major | First fits had already been discarded and ranges widened. Remaining ceiling cost measured up to 120 components. | Table S3; at most 7.5% RMSEP, median 1.5%; narrow against wide ranges 24.2% and 24.1% | Fixed and disclosed |

Remaining weakness: models are standard, not optimised for each property.
