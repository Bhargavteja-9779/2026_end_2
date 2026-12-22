# Review 7: Reproducibility reviewer

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: artifact evaluator. State of the manuscript: after round 6.*

**Verdict at this stage:** Minor revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Several late analyses were not part of `run_all.py`, and one result file had no script. | Major | All added; `narrow_grids.py` written. | `code/run_all.py` | Fixed |
| 2 | Do results depend on a bug in the shared code? | Critical | Headline numbers recomputed with separate code and new draws. | `code/scripts/independent_check.py`: largest difference 0.24 points over ten numbers | Passed |
| 3 | Does it run from a fresh copy? | Major | Fresh clone, data rebuilt from source files, quick mode run end to end. | Processed files bit-identical; outcome in `final_audit.md` | See final audit |
| 4 | The protocol promised a sample-weighted true difference that was never computed. | Moderate | Computed and reported; the delay is logged. | Better model changes in 3.0% of comparisons; protocol item 13 | Fixed |

Remaining weakness: the narrow-range simulations are not in the repository because of their size; only their summary is.
