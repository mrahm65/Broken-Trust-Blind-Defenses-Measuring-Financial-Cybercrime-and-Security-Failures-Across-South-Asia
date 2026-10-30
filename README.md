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

# Broken Trust, Blind Defenses

## Measuring Financial Cybercrime and Security Failures Across South Asia

### Research Overview

This project investigates financial cybercrime,
fraud mechanisms, trust-boundary exploitation,
and pre-harm defensive visibility.

The initial documentary corpus contains
20 Bangladesh financial-scam investigations
published by Dismislab and Rumor Scanner.

The long-term research scope includes South Asia.

## Phase 11 Documentation

| Phase | Description | Status |
|---|---|---|
| 11.1 | Bangladesh scam candidates | Completed |
| 11.2 | Source extraction | Preliminary |
| 11.3.1 | Campaign deduplication | Preliminary |
| 11.3.2 | Campaign linkage | Preliminary |
| 11.3.3 | Trust-boundary mapping | Preliminary |
| 11.3.4 | Pre-harm observability | Preliminary |
| 11.4 | Measurement protocol | Designed |
| 11.5 | Historical artifact recovery | Not started |

## Research Questions

**RQ1:** Which original scam artifacts can be
independently recovered?

**RQ2:** Which warning signals are visible
before financial authorization?

**RQ3:** How effectively can defensive baselines
distinguish financial scams from legitimate
workflows?

## Evidence Integrity

Published investigations are treated as
documentary evidence.

Publisher observations are not presented
as independently verified experimental findings.

Similarity between scam campaigns does not
establish common criminal operators.

## Measurement Requirements

- Preserve artifact provenance.
- Record capture timestamps.
- Generate SHA-256 checksums.
- Validate original artifact contents.
- Maintain legitimate comparison examples.
- Prevent campaign-level data leakage.
- Report uncertainty and false positives.

## Current Limitations

- No completed original artifact-recovery study.
- No independently measured detection performance.
- No authenticated provider-side telemetry.
- No confirmed cross-report criminal attribution.
- No completed human-subject experiment.

## Research Ethics

Avoid real payments to suspicious services,
credential submission, and unauthorized
interaction with criminal infrastructure.

Protect sensitive personal and financial data.

## Next Phase

Phase 11.5:
Historical Artifact Recovery and Verification.
