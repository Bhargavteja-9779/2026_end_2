# How to publish the code and results (about 15 minutes, only the authors can do this)

1. Decide on a licence, for example MIT for the code and CC BY 4.0 for results and predictions, and add it as `LICENSE`. The source data are not
   included; the soil, milk, urine, SERS and oesophagus data are CC BY and the prostate data CC0, so model predictions may be shared with attribution.
2. Make a ZIP file of the folders `code`, `results`, `supplementary`, `figures` and `tables`. **Leave out `REVIEW`, `journal_selection` and the
   manuscript** unless you want them to be public.
3. On https://zenodo.org choose *New upload*, add the ZIP file, copy title, authors and keywords from `CITATION.cff`, and publish. Zenodo gives a DOI.
4. Put this DOI into the section "Data and code availability" of the manuscript, in place of the bracketed text.

The upload is permanent: a published record cannot be deleted by its authors, only followed by a new version.
