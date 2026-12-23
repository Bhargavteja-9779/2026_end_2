# Review 18: Clinical spectroscopist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: clinical Raman spectroscopist. State of the manuscript: after review 17.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Patients are represented by urine only, and one classifier barely beats the majority class. | Critical | New data: 4220 Raman spectra of prostate tissue from three hospitals (accuracy 0.81 to 0.83, balanced 0.65 to 0.71). Eight classifiers, three seeds, criteria fixed first. | `protocol.md`, Table 1 | Fixed |
| 2 | Tissue cores of one patient may be on both sides of the split, because the data do not link them. | Critical | Models are trained on two hospitals and tested on the third. | `classify.py` | Fixed |
| 3 | The new data contradict the headline: only 2% false claims with distinct spectra. | Critical | Reported in the abstract, results and conclusions as a counterexample. Criteria F1 and F3 are listed as not met. | Table 3, Fig. 5c | Disclosed |
| 4 | Why does tissue differ? | High | Design effect calculated for all data. It explains the difference between collections. | Section 3.6, Fig. 6b | Fixed |
| 5 | If patients matter beyond cores, tissue results are too favourable. | High | Stated as a limitation; it cannot be tested with these data. | Section 4.3 | Disclosed |
