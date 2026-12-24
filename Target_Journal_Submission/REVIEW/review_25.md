# Review 25: Diagnostic test evaluation

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: methodologist for studies of diagnostic accuracy. State of the manuscript: after the text had been shortened.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Diagnostic papers report sensitivity and specificity. The paper names their absence as a limitation although the predictions were at hand. | High | Studied in four sources, with four criteria committed first. False claims 16 to 30% in urine Raman and tissue maps; one rate per patient at most 5.4%. | Section 3.5, Table S39 | Fixed |
| 2 | The recomputation gave 28% for oesophageal sensitivity, the main program 20%. | High | The check used one of three seeds, for which the main program also gives 28%. The spread over seeds (13 to 28%, 18 patients) is now stated. | Supplement S6 | Fixed |
| 3 | Planned studies in prostate tissue detect 97%, far above the 80% planned. | High | Criterion B4 is reported as missed. Cause: four of four spectra leave no sampling error within a core. With replacement detection is 82 to 89%; this check is marked as added later. | Section 3.6, Table S39 | Disclosed |
| 4 | The analysis reuses predictions on which accuracy and AUC had already been seen. It is not independent evidence. | Medium | Said in the protocol and in the limitations. | Section 4.3 | Disclosed |
| 5 | A reader cannot test sensitivity with the tool. | Medium | Option `--only CLASS` added and tested. | `compare_models.py` | Fixed |
