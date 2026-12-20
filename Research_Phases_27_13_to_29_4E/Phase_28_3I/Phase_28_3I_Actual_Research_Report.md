# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.3I — Actual global overlap reconciliation
**Date:** December 20, 2026. **Classification:** Restricted internal aggregate.  
**Status:** Seven-source exact and typed coarse unions reconciled; source-role audit prepared, actual execution pending.

### 1. Evidence
The researcher supplied actual Windows console output of the hash-pinned reconciliation script: SEVEN_SOURCE_AGGREGATE_UNION_RECONCILED. The output explicitly reports all seven source profiles and 21 pair counts match 28.3H. This supplement transcribes those results and checks arithmetic; it is not an independent raw-data rerun by the assistant. The original local JSON should be preserved. Authorizations were researcher-attested for restricted offline aggregate analysis.

### 2. Final union results
| Metric | Actual |
|---|---:|
| Source records | 30,720 |
| Nonempty records | 30,719 |
| Blank | 1 |
| Distinct exact normalized groups | 23,752 |
| Distinct typed coarse groups | 19,966 |
| Within-source nonempty duplicate excess (28.3H) | 1,343 |
| Cross-source exact membership excess | 5,624 |
| Overall nonempty duplicate excess | 6,967 |

Overall excess is 22.68% of nonempty rows. It is not the proportion of all rows that have a duplicate. No data have been deleted; normalized groups are not independently verified incidents or campaigns.

### 3. Source multiplicity
| Number of sources containing a key | Exact normalized groups | Typed coarse groups |
|---|---:|---:|
| 1 | 18,300 | 14,594 |
| 2 | 5,280 | 5,194 |
| 3 | 172 | 178 |
| 4–7 | 0 | 0 |
| Total | 23,752 | 19,966 |

5,452 exact normalized keys occur in multiple sources (22.95% of the exact union), while 5,372 typed coarse keys occur in multiple sources. The sum of source-key memberships is verified at 29,376 exact and 25,516 typed coarse.

### 4. Exact three-way reconciliation
| Triple | Exact normalized shared groups | Typed coarse shared groups |
|---|---:|---:|
| BD_FSD / IN01 / IN03 | 2 | 2 |
| IN01 / IN03 / PK01 | 170 | 176 |

The pairwise sum for exact keys (5,796) is 5,280 + 3×172. Inclusion-exclusion: 29,376 − 5,796 + 172 = 23,752. The coarse pair sum (5,728) is 5,194 + 3×178; 25,516 − 5,728 + 178 = 19,966. Both exact counts fall inside prior bounds. Pakistan PK01 has 174+287−170 = 291 exact keys shared with at least one of IN01/IN03 (5.95% of its 4,892 exact groups), leaving 4,601 PK01-exclusive keys relative to the seven-source frame. This does not establish independence or copying direction. No higher-order intersections were observed.

### 5. Next: provisional source-role harmonization (28.4A)
The audit already reported 37 within-source exact native-label conflict groups and 3,742 literal cross-source pairwise label-set mismatch incidences. These are not adjudicated semantic disagreements. Use a versioned provisional crosswalk to compare source claims, never to assign gold labels:
- Reported nonspam/normal, promotion, and generic spam are not verified benign or financial fraud.
- Explicit source fraud/scam/smishing claims are candidate roles only; no verified MFS relevance or pre-harm event.
- IN01 code 1 is retained as a separate mixed spam/scam candidate category because the publisher describes reuse of generic SMS corpora plus curated/handwritten material. Code 0 is reported benign/nonspam, not verified control.
- Keep original native codes and source lineage. Row counts include the one blank; exact-key counts exclude blanks. Equal broad role sets imply only matching provisional source claims; disjoint or partially overlapping sets are review flags. No majority voting, binary gold conversion, duplicate deletion, sampling, training or public release.
- The companion Python script uses the hash-pinned original audit, checks source permissions and reference bytes, reconciles the 28.3H profiles and pairs and 28.3I union, then outputs aggregate role-set counts only. Eight function-level synthetic tests passed; actual local integration and label audit not yet run. Explicitly confirm that your permission covers this offline aggregate label-role diagnostic before using it.

### 6. Limitations
A full seven-source pair audit is not a representative country dataset, verified financial-fraud dataset, completed experiment or authorization for public release. Source labels, timestamp validity, independent gold labels, actual sampling and evaluation remain unresolved. The previously frozen Bangladesh pilot is unchanged.
