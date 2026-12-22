# Review 10: Final integrity auditor

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: research-integrity officer. State of the manuscript: after round 9.*

**Verdict at this stage:** No blocking problem found

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Are the references real? | Critical | 27 DOIs compared with Crossref by title, year, volume, page and first author. Three arXiv entries checked against arXiv. | `code/scripts/check_references.py`: 0 mismatches | Passed |
| 2 | Could a number in the text differ from the results? | Critical | The text is generated from result files. Ten headline numbers recomputed independently. | `manuscript/build/content.py` | Passed |
| 3 | Are failed hypotheses visible? | Critical | Three of five are marked 'Not supported' in Table 2. | Table 2 | Passed |
| 4 | Is AI use declared? | Critical | Declared in the manuscript and the cover letter. The authors must review the work and confirm responsibility. | End matter | Needs the authors |

Items only the authors can complete are listed in `final_audit.md`.
