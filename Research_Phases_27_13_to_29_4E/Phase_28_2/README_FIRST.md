# Phase 28.2 — Read first
This package contains actual reconciliation of the five Phase 28.1 audit exports, provisional public source screening, candidate research roles, quality gates and a reproducible checker. No real samples were drawn and no raw data was included. Restricted internal; do not push the package to public GitHub without separate review and authorization.

## Install locally
Recommended directory:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_28_2_Country_Source_Provenance_and_Label_Verification

Extract the ZIP there, then run `python verify_package.py`. To repeat the actual reconciliation (requires the five Phase 28.1 files in the same folder):
`python reconcile_phase28_1.py --inputs "PATH_TO_PHASE_28_1_ACTUAL_AUDIT_FOLDER"`
Run in a trusted local environment; do not upload the private inventory again or copy it into Git.

## Next
Prioritize the Pakistan SMS corpus and India source lineage; verify original source version and local headers, permissions, bytes and data-use scope. Findex comparisons and administrative counts are separate evidence tracks. See the report for exact blockers. No model training, human review or sample draw authorized by this package.
