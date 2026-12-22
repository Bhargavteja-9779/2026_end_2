# Review 2: Mathematical statistician

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: statistician working on clustered data. State of the manuscript: after round 1.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | No cluster-robust or mixed-model test, although these are the standard tools. | Major | Both added for unequal group sizes. Equivalence with the group t-test for equal sizes proved in a unit test. | Table S12: 9.3% cluster-robust, 5.2% rising to 8.4% mixed model | Fixed |
| 2 | Null 2 creates between-group variance of its own. | Major | Null 3 and an equal-error null added. Main figures use null 1. | 20.4% (null 3); 20 to 33% (equal errors) | Fixed |
| 3 | The inflation formula appears without its source. | Minor | Hedges (2007) added and checked in Crossref. | Reference list | Fixed |

Remaining weakness: the t-test on group means has no proof of validity here, only measured error rates.
