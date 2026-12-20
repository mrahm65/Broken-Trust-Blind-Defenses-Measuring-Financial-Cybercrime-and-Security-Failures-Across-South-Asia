# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Phase D8.2D.28.4A — Actual provisional source-role harmonization audit

**Date:** 20 December 2026  
**Classification:** RESTRICTED INTERNAL AGGREGATE  
**Evidence:** researcher-supplied actual console output, aggregate reconciliation against Phase 28.3H and 28.3I. Raw records were not independently reprocessed for this report. The reported run itself was performed on the researcher's laptop.

### 1. Scope and reconciliation

The run reports all seven authorized source profiles and all 21 unordered source pair comparisons. The reported profiles, native-label mismatch counts, crosswalk counts, and global exact union reconcile with the prior actual summary artifacts. Results cover Bangladesh-, India-, and Pakistan-designated archives; these are source/archive designations, not independently established incident geography.

- Source records: 30,720, including one blank-text record.
- Nonempty records: 30,719.
- Global exact normalized message groups: 23,752.
- Global typed coarse-template groups from the prior union reconciliation: 19,966.
- Global nonempty duplicate excess: 6,967.

Rows are not independent incidents. Exact groups are not necessarily campaigns, nor are coarse templates confirmed common operators.

### 2. Reported source roles, not gold labels

| Provisional reported role | Source rows including blank | Single-role global exact groups |
|---|---:|---:|
| Nonspam or normal | 17,899 | 12,810 |
| Promotion | 5,194 | 4,873 |
| Generic spam | 4,813 | 3,706 |
| Fraud or smishing candidate | 2,067 | 1,674 |
| Mixed spam/scam candidate | 747 | 101 |
| **Total single-role groups** | — | **23,164** |
| **Multiple reported roles** | — | **588** |

The source row counts add to 30,720. The exact-group counts for the five single-role categories plus 588 multi-role groups add to 23,752. A row count cannot be compared directly to a deduplicated group count as a class prevalence measure. Source-reported normal/ham is not verified benign evidence; generic spam is not confirmed financial fraud; IN01's mixed positive class is intentionally distinct from explicit fraud/smishing candidate claims. All five categories remain provisional.

### 3. Label-set agreement and lineage

All 21 pairwise comparisons were performed; six have nonzero exact overlap. In this table each entry counts shared exact-group incidences for a particular pair, not globally unique groups.

| Source pair | Shared exact groups | Literal-label mismatch | Literal mismatch with equal mapped roles | Disjoint roles | Intersecting unequal roles |
|---|---:|---:|---:|---:|---:|
| BD_FSD–IN01 | 2 | 2 | 2 | 0 | 0 |
| BD_FSD–IN03 | 2 | 0 | 0 | 0 | 0 |
| IN01–IN03 | 3,279 | 3,279 | 2,732 | 547 | 0 |
| IN01–PK01 | 174 | 174 | 91 | 83 | 0 |
| IN02–IN04 | 2,052 | 0 | 0 | 0 | 0 |
| IN03–PK01 | 287 | 287 | 186 | 99 | 2 |
| **All pair incidences** | **5,796** | **3,742** | **3,011** | **729** | **2** |

Of the 3,742 literal mismatch incidences, 3,011 (80.46%) have equal mapped role sets. This indicates that literal-label comparisons strongly overstate differences under this particular provisional crosswalk. There are 5,065 equal-role incidences in total and 731 unequal-role incidences (729 disjoint and 2 intersecting unequal). These are semantic review diagnostics, not adjudicated annotation error counts. Triple-shared groups may contribute to multiple pairwise incidences. Normal-versus-explicit-candidate contrast occurs in four pair incidences, but three distinct global exact groups contain both roles.

### 4. Global review flags

588 exact groups (2.48% of 23,752) have multiple reported roles. Of these, 585 occur in multiple sources; 37 have multiple roles within at least one source. These two subsets overlap and cannot be added to estimate a distinct total. The three groups containing both a reported normal role and an explicit fraud/smishing candidate role warrant priority review; they do not prove that either source is wrong.

The other 23,164 exact groups have a single reported role. Such agreement is not validation of authenticity, safety, geography, MFS relevance, or pre-harm observability.

### 5. Recommended next phase: D8.2D.28.4B

**Country-aware holdout support and leakage feasibility, aggregate only.**

The next technical audit is included, not yet run on the actual datasets. It uses the exact and typed coarse-template conventions of Phase 28.3 and rechecks seven-source authorization, archive/member identity, reference copies, profile and pair aggregates, the global union, and Phase 28.4A role diagnostics. A separate explicit scope confirmation is required for this offline aggregate analysis.

The design makes a conservative, proposed decision: determine the set of archive-country owners of each typed coarse group using the complete frame, *before* any role exclusion. Remove multiple-role exact groups from the proposed single-role pool and remove single-role exact groups whose typed coarse family is shared across countries. This avoids treating a family as country-exclusive just because some members were removed. Remaining exact groups are deduplicated globally. Country-exclusive coarse groups are the units of leakage protection. Mixed roles across different exact members within a coarse family are counted; families are not split or assigned an artificial single role.

For each of Bangladesh, India, and Pakistan, report a hypothetical held-out-country test support and complementary development support. Count exact groups by provisional role and coarse-family support by role (nonexclusive; a family containing more than one role may count in several role columns). Exact and typed-coarse key crossings must be zero by construction under this conservative design. No actual train/validation/test assignment is written, no samples drawn, no model trained.

A country-held-out design may be infeasible for some roles due to small or absent support and cross-country shared material. The audit measures this attrition, not generalizability or detection performance. Even zero normalized-key leakage does not rule out semantic near-duplicates, provenance overlap, or collection-time leakage. Unknown collection times still block time-valid claims.

### 6. Research gates

- Seven-source local aggregate audit: complete as reported.
- Role crosswalk: provisional; no independent truth.
- Independent gold labels: zero.
- Country holdout: technical prototype only; eight synthetic tests passed, actual dataset run pending.
- Human sample draw, reviewer assignment, model training and detection metrics: not performed.
- Public release: not authorized in the supplied output.

All outputs are aggregate counts. Preserve this package privately until the relevant release review. Do not add source datasets, private authorization files, raw text, record-level locators, or reviewer packets to the public repository.
