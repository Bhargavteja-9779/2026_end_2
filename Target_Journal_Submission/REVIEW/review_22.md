# Review 22: Sceptical statistician, second reading

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: statistician looking for circular arguments and favourable choices. State of the manuscript: after review 21.*

**Verdict at this stage:** Minor revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Eq. (4) is tested with a correlation computed from the same patients from whom the studies are drawn. That tests the formula, not a forecast. | High | Stated in Sections 3.7 and 4.3. The estimate inside each study is reported too: it is misleadingly low in 6% of studies with 20 patients. | `dense_maps.json` | Fixed |
| 2 | The target range of G5 (75 to 90%) is wider than that of F4 (75 to 85%), which had been missed. | High | True. The reason is now given in Section 3.5 and in the protocol. By the older range G5 (84.1%) would also be met. | Section 3.5 | Fixed |
| 3 | The excess could come from the program and not from the grouping. | High | A second program without the project code gives 23.9% (24.1%) and 5.1% (5.1%). With scrambled patient labels the McNemar test makes 4.0%. | `dense_maps_check.json`, supplement S6 | Fixed |
| 4 | The two programs differ for centres counted as patients (11.8% and 16.0%). | Medium | Explained: the first uses 17 spectra per centre, the second all of them and a centred null. Both figures are reported. | Supplement S6 | Fixed |
| 5 | Virtual studies of the maps draw patients with replacement; those for urine and SERS in the abstract do not. | Medium | Stated in Section 2.8. Drawing with replacement imitates sampling from a large population and is needed for the balanced population; spectra of a patient are always distinct. The figures are therefore not strictly comparable between collections. | Section 2.8 | Disclosed |
| 6 | Is there no explanation in the chemistry of the samples? | Medium | Examined for soil. Concentration and spectral distance explain about 3% of the difference between two models at the median. The negative result is reported. | Section 3.8, supplement S6 | Fixed |
| 7 | Ten of fifteen criteria sounds better than five of ten because the last five were easier to foresee. | Medium | Table 3 lists every criterion in order and the text gives the results by extension. The last five were derived from what had been learned, as the text says. | Sections 2.6 and 3.5 | Disclosed |
| 8 | No own measurement, one AI system as author of all reviews. | High | Cannot be changed by further analysis. Stated in the limitations, the risk report and the audit. | Section 4.3 | Open |
