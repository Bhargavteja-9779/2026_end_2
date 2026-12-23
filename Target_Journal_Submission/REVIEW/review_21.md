# Review 21: Raman imaging specialist

*Internal adversarial review, written by the same AI system that did the work. It is not an independent human review.
Reviewer role: user of Raman mapping in tissue diagnostics. State of the manuscript: after the third extension had been analysed.*

**Verdict at this stage:** Major revision

| # | Problem found | Severity | What was done | Evidence | Status |
|---|---|---|---|---|---|
| 1 | Dense maps, the commonest clinical use of Raman, were missing, although the paper gives advice for them. | High | Maps of 50 patients from three centres were added, with five criteria committed before training. All were met. | Section 3.7, Fig. 7, Table 3 | Fixed |
| 2 | Prostate tissue suggests that tissue is harmless. A reader could conclude that a weak correlation permits counting. | Critical | This reading was wrong and is now excluded. The correlation in the maps is lower than in prostate tissue, but with 50 spectra per patient false claims reach 24%, with 100 they reach 36%. | Sections 3.7, 4 and 5 | Fixed |
| 3 | Laboratories often measure a sample at several centres and count the repeats. | Medium | Tested. Counting three centres of a patient as independent gives 12% false claims. | Section 3.7, criterion G4 | Fixed |
| 4 | The first reading of the data file assumed one line per spectrum. The file holds one line per wavenumber. | Critical | The reader stopped with an error, so nothing was computed from wrong data. It was rewritten; the mean spectrum shows the known tissue bands near 1002, 1448 and 1666 cm-1. | `src/extra_data.py` | Fixed |
| 5 | One selected spectrum was blank and had been kept at first. | Low | Removed; training was started again from zero before any result was read. | Protocol | Fixed |
| 6 | The classifiers are only slightly better than always choosing the larger class. | Medium | Stated in Section 3.1. The behaviour of the tests, not the diagnosis, is studied. Better models could show other correlations. | Section 3.1 | Disclosed |
