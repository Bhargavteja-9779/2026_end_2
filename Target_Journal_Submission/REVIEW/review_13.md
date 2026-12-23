# Review 13: Raman and SERS specialist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: spectroscopist who works with patient samples. State of the manuscript: after review 12.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Accuracy for diabetes is near that of always choosing the larger class. | High | Stated in Section 3.1 with the 66% reference value. The models were kept as the protocol required. | Section 3.1, Table 1 | Disclosed |
| 2 | The explanation for the weak effect in SERS was a guess. | Medium | Similarity within a participant measured: median correlation 0.97 (532 nm) and 0.79 (633 nm), against 0.9999 for Raman. The role of the substrate is marked as possible only. | `results/leakage_audit_extension.json`, Section 4 | Fixed |
| 3 | The two laser wavelengths are not independent evidence. | Medium | Stated in the limitations. | Section 4.3 | Disclosed |
| 4 | Could the same spectrum occur under two patients? | High | Checked for all new collections: none does. | Table on similarity between groups, Supplement | Passed |
