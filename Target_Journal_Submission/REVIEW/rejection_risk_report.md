# Rejection-risk report

Severity is a judgement, not a calculated probability. No risk is zero and acceptance is not guaranteed.

| # | Risk | Evidence | Severity | Mitigation | Fixed? |
|---|---|---|---|---|---|
| 1 | **Novelty.** Testing over groups, the clustered McNemar test and the principle of the two-scale rule are known. | Durkalski 2003; Berger 1982; Cameron and Miller 2015; Miller 2024; Hong 2026 | High | No claim to these ideas. New are the measurement for Raman, SERS and infrared data, the finding that the design effect predicts when counting spectra fails (now confirmed by a preset test on 50 further patients), the loss of claims in complete real data, and the planning figures. | Reduced, not removed |
| 2 | **Methodology.** The two-scale rule gains little over a simple *t*-test with five groups. Seven of 23 preset criteria were missed. | Tables 2 and S42 | Medium | The simple test is now the default and the rule an option. The count is in the abstract and every miss is named in Section 3.6; three of them reflect a weaker effect than expected. | Mostly |
| 3 | **Dataset.** Public data only. Clinical data are urine and two tissues. | Table 1 | Medium | Prostate tissue from three hospitals and dense tissue maps from three centres added. Serum is still missing. | Mostly |
| 4 | **Statistical.** Results rested on virtual studies with a constructed null; planned patient numbers were too low. | Reviews 12, 14, 19 | Low to medium | Complete real data and a replication study added; planning corrected (82 to 86% detection). | Yes |
| 5 | **Reproducibility.** Large source files (one of 8.4 GB); neural networks can vary slightly by processor. A full run from a fresh copy first failed and was then corrected. | README | Low | Full run from a fresh copy gives identical result files, unit tests, independent recomputation, stored predictions. | Mostly |
| 6 | **Baseline.** PLS regression often reached the limit of 60 components in the first study. | Table S3 | Low | Cost measured; behaviour of the tests unchanged with narrower ranges. | Disclosed |
| 7 | **Generalisation.** The effect differs strongly: large in urine Raman and soil, moderate in SERS, absent in sparse and large in dense tissue data. | Figs. 3, 5 and 6 | Medium | The design effect explains the differences; no general figure is claimed. | Mostly |
| 8 | **Writing.** Several ways of creating "no true difference" may confuse readers. | Section 2.4 | Medium | Reduced to four named cases; the main text was cut from about 6900 to 5550 words, and one figure, one table and method details moved to the Supplement. | Yes |
| 9 | **Formatting.** The Guide for Authors could not be read automatically. | 403 response | Medium | Elsevier-style structure, highlights and graphical abstract prepared. | **Authors must check** |
| 10 | **Citations.** | 33 journal DOIs match Crossref, 4 data DOIs match DataCite, 4 arXiv entries | Low | Automated check included. | Yes |
| 11 | **Scope.** An editor may see statistics rather than analytical chemistry. | The publisher's scope text asks for improvement over existing methods and shown applicability; it does not name chemometrics | Medium to high | The cover letter answers these points and suggests a section. A band-resolved analysis of repeated spectra links the statistics to the measurement. Clinical Raman and SERS data, an audit of analytical papers, and a planning table for analysts. | Reduced, not removed |
| 12 | **Journal-specific reviewers.** They may expect a new measurement, material or sensor. | No laboratory work | High | None possible without new experiments by the authors. | **No** |
| 13 | **Integrity and compliance.** Extensive AI use, including the audit coding; a related paper by the same authors shares public data. | End matter; cover letter | Medium | Declared. The authors must check the work and take responsibility. | **Needs the authors** |
| 14 | **Metric.** Only accuracy was compared, whereas clinical papers report the AUC, sensitivity and specificity. | Reviews 23, 25 | Low | All three added with preset criteria; tests included in the script. | Yes |

**Most likely reasons for rejection:** no new measurement (12), limited novelty (1), and scope (11).

**What the authors could still do to lower the risk:** measure a small set of their own (for example 20 or more specimens with
repeated spectra) and apply the tests to it, and have a second person code a part of the audit.
