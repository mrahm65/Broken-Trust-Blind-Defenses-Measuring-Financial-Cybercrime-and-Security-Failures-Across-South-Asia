# Phase D8.2D.27.13K — Actual Group-Aware Annotation Allocation
**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal

## Evidence and completion status
The researcher reported 17/17 tests passing on the local laptop, followed by AGGREGATE_SAMPLING_PLAN_COMPLETE from the supplied Phase K implementation. The success state implies the pinned prior aggregate, canonical input data, Phase J frame tuple, dominant group profile and allocation gates passed in that run. The original Phase K aggregate has not yet been provided for independent aggregate-level reconciliation. No raw corpus was independently rerun by the report author, and no sample draw, reviewer packet or new label was created. The present report transcribes the actual console and calculates the reconciled totals.

## Allocation and exposure support
| Primary pool | Reference groups | Rows | Distinct exact keys | Strata | Planned groups | Unused slots |
|---|---:|---:|---:|---:|---:|---:|
| Locked | 361 | 441 | 438 | 7 | 50 | 0 |
| Expanded-only | 9 | 11 | 11 | 2 | 9 | 1 |
| Exclusively nonkeyword, excluding dominant | 6,955 | 8,180 | 8,158 | 10 | 60 | 0 |
| Primary total | 7,325 | 8,632 | 8,607 | 19 | 119 | 1 |
| Separate diagnostic | 1 | 2,174 | 2,174 | — | 1 diagnostic group | — |

All pools report FEASIBLE. Adding the diagnostic produces 10,806 rows, 10,781 distinct exact keys and 7,326 reference groups, matching Phase H/J. The 11 expanded-only rows lie entirely outside locked groups, with no locked/expansion co-residence. No nonkeyword rows share any candidate group; no candidate group contains nonkeyword rows. Accordingly the disjoint category design is supported under the measured Phase H key, not a guarantee of no unmeasured semantic or campaign overlap. Eighteen primary reference groups have mixed source labels; none has mixed channels. Source labels are not independent adjudication.

The expanded-only group budget was ten, but only nine groups exist; the unused slot is intentionally not transferred. This preserves the declared 50/10/60 allocation design. The realized group coverage fractions are 50/361 (13.8504%), 9/9 (100%) and 60/6955 (0.8627%) respectively; these are aggregate pool coverage ratios, not the stratum-specific inclusion probabilities. The K design reserves all two rare FSD scam-labeled candidate groups as certainty groups, conditional on the reported successful allocation. Individual stratum allocations and probabilities remain to be checked from the original K JSON. The two groups do not support a validated FSD MFS scam-detection test or train/validation/test evaluation.

## Planned annotation workload and inference
The primary pilot proposes one eligible distinct exact key per selected coarse group (50+9+60=119). Five distinct exact keys from the separate dominant nonkeyword group are planned for template heterogeneity diagnostics. This gives 124 planned annotation items in 120 reference groups including the single diagnostic group. Two independent reviewers would produce 248 initial item reviews, excluding calibration and disagreement resolution. No sample draw or actual human review took place. Five diagnostic keys are not five independent primary groups. Comparison records are not verified genuine benign records; candidate selection is keyword-based and cannot establish MFS relevance, fraudulent intent, harm or authenticated sender identity.

Do not report row-level prevalence or independent-campaign counts from these quotas. The declared pilot design is group-aware, stratified, deliberately includes rare candidate groups, excludes the dominant group from primary inference, and is not a statistically powered hypothesis test. Future group inclusion probabilities are n/N only under actual uniform sampling within approved strata; future exact-key sampling additionally requires the within-group conditional probability. Actual stratum probabilities and eligibility counts are not present in the console excerpt.

## Decision and next milestone
Retain the Phase H reference grouping. Obtain the original Phase_27_13K_Aggregate.json to reconcile all 19 stratum allocations, candidate certainty coverage and conditional group weights before freezing the plan. Then move to a concrete evidence-readiness checkpoint: confirm dataset-use rights, privacy review, institutional approval/scope as applicable, reviewer access, and pilot budget; finalize the independent reviewer labelbook and adjudication protocol before authorized selection. Do not generate or distribute real message packets without those gates. Independent labels, verified temporal comparisons and H01 URL-domain evidence, detection performance and public release remain unresolved. No public GitHub upload is authorized.
