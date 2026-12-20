# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.3H — Seven-source aggregate overlap audit
**Date:** December 20, 2026. **Classification:** Restricted internal aggregate.  
**Status:** All seven registered source profiles and all 21 pair comparisons complete according to researcher-uploaded console. Exact global union reconciliation remains pending.

### Evidence and scope
The attached console transcript reports all seven locally pinned source fingerprints matched, and all seven authorized profiles complete. Its SHA-256 is recorded in the accompanying summary. This supplement parses the supplied console, reconstructs the 15 zero-result tested pairs from reported full pair coverage and six nonzero pairs, and verifies arithmetic. It does not independently reprocess raw data or inspect original authorization records. PK01 reference matches the prior audited member digest `4c830e5f522cf232c10123af000a4d0db6f89767cdac3b04c176fd5a2c960770` according to the user's hash verification. Sources: https://github.com/rafiyz/Spam-SMS/tree/main and https://doi.org/10.1155/acis/4685873. Dataset-use rights and clearance for offline overlap are researcher-attested; this is not a finding of repository licensing or public redistribution permission.

### Source measurement
| Source | Rows | Nonempty | Exact normalized groups | Excess duplicates (nonempty) | Within-source exact label-conflict groups | Typed coarse groups |
|---|---:|---:|---:|---:|---:|---:|
| BD_BTTC | 10,283 | 10,283 | 10,262 | 21 | 1 | 6,897 |
| BD_FSD | 523 | 523 | 519 | 4 | 0 | 517 |
| IN01 | 3,787 | 3,787 | 3,558 | 229 | 0 | 3,536 |
| IN02 | 2,272 | 2,271 | 2,261 | 10 | 0 | 2,173 |
| IN03 | 5,971 | 5,971 | 5,831 | 140 | 34 | 5,723 |
| IN04 | 2,267 | 2,267 | 2,053 | 214 | 0 | 1,987 |
| PK01 | 5,617 | 5,617 | 4,892 | 725 | 2 | 4,683 |

PK01 native labels: fraud 1,119; promotional 1,499; normal 2,999. Its 725 within-source nonempty duplicate excess constitutes 12.91% of source rows, not the percentage of all rows involved in duplicates. There are 89 typed coarse groups with multiple exact keys, largest coarse group 25 rows, two exact label-conflict groups. One blank text is reported overall (IN02).

### Cross-source overlap
| Pair | Shared exact normalized groups | Shared typed coarse groups | Coarse-only shared keys | Literal native label-set mismatch incidences |
|---|---:|---:|---:|---:|
| BD_FSD / IN01 | 2 | 2 | 0 | 2 |
| BD_FSD / IN03 | 2 | 2 | 0 | 0 |
| IN01 / IN03 | 3,279 | 3,267 | 7 | 3,279 |
| IN01 / PK01 | 174 | 179 | 5 | 174 |
| IN02 / IN04 | 2,052 | 1,986 | 0 | 0 |
| IN03 / PK01 | 287 | 292 | 5 | 287 |

15 of 21 tested pairs reported zero under both definitions. IN01–IN03 overlaps 92.16% of IN01 exact normalized groups. IN02–IN04 overlaps 99.95% of IN04 exact normalized groups. PK01 shares 174 exact keys with IN01 (3.56% of PK01) and 287 with IN03 (5.87% of PK01). The count of PK01 keys shared with at least one of these two is bounded at 287–461 (5.87–9.42%) until their triple intersection is measured. Overlapping normalized content does not establish incident locations, data acquisition direction, operators, real-world authenticity or common country origin.

### Global totals and why bounds are necessary
- 30,720 source rows; 30,719 nonempty; one blank.
- Sum of source exact normalized groups: 29,376; within-source duplicate excess: 1,343 nonempty rows.
- Exact pair intersections sum to 5,796. Subtracting them gives 23,580; add three-way intersections by inclusion-exclusion. Only BD_FSD/IN01/IN03 and IN01/IN03/PK01 are nonzero-edge triangles. Their exact triple intersections are bounded at 0–2 and 0–174 respectively. All quadruple and higher intersections must be zero because no four-source clique exists in the pair graph.
- Distinct exact normalized group count is thus **23,580–23,756**, not an exact deduplicated count. Global excess nonempty duplicates **6,963–7,139**, including within-source and cross-source excess. No original records are deleted by the analysis.
- Typed coarse sum: 25,516; pair intersections sum: 5,728; triple bounds 0–2 and 0–179. Coarse distinct keys **19,788–19,969**.
- 37 within-source exact label-conflict groups; 3,742 pairwise literal native-label-set mismatch incidences. The latter are not independently verified semantic disagreements: vocabularies such as numeric 0/1, ham, scam, fraud, spam and smishing differ. Pairwise mismatch incidence is not necessarily a distinct group count.

### Leakage implications and research decisions
Do not use the near-contained source pairs as nominally independent train/test sets. The observed overlap graph has three components: BD_BTTC; BD_FSD/IN01/IN03/PK01; IN02/IN04. These are observed overlap components, not established source families or campaign attribution. Group exact and coarse normalized keys globally when constructing partitions, preserve provenance and native label histories, isolate unresolved label ambiguities, and test sensitivity to coarse normalization and source-family grouping. A disconnected source may still have indirect upstream or paraphrase overlap not identified by these methods. The source-country archive designations Bangladesh, India and Pakistan do not represent complete or representative South Asian populations. The frozen Bangladesh pilot is not altered.

### Next checkpoint: exact union reconciliation
The included companion script reuses the unmodified hash-pinned Phase 28.3 audit implementation, checks all seven authorizations, prior audit hashes, reference files and canonical input bytes, recomputes source profiles and all pair counts in local memory, requires identity with this console-derived summary, then emits aggregate union sizes, counts by source multiplicity, nonzero triple counts, and global nonempty duplicate excess only. No raw messages, keys, locators or private authorization content leave the process. Seven synthetic function-level tests passed on the assistant workspace. Actual Windows execution, raw-data integration validation and exact union results remain pending. See README_FIRST.md for the next run. Do not train or sample under this aggregate-only checkpoint.

No independently adjudicated gold labels, actual samples, newly measured detector performance, time-matched benign data, authenticated collection timelines or public release approval have been established. Full pair coverage is a completed dataset-lineage audit, not a validated fraud benchmark.
