# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.4D — Actual exact pilot frame reconstruction

Date: December 20, 2026  
Classification: RESTRICTED INTERNAL AGGREGATE

### 1. Actual local execution and evidence

The supplied PowerShell transcript reports all 12 synthetic regression tests passing, followed by PRIMARY_FRAME_COUNTS_RECONSTRUCTED_NO_DRAW and previous_aggregates_reconciled=true. The reported frame commitment is:

a20567be6f122203b27ecc18f4ee2354df34c60df0594c7fbab9b6d2a554e8ec

The supplied aggregate was extracted from the transcript and checked for arithmetic consistency, upstream aggregate agreement, six-stratum coverage, and the prior capacity bounds. No raw dataset was independently reprocessed for this report, and the frame hash is reported from the researcher's local actual execution, not independently recomputed here. Archive-country designations are not verified incident geography.

### 2. Reconciled frame attrition

| Measure | Count |
|---|---:|
| Global exact groups | 23,752 |
| Global coarse groups | 19,966 |
| Cross-country coarse groups | 297 |
| Multiple-role exact groups excluded first | 588 |
| Additional single-role exact groups in shared-country coarse groups excluded | 202 |
| Country-exclusive retained exact groups | 22,962 |
| Country-exclusive retained coarse groups | 19,238 |
| Mixed-role retained coarse groups | 23 |
| Exact members in mixed-role retained coarse groups | 79 |
| Pure retained coarse groups, all five roles | 19,215 |
| Retained exact members in pure groups, all five roles | 22,883 |
| Primary pure retained coarse groups, two shared roles | 11,577 |
| Retained exact members in primary pure groups | 14,253 |

The 23 mixed-role retained coarse families are excluded as complete families for the primary frame. This is distinct from the 588 earlier multiple-role exact exclusions. Retained counts reconcile: 19,215 + 23 = 19,238 coarse groups; 22,883 + 79 = 22,962 exact groups. Purity is defined only among retained single-role exact members, not all original members of a coarse family.

### 3. Actual primary sampling universe

| Archive country | Source-reported role | Pure coarse groups N | Retained exact members | Proposed quota | Prospective group inclusion probability |
|---|---|---:|---:|---:|---:|
| Bangladesh | Normal/nonspam | 1,672 | 4,074 | 20 | 1.1962% |
| Bangladesh | Explicit fraud/smishing candidate | 309 | 309 | 20 | 6.4725% |
| India | Normal/nonspam | 6,185 | 6,199 | 20 | 0.3234% |
| India | Explicit fraud/smishing candidate | 200 | 253 | 20 | 10.0000% |
| Pakistan | Normal/nonspam | 2,335 | 2,335 | 20 | 0.8565% |
| Pakistan | Explicit fraud/smishing candidate | 876 | 1,083 | 20 | 2.2831% |
| **Total** | | **11,577** | **14,253** | **120** | — |

All six exact stratum counts fall within Phase 28.4C's bounds. The smallest actual eligible stratum, India explicit candidate, has 200 coarse groups, ten times the proposed quota. The group probabilities apply only if the present frame is unchanged, the proposed quota is approved, and sampling is uniform without replacement within each stratum. The proposed second stage of uniform representative exact-member selection gives conditional probability 1/M for a family with M retained exact members; the exact representative's marginal probability would then be (20/N)*(1/M). Neither selection nor operational inclusion probabilities have been realized. Exclusions for prior pilot or calibration overlap may change the denominators; if they do, reconstruct and recommit the reduced frame before selection.

The 120 group budget implies 240 independent initial ratings if approved. It is a proposed feasibility design, not a powered confirmatory evaluation. The provisional roles stratify review candidate selection and do not establish independent fraud truth, MFS relevance, safe benign controls, incident authenticity or temporal visibility.

### 4. Country and all-role reconciliation

| Country | Pure coarse groups (all roles) | Exact members in pure groups | Mixed retained coarse groups | Exact members in mixed groups |
|---|---:|---:|---:|---:|
| Bangladesh | 7,394 | 10,711 | 17 | 67 |
| India | 7,434 | 7,577 | 6 | 12 |
| Pakistan | 4,387 | 4,595 | 0 | 0 |
| Total | 19,215 | 22,883 | 23 | 79 |

Country and role distributions reflect source collection and archive designation. They are not prevalence estimates. The three archives span seven sources; the broader South Asia research scope is not represented in this primary pilot universe.

### 5. Operational decision and remaining gates

The technical frame reconstruction is complete as reported. The user subsequently confirmed that the budget is not yet approved, independent-review scope/approval needs confirmation, and prior pilot/calibration sample existence is uncertain. Therefore the real draw is deferred. Do not silently convert these into approval or claim prior-pilot isolation.

The next work is to review actual local records for earlier draws or calibration items, record the applicable independent-review authorization and scope, confirm reviewer resources and approve the proposed pilot budget. If relevant prior items exist, exclude their complete coarse families using a verified compatible key definition and document changed counts and frame commitment. If no prior items exist, document that finding and its evidence. A filename inventory can identify candidate records, but cannot prove absence of sampling by itself.

Also freeze the human labelbook, safe minimization and review evidence policy, independent reviewer roles, sampling method and a privately committed seed before selection. Do not put private approvals, reviewer material, raw records or the restricted commitment into public GitHub.

Current run reports zero independent gold labels, no samples, no reviewer packets, no split assignments, no model training, zero metrics, and no release authorization. No additional sampling or annotation activity was performed in preparing this report.
