# Review 3: Simulation-design specialist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: expert in Monte Carlo studies. State of the manuscript: after round 2.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Groups are drawn with replacement, so one project can appear twice in a study. Real studies do not do this. | Major | Repeated with distinct groups. | 23.5% (paired t), 4.3% (error ratio); Table S12 | Fixed |
| 2 | The sample-level inflation for milk dates cannot come from grouping alone. | Major | Ungrouped control with the same number of samples. | Fig. 3, Table S6 | Fixed |
| 3 | The same quantity appears as 24.0% and 24.1%. | Minor | Cause explained: separate runs with new draws. | Section 2.9 | Fixed |
| 4 | Intervals treat properties measured on the same samples as independent. | Moderate | Stated as approximate. Not solved. | Section 2.9 | Disclosed |

Remaining weakness: only seven main and three confirmatory properties.
