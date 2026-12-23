# Review 12: Statistician

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: mathematical statistician. State of the manuscript: after the extension experiments.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Virtual studies draw spectra with replacement, so one scan can appear twice. This inflates the correlation, above all for ten scans per patient. | Critical | All headline settings repeated with distinct groups and spectra. Rates fell: Raman 37 to 32%, SERS 13 to 9%, AfSIS 44 to 40%. The abstract, highlights, conclusions and graphical abstract now use the lower figures. | `results/extension_checks.json`, `results/distinct_soil.json`, Fig. 3 | Fixed |
| 2 | The advantage of the two-scale rule over the *t*-test on group means is small with five groups. | High | Said plainly in Section 3.3. The simpler test is recommended when only the mean squared error matters. | Table 2, Section 4.1 | Disclosed |
| 3 | Confidence intervals of the *t*-test on group means are too narrow for AfSIS (11.4% false claims, centred). | Medium | Reported, and a caution added to the recommendations. | Sections 3.3 and 4.1 | Fixed |
| 4 | Intervals treat tasks on the same samples as independent. | Medium | Called approximate in Section 2.8. | Section 2.8 | Disclosed |
