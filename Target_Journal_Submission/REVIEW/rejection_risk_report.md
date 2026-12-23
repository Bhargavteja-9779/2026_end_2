# Rejection-risk report

Severity is a judgement, not a calculated probability. No risk is zero and acceptance is not guaranteed.

| # | Risk | Evidence | Severity | Mitigation | Fixed? |
|---|---|---|---|---|---|
| 1 | **Novelty.** Testing over groups, the clustered McNemar test and the principle of the two-scale rule are known. | Durkalski 2003; Berger 1982; Cameron and Miller 2015; Miller 2024; Hong 2026 | High | No claim to these ideas. The claim is the measurement for Raman, SERS and infrared data against a known truth, the test of the remedies on new collections, and the planning figures. | Reduced, not removed |
| 2 | **Methodology.** The two-scale rule gains little over a simple *t*-test on group means with five groups, and detects less. Criterion E4 was missed. | Tables 2 and 3 | High | Reported in the abstract and text. The simpler test is recommended where it is enough. | Disclosed |
| 3 | **Dataset.** Public data only. The clinical data are urine only, with accuracy of 0.64 to 0.74. | Table 1 | High | Stated as limitations. | No |
| 4 | **Statistical.** Drawing with replacement inflates the effect. Planned patient numbers reach 70 to 76% detection instead of 80%. | Reviews 12 and 14 | Medium | Lower figures used in the abstract; patient numbers called lower limits. | Mostly |
| 5 | **Reproducibility.** Large source files; neural networks can vary slightly by processor. The full mode was not run from a fresh copy. | README | Low | Quick mode from a fresh copy, unit tests, independent recomputation, stored predictions. | Mostly |
| 6 | **Baseline.** PLS regression often reached the limit of 60 components in the first study. | Table S3 | Low | Cost measured; behaviour of the tests unchanged with narrower ranges. | Disclosed |
| 7 | **Generalisation.** Two materials and one body fluid. The effect in SERS was much smaller than in Raman. | Fig. 3 | Medium | Results given for each collection; no general figure is claimed. | Partly |
| 8 | **Writing.** Several ways of creating "no true difference" may confuse readers. | Section 2.4 | Medium | Reduced to four named cases; the rest is in the Supplement. | Mostly |
| 9 | **Formatting.** The Guide for Authors could not be read automatically. | 403 response | Medium | Elsevier-style structure, highlights and graphical abstract prepared. | **Authors must check** |
| 10 | **Citations.** | 27 journal DOIs match Crossref, 2 data DOIs match DataCite, 4 arXiv entries | Low | Automated check included. | Yes |
| 11 | **Scope.** An editor may see statistics rather than analytical chemistry. | The scope page does not name chemometrics | Medium to high | Clinical Raman and SERS data, an audit of analytical papers, and a planning table for analysts. | Reduced, not removed |
| 12 | **Journal-specific reviewers.** They may expect a new measurement, material or sensor. | No laboratory work | High | None possible without new experiments by the authors. | **No** |
| 13 | **Integrity and compliance.** Extensive AI use, including the audit coding; a related paper by the same authors shares public data. | End matter; cover letter | Medium | Declared. The authors must check the work and take responsibility. | **Needs the authors** |

**Most likely reasons for rejection:** no new measurement (12), limited novelty (1), and the modest gain from the two-scale rule (2).

**What the authors could still do to lower the risk:** measure a small set of their own (for example 20 or more specimens with
repeated spectra) and apply the tests to it, and have a second person code a part of the audit.
