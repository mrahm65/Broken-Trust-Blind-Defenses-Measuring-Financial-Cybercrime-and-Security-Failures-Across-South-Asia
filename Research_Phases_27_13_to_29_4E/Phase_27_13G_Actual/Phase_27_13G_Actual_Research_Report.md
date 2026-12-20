# Phase D8.2D.27.13G — Actual candidate sensitivity and leakage-control audit

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence
The researcher supplied a Windows PowerShell console transcript containing the Phase 27.13G aggregate JSON. The script reported AGGREGATE_AUDIT_COMPLETE and reconciliation with both prior canonical CSV hashes and counts (FSD 523, BTTC 10,283; total 10,806 nonblank rows). The JSON is parsed from that transcript and bundled with re-rendered aggregate tables. The assistant did not access or independently rerun the original archives. The source transcript SHA-256 is ce669304626ad2f6a5b49c0dd9b5b7aeead0e530ad745a233c552c4772f04483. The transcript starts at the conditional execution command; it does not show the actual Windows unit-test console lines. The package's earlier 13 synthetic tests passed in the assistant's environment. No raw message content, per-record identities, or per-row fold assignments are included.

## Selection sensitivity
| Selection | Rows | Exact groups | Coarse groups |
|---|---:|---:|---:|
| Locked | 441 | 438 | 361 |
| Expanded union | 452 | 449 | 370 |
| Added only | 11 | 11 | 9 |

The row count rises by 2.49% relative to the locked frame; exact group count rises by 2.51%. All 11 additions are in BTTC (five original promo and six original spam rows); FSD remains unchanged. The 11 additions share no exact or coarse keys with the locked group set under these definitions. No exact-group conflict or cross-source overlap was reported for either candidate selection under this audit. This does not establish authenticity, correctness or independent campaign identity.

The brand incidence table reports 20 added Upay matches within BTTC, while only 11 rows are newly included in the union (nine were already selected). This is a pattern-matching sensitivity finding, not independently verified Upay fraud or proof of brand relevance. Brand counts overlap, and ambiguous common words or script/boundary differences may alter counts.

The expanded BTTC keyword rate is 442/10,283 = 4.2984%. By source label: ham 17/3,904 (0.4355%), promo 300/3,695 (8.1191%), spam 125/2,684 (4.6572%). In FSD: ham 8/213 (3.7559%), scam 2/310 (0.6452%). These different selection rates illustrate why a keyword-selected corpus is not a representative fraud sampling frame and source labels should not be harmonized into verified fraud verdicts. BTTC's expanded channel selection includes 325/7,684 SMS and 117/2,599 Telegram rows, with 52/996 manually annotated and 390/9,287 annotator-reviewed rows. Missing FSD channel and annotation fields remain unknown.

## Full-corpus and candidate leakage simulations
| Partition | Full exact crossings | Full coarse crossings | Locked coarse crossings | Expanded coarse crossings |
|---|---:|---:|---:|---:|
| Row-level hash | 11 | 306 | 25 | 26 |
| Exact-group hash | 0 | 336 | 27 | 28 |
| Coarse-group hash | 0 | 0 | 0 | 0 |

Full corpus: 10,781 exact and 7,326 coarse groups. Each simulation is based on the same set of nonblank rows, source labels and fixed seed. Exact-group splitting prevents exact crossing but does not prevent leakage under the coarser masking rule; individual coarse groups can still span partitions. The 336 vs 306 difference applies to these specific deterministic simulations, not a universal effect. The coarse-group split removes all crossings by construction under the defined key. It does not establish zero semantic/near-duplicate, upstream lineage, or campaign leakage.

## Tradeoff: group-safe splits are not necessarily balanced
Coarse grouping's BTTC ham test stratum contains 225/3,904 rows (5.76%) rather than the target 15%; BTTC promo contains 563/3,695 (15.24%), and BTTC spam contains 406/2,684 (15.13%). Expanded FSD scam and ham test strata contain just one matching row each. The test portion of the expanded candidate frame is small and source-label imbalanced. None of these are gold-labelled test counts. A subsequent constraint-aware group assignment feasibility analysis is justified; simply forcing a random split risks leakage, and some constraints may be infeasible with intact large groups. Evaluate deviations across whole groups, keep source label taxonomies separate, and disclose infeasible quotas. Also require provenance, independent labels and suitable controls, and never claim temporality from this hash-based simulation.

## Status and next research phase
Phase 27.13G actual aggregate analysis completed. Preserve the locked 438 groups as a fixed baseline and 449 exact groups as an exploratory expanded frame, not a newly validated dataset. Next phase: D8.2D.27.13H — group-constrained partition feasibility and source-label balance; compare prespecified group-assignment algorithms and report feasibility without exporting a final frozen split. Human review is deferred. New gold labels, trained detection models and detection metrics: zero. H01 time-matched historical URL-domain detection remains blocked. No public release authorization.
