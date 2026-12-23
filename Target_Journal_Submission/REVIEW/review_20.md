# Review 20: Practising analyst and handling editor

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: analyst who will use the method, and editor. State of the manuscript: after review 19.*

**Verdict at this stage:** Minor revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Planned patient numbers reach only 70 to 76% detection. | High | The spread is now measured where the gain exists. Detection 82% (urine Raman), 83% (SERS) and 86% (tissue, not used to find the correction). F4 asked for at most 85% and is listed as not met. | Table 4, Table S28 | Fixed |
| 2 | "Needs only a spreadsheet", but none is provided. | High | Spreadsheet with both tests and the planning rule. Its results match the script to six digits in an automatic test. | `Model_comparison_tool.xlsx`, `test_workbook.py` | Fixed |
| 3 | The two-scale rule looks like the main advice although it gains little with few groups. | High | The simple *t*-test on one value per group is now the default; the rule is a stricter option. | Section 4.1, abstract | Fixed |
| 4 | Two supplement sections were both numbered S9, and two result sections 3.7. | Low | Renumbered. | Supplement, Section 3 | Fixed |
| 5 | "Counting spectra did no harm" in tissue is true for the McNemar test; the paired *t*-test still made 7% false claims. | Medium | Text names the test; the conclusion says "little or no harm". | Sections 3.2 and 5 | Fixed |
| 6 | No own measurement. | High | Stated in the limitations and the risk report. Only the authors can change this. | Section 4.3 | Open |
| 7 | A full run from a fresh copy stopped with an error: three first-study scripts also read the extension's prediction files. | Critical | Corrected; the run was repeated after deleting all old results. All 45 regenerated result files are identical, so no published number changes. | `final_audit.md` | Fixed |
