# Phase D8.2D.27.13C — Actual provenance-readiness and leakage audit findings

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal. Public release of underlying corpora is not authorized.

## Evidence basis

The researcher ran the provided Phase 27.13C script on the six local archives and supplied its aggregate console output. All six reported HASH_AND_CRC_PASS. This is a real local audit output supplied by the researcher, not an independent rerun by the assistant. The assistant has transcribed its reported results and checked the arithmetic. The detailed local JSON, archive documentation contents, original messages, licenses and independent human decisions were not supplied.

## MFS keyword rows separated by original source label

| Dataset | Label | All rows | Any brand keyword rows | Within-label % |
|---|---|---:|---:|---:|
| FSD | ham | 213 | 8 | 3.76% |
| FSD | scam | 310 | 2 | 0.65% |
| BTTC | ham | 3,904 | 17 | 0.44% |
| BTTC | promo | 3,695 | 295 | 7.98% |
| BTTC | spam | 2,684 | 119 | 4.43% |
| BengaliSMS | normal | 2,488 | 100 | 4.02% |
| BengaliSMS | promo | 1,708 | 83 | 4.86% |
| BengaliSMS | smish | 2,809 | 334 | 11.89% |
| Bangalabarta | normal | 439 | 26 | 5.92% |
| Bangalabarta | promo | 246 | 10 | 4.07% |
| Bangalabarta | smish | 520 | 41 | 7.88% |
| BanglaPhish | legitimate | 3,000 | 175 | 5.83% |
| BanglaPhish | scam | 3,000 | 599 | 19.97% |

The BengaliSMS subset has 517 any-brand rows, of which 334 carry the source label smish, 100 normal and 83 promo. Keywords are candidate indicators, not verified MFS involvement or fraud. These counts are rows, not unique messages or fraud incidents; duplicates, translation siblings, templates, ambiguous brand names, missed variants and source label lineage must be reviewed. BTTC's spam labels are not fraud verdicts. Previous analysis describes BanglaPhish as synthetic; its 599 scam-labeled brand keyword rows are not necessarily actual victim communications.

## Confirmed leakage and overlap

- BengaliSMS: 3 exact normalized groups shared between train and validation; 0 train–test, 0 validation–test. Coarse template overlaps are 40, 66 and 17 respectively. This warrants leakage-aware grouping; coarse masking can overmerge and cannot establish shared campaign identity or parallel translations.
- Bangalabarta: 0 exact overlaps for all three split pairs; coarse template overlap 1, 2 and 1 respectively.
- BanglaPhish: 3 exact groups between train–validation, 2 between train–test, and 28 between validation–test. Coarse template overlap for the same pairs is 3, 2 and 28. These are pairwise counts; do not sum as unique groups without a three-way intersection.
- Every one of Bangalabarta's 1,205 canonical exact normalized groups was found in BengaliSMS's 6,996 canonical groups (100% containment under current normalization). Bangalabarta therefore must not serve as an independent external test corpus against BengaliSMS.
- BTTC shares 38 exact groups with each BengaliSMS and Bangalabarta; the overlaps are not additive. Since the Bangalabarta set is contained in the BengaliSMS set and both intersections have cardinality 38, these exact intersections refer to the same set of groups.
- BTTC contains one exact-normalized group with multiple original source labels. No such groups were reported in the other four canonical message views. This could reflect distinct contextual labeling, a data-quality issue or duplicate records; it requires review rather than automatic relabeling.
- Dismislab is a documentary investigation index and was not treated as a message corpus.

## Missing provenance and human review

Possible documentation member counts reported: FSD 0, BTTC 1, BengaliSMS 1, Bangalabarta 1, BanglaPhish 3. These reflect a filename search, not a license review or proof of missing external documentation. Source document names and metadata details are available in the local JSON; the assistant has not received them. The review queue was not created. The next milestone is manual review of publisher/dataset documentation, usage rights, source/translation/synthetic context, and label construction. After verified rights, construct a blinded candidate review sample without exposing raw messages to the public repository. Freeze verified source and template/translation groups before training; do not use the current provided splits as leakage-free benchmarks.

## Status

- Actual local archive checks: six reported passes.
- Empirical source-label/brand coverage and exact/coarse split-overlap audit: completed.
- Source provenance and rights independently verified: no.
- Independent human candidate review: not started.
- New gold labels and experimental detector metrics: zero.
- Public-release authorization: no.

Local results remain in the researcher's Windows phase folder. This supplemental package preserves aggregate findings only; it does not overwrite the pre-run protocol or imply public release approval.
