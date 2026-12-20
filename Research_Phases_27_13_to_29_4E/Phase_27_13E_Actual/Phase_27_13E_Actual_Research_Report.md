# Phase D8.2D.27.13E — Actual local candidate-staging audit results

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence and result
The researcher executed all 13 synthetic software tests on their Windows laptop; all passed. The local run reported that both archive hashes and previous canonical counts matched, yielding 10,806 source rows. The local output was supplied in chat. These are transcribed researcher-run aggregate results, not an assistant rerun on the archives. The source-version register preserves the newly reported canonical CSV hashes and sizes. No original message text or private locator map is included.

| Measure | Result |
|---|---:|
| FSD rows | 523 |
| BTTC rows | 10,283 |
| FSD keyword rows | 10 |
| BTTC keyword rows | 431 |
| Candidate rows combined | 441 |
| Exact normalized candidate groups | 438 |
| Coarse candidate groups | 361 |
| Provisional exact groups | 438 |
| Quarantined candidate exact groups (current rules) | 0 |
| Cross-source exact groups (full corpus) | 0 |
| Cross-source coarse groups (full corpus) | 0 |

Three excess candidate rows beyond exact-group representatives and 77 fewer coarse groups than exact groups were observed. Coarse groups are a sensitivity analysis, not confirmed campaigns, paraphrase or translation families. The 565 coarse groups containing multiple exact groups concern the full combined corpus, not only the candidates. One BTTC full-corpus exact group has inconsistent source labels, but none of the 438 keyword candidate exact groups triggered the conflict/cross-source quarantine rules. This does not resolve all label correctness issues.

## Source and annotation breakdown
BTTC candidate rows: SMS 320 (74.25%), Telegram 111 (25.75%); manually labelled category 50 (11.60%), annotator-reviewed category 381 (88.40%). The entire BTTC canonical CSV has 7,684 SMS and 2,599 Telegram rows; 996 manual and 9,287 annotator-reviewed rows. These are dataset metadata categories, not independent labels or proof of original message authenticity. FSD lacks the checked source-channel and annotation-process fields. Neither corpus has the checked date/timestamp/collected_at fields. Temporal validity and pre-harm observability remain unmeasured.

Source labels: FSD 2 scam and 8 ham keyword rows; BTTC 119 spam, 17 ham, 295 promo keyword rows. BTTC spam spans categories beyond financial fraud. No source label or MFS keyword match alone identifies a confirmed scam or incident. Counts are not prevalence estimates; the candidate frame is keyword-selected and omits potentially relevant non-keyword messages.

## Research decision
The local aggregate portion of Phase 27.13E is complete. The 438 exact groups are provisional candidates; they are not an adjudicated MFS corpus. Version comparison has not been run against independently obtained publisher material, and rights/privacy clearance remains pending. Private locator staging was not requested and no reviewer packets, gold labels, detector performance, or public release were produced.

The next milestone is publisher-source version reconciliation for the existing FSD and BTTC datasets, followed by a separate clearance-gated, blinded independent label assessment of the eligible groups. Obtain only the authorized original CSV versions for comparison and store them privately, without overwriting the existing archives. Record the actual retrieval metadata and source. A byte match to the reference supports local file lineage but still requires evidence of reference origin. A mismatch is a lineage question, not proof of fraud or corruption.

No H01 historical URL-domain detection or pre-harm effectiveness claim is supported by this message corpus. Do not publish raw data, private locator IDs, or the full restricted package.
