# Rejection-risk report

Severity is a judgement, not a calculated probability. No risk is zero and acceptance is not guaranteed.

| # | Risk | Evidence | Severity | Mitigation | Fixed? |
|---|---|---|---|---|---|
| 1 | **Novelty.** Testing over groups is known in statistics, ecology and language-model evaluation. | Miller 2024; Hong 2026; Hedges 2007; Cameron and Miller 2015 | High | No claim to the idea. The claim is the measurement against a known truth, the separation of causes, and the choice of scale. | Reduced, not removed |
| 2 | **Methodology.** The recommended test was found after the main results. | Protocol items 10 and "Confirmatory study" | Medium | Criteria committed before training on three new properties; all met. | Reduced |
| 3 | **Dataset.** Public data only; soil from one laboratory; vis-NIR soil and milk have 39 and 23 groups. | Table 1 | Medium | Stated as limitations. | No |
| 4 | **Statistical.** The error-ratio test reports a difference in 6% (5 groups) to 13% (20 groups) of studies when mean squared errors are equal. | Table 3, Table S13 | Medium | Shown in the abstract and the table; the reader is told to choose the question first. | Disclosed; inherent to the test |
| 5 | **Reproducibility.** Raw soil file is 992 MB; neural networks can vary slightly by CPU. | README | Low | Fresh-copy run, unit tests, independent recomputation, stored predictions. | Mostly |
| 6 | **Baseline.** PLS often reached the limit of 60 components. | Table S3 | Low | Cost measured (at most 7.5% RMSEP); test behaviour unchanged with narrower ranges. | Disclosed |
| 7 | **Generalisation.** Two materials, vibrational spectra only. | Section 4.3 | Medium | Stated. Claims limited to these data. | No |
| 8 | **Writing.** Three null hypotheses may confuse readers. | Section 2.4, 2.8 | Low | Null 1 used for main figures; one name per test. | Mostly |
| 9 | **Formatting.** The Guide for Authors could not be read automatically. | 403 response | Medium | Elsevier-style structure, highlights and graphical abstract prepared. | **Authors must check** |
| 10 | **Citations.** | 27 DOIs match Crossref; 3 are arXiv preprints | Low | Automated check included. | Yes |
| 11 | **Scope.** An editor may see statistics rather than analytical chemistry. | Scope page does not name chemometrics | High | Examples, planning table and advice are written for analysts; related work in the same journal is cited. | Reduced, not removed |
| 12 | **Journal-specific reviewers.** They may expect a new measurement or a new method. The planned new method failed. | Table 2 | High | The failure is reported openly, and a simpler tested alternative is offered. | Reduced |
| 13 | **Integrity and compliance.** Extensive AI use; a related paper by the same authors shares public data. | End matter; cover letter | Medium | Both declared. The authors must check the work themselves and take responsibility. | **Needs the authors** |

**Most likely reasons for rejection:** limited novelty (1), scope (11) and the lack of a new method or measurement (12).
