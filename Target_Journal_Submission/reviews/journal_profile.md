# Journal profile: Talanta (ISSN 0039-9140, Elsevier)

Prepared 24 December 2026 for an AI-assisted internal review. It is not a document of the journal, and nothing here is a real reviewer's comment.

**Access codes.** FT = full text read by keyword and section (published version or accepted manuscript in a repository, or preprint where stated).
AB = abstract only. "Not stated" means not found in the text that was read; it can be in a supplement.

## 1. Guidelines, scope and criteria

| Topic | What was found | Source and reliability |
|---|---|---|
| Criteria | "the fundamental nature of the study, scientific novelty, substantial improvement or advantage over existing analytical techniques or methods, and demonstrated analytical applicability" | [Publisher's journal page](https://shop.elsevier.com/journals/talanta/0039-9140), read directly |
| Article types | Original research papers, short communications, critical reviews | same |
| Section | "Molecular spectrometric methods (bioanalytical applications)" exists. Biological samples must go to a bioanalytical section. "Methods not included in the above sections" also exists. Chemometrics is not named. | same |
| Chemometrics | Standard chemometrics used for optimisation is not novel; use to solve a problem or analyse data may be appropriate. Validation studies of routine methods are not necessarily novel. | [Guide for Authors](https://www.sciencedirect.com/journal/talanta/publish/guide-for-authors), **seen only through search-engine excerpts** (the page returns error 403 to automated access) |
| Novelty statement | One or two sentences, at most 100 words, on what is new against earlier work, including the authors' own | Guide, search excerpt; check before submission |
| Abstract | At most 250 words; purpose, basic procedures, main findings | Guide, search excerpt |
| Highlights | Separate editable file, 3-5 points, at most 85 characters each | Guide, search excerpt |
| Graphical abstract | Required at submission as a separate file; the publisher says general-purpose generative image tools should not be used for it | Guide, search excerpt; [Elsevier AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals), read directly |
| Research data | Deposit in a repository or state why not | Guide, search excerpt |
| AI use | Separate section "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process": tool, purpose, extent of oversight. AI used in the research itself (analysis, **writing code**) must also be described in the Methods with name, version and developer. Plots are allowed when derived reproducibly from data, with the tool named in the Methods. | Elsevier AI policy, read directly |
| Peer review | Single-anonymised, at least two reviewers | [Third-party guide](https://manusights.com/blog/talanta-submission-guide), not official |
| Published review reports | **None found.** Two searches gave no evidence that Talanta publishes reports, so none were read. | - |
| Length limit | No official word limit found. | - |

The third-party guide names incremental methods, weak validation and missing analytical framing as the usual reasons for rejection at the desk. It sells services; treat it as opinion.

## 2. Comparable papers (all published in Talanta, 2024-2026)

Figures and tables are counts of distinct numbers in the extracted main text.

| # | Paper | Read | Data | Models or methods compared | Validation and statistics | Figures / tables |
|---|---|---|---|---|---|---|
| 1 | [Measurement errors in miniaturised NIR spectrometers: sweet and bitter almonds](https://doi.org/10.1016/j.talanta.2024.126271) | FT | 150 almonds, 3 handheld devices, 3 repositioning replicates | PLS-DA with several pre-treatments | Error covariance from replicates; 2/3 calibration, 1/3 test, repeated 5-fold cross-validation | 6 / 1 |
| 2 | [Adulteration in ground beef by NIR hyperspectral imaging](https://doi.org/10.1016/j.talanta.2024.126199) | FT | 160 samples | SIMCA, neural network, variable selection by GA and iPLS, a method without a model | 121 calibration, 39 validation, 5-fold; no significance test between models found | 6 / 2 |
| 3 | [Age of bloodstains by NIR and UV-Vis: a critical comparison](https://doi.org/10.1016/j.talanta.2024.126444) | FT | 27 stains from 5 subjects, 972 spectra | PLS, 92 models, data fusion | Triplicates averaged; whole stains left out; separate session as test set; permutation test | 6 / 2 |
| 4 | [Criteria for automatic identification of microplastics by micro-Raman across instruments](https://doi.org/10.1016/j.talanta.2025.128834) | FT | Several instruments and laboratories | Matching algorithms | Error rates by bootstrap: 95% true positives, below 5% false positives; data in Zenodo | 2 / 3 |
| 5 | [SERS on analyte-enriched blood for sepsis](https://doi.org/10.1016/j.talanta.2025.129332) | FT ([preprint](https://doi.org/10.21203/rs.3.rs-7431074/v1)) | 653 blood cultures, 20 spectra each; 70 further cultures | Own network against four others | 5-fold, no culture in both parts; some patients gave several cultures; ablation study; external set | 5 / 3 |
| 6 | [ATR-FTIR and explainable AI for critically ill COVID-19 patients](https://doi.org/10.1016/j.talanta.2024.126652) | FT | Serum of three patient groups | Random forest, XGBoost, SVM, decision tree and SHAP | 80/20 split; "patient-based" and wavenumber-based results; t tests on band ratios | 5 / 1 |
| 7 | [Mid-infrared machine learning on lipid mixtures for respiratory distress](https://doi.org/10.1016/j.talanta.2024.126062) | FT ([accepted manuscript](https://discovery.ucl.ac.uk/id/eprint/10195388/)) | 118 mixtures, 9 spectra each | PLS regression | Split by sample; jackknife+ and bootstrap prediction intervals with coverage checked | 7 / 3 |
| 8 | [Vibrational spectroscopy and machine learning on TLR4 agonists](https://doi.org/10.1016/j.talanta.2024.126104) | FT | Cells, at least 3 independent repeats | PLS-DA, neural network | Folds made at sample level because of several spectra per sample; repeated 5-fold; mixed MANOVA, Holm correction | 7 / 0 |
| 9 | [Morphine and breast cancer cells by Raman and machine learning](https://doi.org/10.1016/j.talanta.2024.125827) | FT | Cell line, several treatments | SVM with several kernels | Test set accuracy about 95%; ANOVA | 6 / 1 |
| 10 | [Digestion treatments and microplastics by NIR](https://doi.org/10.1016/j.talanta.2026.130621) | FT | 1248 particles, 2 replicates | PLS-DA | 67/33 split, external set, Tukey test | 9 / 10 |
| 11 | [Amino acids and amines in Casin cheese by VIS-NIR](https://doi.org/10.1016/j.talanta.2026.130731) | FT | Cheeses of several makers; 18 external samples | Modified PLS regression | 6 spectra averaged per sample; external set; paired t test against the reference method | 2 / 3 |
| 12 | [NIR microscopy of diabetic nephropathy in mice](https://doi.org/10.1016/j.talanta.2024.126930) | FT | 31 mice | CatBoost | 7-fold and leave-one-out; group tests; authors state that no separate test set was possible | 4 / 1 |
| 13 | [To SIMCA or not to SIMCA](https://doi.org/10.1016/j.talanta.2026.131139) | AB | One benchmark set, one own set | Soft PLS-DA and four SIMCA variants | Sensitivity and specificity; pixel and image level given separately | - |
| 14 | [Cottonseed germination by NIR](https://doi.org/10.1016/j.talanta.2025.129017) | AB | 400 seeds, 3 instruments | PLS-DA with filters | Accuracies per instrument | - |
| 15 | [Endometrial cancer by serum fluorescence](https://doi.org/10.1016/j.talanta.2024.127083) | AB | Patient serum | RF, LR, SVM, SGD, PLS-DA | AUC, sensitivity, specificity | - |
| 16 | [Toxic cyanobacteria by Raman and 1D-CNN](https://doi.org/10.1016/j.talanta.2025.127845) | AB | 4 species | Multichannel against single-channel network | 86% against 74%; no test in the abstract | - |
| 17 | [Spectral imaging of biofilms](https://doi.org/10.1016/j.talanta.2026.130376) | AB | 5 species, 3 surfaces, 4 techniques | PCA, classification, fusion | Authors stress variability between test sets and careful sample selection | - |
| 18 | [Hyperspectral imaging and FTIR for microplastics in the Po river](https://doi.org/10.1016/j.talanta.2026.129361) | AB | 11,828 particles, 12 months | Two techniques | Particle-by-particle agreement above 99%; analysis time | - |
| 19 | [Urinary volatiles for bladder cancer](https://doi.org/10.1016/j.talanta.2025.128749) | AB | 87 patients, 90 controls | RF, SVM, PLS-DA, XGBoost, k-NN | Cross-validation and validation set; AUC | - |
| 20 | [Two-stage deep learning for gases in breath](https://doi.org/10.1016/j.talanta.2026.131064) | AB | Calibrated mixtures and human breath | Two-stage against end-to-end | Validated on mixtures; authors say accuracy in real breath is still to be validated | - |

Related work by the same authors, not counted: [group-conformal prediction intervals for NIR](https://doi.org/10.1016/j.talanta.2026.130941) (AB): 146,873 public spectra, public data only, no own measurements. It shows that Talanta has accepted a study on public data alone.
In addition, the project holds a keyword study of 200 Talanta abstracts of 2025-2026 (`journal_selection/benchmark_talanta.md`): 10% mention external validation, 1 of 200 mentions a significance test.

## 3. What is typical

- **Contribution**: one analytical problem, one technique or a comparison of two to four, solved for named samples. Nearly all papers have own measurements. Pure method papers exist (1, 3, 4, 13), and each stays close to a concrete analytical use.
- **Data**: usually one own data set, about 30 to 1,000 samples; two in 13.
- **Baselines**: two to five models; often one main model with several pre-treatments.
- **Statistics**: accuracy, sensitivity, specificity, RMSEP, AUC. Differences between models are usually given without a significance test. Tests are used for band intensities or groups.
- **Independence of spectra**: handled in several ways: averaging (3, 11), folds by sample (5, 7, 8), or not stated.
- **Ablations**: rare; found in 5. Pre-treatment comparisons are common.
- **Structure**: Introduction, Materials and methods, Results and discussion (often combined), Conclusions; declarations; data statement.
- **Length and figures**: estimated at 5,000-7,500 words of running text; the extracted totals of 6,200-10,700 include captions, tables and part of the back matter. Two to nine figures, up to ten tables, median 6 and 1-2. 19-69 references.
- **Availability**: "on request" is common; Zenodo in 4. No GitHub link was found in the twelve full texts.

## 4. Points a reviewer of this journal can be expected to check

Derived from the criteria and from limitations that authors state themselves. **These are not quotations of reviewers.**

1. Is it more than routine chemometrics? What is the substantial advantage over present practice? (Guide)
2. Is there demonstrated analytical applicability, and would an analyst change what they do? (scope text)
3. Is there an own measurement or a real-sample demonstration? (19 of 20 papers appear to have one)
4. Are replicate spectra of one sample kept together, and what is the independent unit? (5, 7, 8)
5. Is there an external or later test set? (3, 5, 10, 11)
6. Do results hold across instruments and sites? (1, 4, 14)
7. Are the limits stated, such as few samples or patients? (12, 17, 20)
8. Are sensitivity and specificity given for clinical or authentication uses? (13, 15, 19)
9. Can readers use it, and are data and code available? (4)
10. Is the text readable for a chemist rather than a statistician? (a judgement; compare 1, 3 and 4)
