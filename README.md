# MFS-Scamming-Project

Research workspace on financial-fraud and security failures around Bangladesh mobile financial services (MFS) and agent-assisted payments.
Status: audit and planning stage. **No original incident data and no human-subject results exist yet.**

## Contents
| Folder | What it holds |
|---|---|
| 00_admin | Research roadmap, master audit workbook, consolidated findings workbook |
| 02_data_catalog | Hashed manifest of all downloaded files and zip contents (no data) |
| 03_survey_extraction | Variable crosswalk and key estimates from IPA, Findex and TCI surveys (aggregates only) |
| 04_text_corpora | Profiling script and results for SMS/URL corpora |
| 05_reports | Notes with page references from regulator and NGO reports |
| 06_south_asia | Findex scam-item estimates and police/FIU/CERT notes for five countries |
| 07_case_protocols | Independent-coder packets, Mohtasib case summaries, kappa script |

## Data policy
Raw datasets, survey microdata, model weights and third-party reports are **not** stored here. Several sources are research-use only (for example World Bank Findex microdata) and must be obtained from their publishers. The manifest in `02_data_catalog` lists file names and SHA-256 hashes so results can be reproduced.

## Caveats
- Coded claims in `07_case_protocols` are unreviewed by an independent human coder.
- Findex confidence intervals are approximate (they ignore survey strata and clusters).
- IPA 2025 figures are unweighted, from a purposive sample.
