# Review 16: Reproducibility engineer

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: software reviewer who starts from an empty folder. State of the manuscript: after review 15.*

**Verdict at this stage:** Minor revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | The pipeline runner covered only the first study. | High | Extension data, training, simulation, analysis, checks and figures added. Quick mode run from a fresh copy. | `code/run_all.py` | Fixed; the full mode was not run from a fresh copy |
| 2 | The independent recomputation mixed extension files into the first study and reported a difference of 17 points. | High | The script now selects the first study. Largest difference: 0.24 points. | `code/scripts/independent_check.py` | Fixed |
| 3 | Headline numbers of the extension had not been recomputed. | High | Recomputed without project code: Raman 36.7 against 36.8%, SERS 12.9 against 12.9%, AfSIS 44.2 against 44.2%. | `results/extension_checks.json` | Passed |
| 4 | The README example for classes used column names that do not exist. | Medium | Corrected and run. | `code/README.md` | Fixed |
