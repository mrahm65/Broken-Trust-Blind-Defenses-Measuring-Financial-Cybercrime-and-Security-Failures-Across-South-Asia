# Phase D8.2D.27.13E — Source-Aware MFS Candidate Dataset Construction and Version Verification

**Research:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Scope and evidence
Previous researcher-run Phase 27.13C output reports 523 FSD rows (519 exact normalized groups) and 10,283 BTTC rows (10,262 exact groups). FSD has 10 MFS keyword rows (8 ham, 2 scam); BTTC has 431 (17 ham, 295 promo, 119 spam). These counts are historical input expectations, not new Phase 27.13E results. The union has 441 matched rows, and the former audit observed zero exact cross-source groups between these corpora. BTTC contains one exact normalized group with conflicting source labels in the full corpus; whether it intersects the keyword subset must be measured.

Phase 27.13D source screening identifies FSD v2 and BTTC v1 as provisional collected-message resources with publisher-declared CC BY 4.0 terms. The research team must confirm applicable data-use rights, privacy/ethics conditions and local-to-published version lineage. The actual archives are on the researcher's laptop and have not been accessed by the assistant. The pipeline has been exercised with synthetic fixtures only.

## Method
1. Pin both local archive SHA-256 values to the previously audited versions. Check CRC and exact canonical member identity. Read using UTF-8 with BOM handling; fail closed on unexpected source labels, schema ambiguity, malformed rows or mismatching prior label/keyword/exact-group counts.
2. Compute normalized exact groups (NFKC, casefold, whitespace collapse) and the same coarse URL/number masking rule used in Phase 27.13C. The keyword inventory is locked to preserve comparisons, not exhaustive MFS coverage. The candidate denominator is all keyword-matching rows, across all source labels. Keyword occurrences are not independent detection verdicts.
3. Compute aggregate metadata counts for recognized channel and annotation values. Missing fields and non-allowlisted values are explicitly represented. Date-like field presence is not verified capture time. Do not infer channel, organic origin or consent per row.
4. Quarantine candidate exact groups spanning source labels that disagree within one corpus, or appearing across sources. Retain coarse groups for sensitivity and later leakage control; no claim of true common campaign, translation or attacker.
5. Compare to an optionally supplied, authorized publisher CSV by SHA-256. The script cannot independently validate how a reference was obtained. Require version record and manual lineage review rather than treating a filename or returned hash as authorization.
6. Optional local private locators require an explicit authorization attestation and local record reference. Candidate IDs are random for this run. Custodian-only locator maps preserve archive row ordinals and source labels to permit later human review. They are not reviewer evidence. With no attestation, output remains aggregate only.

## Adjudication design for later approval
Review the entire eligible keyword-matched group census if feasible, including legitimate source-labelled candidates. Two independent human reviewers should code each privacy-minimized evidence item blind to source labels and selection cue, with a separate adjudicator resolving disagreements. Eligibility measures whether an MFS service is substantively implicated, not merely mentioned (e.g. ambiguous common words). Intent labels should distinguish evidence-supported scam/smishing, legitimate communication (including genuine marketing), non-MFS/out-of-scope, and unresolved. A source label or simple keyword cannot establish a gold label. Preserve uncertainty and evidence provenance. Do not claim general-population recall, specificity or prevalence from this keyword-selected corpus; independently designed non-keyword comparison and temporal/provenance evidence would be needed.

The original H01 URL-domain detection trial requires historical time-matched positive/benign domain evidence and remains a separate blocked experiment.

## Status
- Phase 27.13D extraction confirmed by researcher (9 files).
- Pipeline implementation and 13 synthetic unit tests: complete.
- New real-data execution: pending on researcher laptop.
- Local archive identity and new group counts: pending real run.
- Publisher-byte reference and version confirmation: pending.
- Private locator staging: not performed.
- Independent reviewer decisions, gold labels, experimental metrics: zero.
- Public release: not authorized; no GitHub changes.
