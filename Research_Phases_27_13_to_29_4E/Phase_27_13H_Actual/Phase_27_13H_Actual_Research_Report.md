# Phase D8.2D.27.13H — Actual group-constrained partition optimization results

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence
The researcher pasted the Windows console summary showing 13/13 tests passed, AGGREGATE_BALANCE_SIMULATION_COMPLETE, 10,806 source rows, and 7,326 coarse keys. The accepted run indicates the prior local input gates passed. The console contains three strategy summaries and the filtered sparse support list. It does not include the full source-label partition counts, largest-key support inventory, or refinement move/pass diagnostics from the full JSON. This supplement transcribes only the reported output and computes transparent ratios; the assistant has not independently rerun the original datasets. Full aggregate output is located on the laptop at the path reported in the transcript: Actual_Audit_20261219_181423/Phase_27_13H_Aggregate.json. Retain it locally and supply it for an exact detailed assessment.

## Strategy comparison
| Strategy | Declared imbalance objective | Exact crossings | Coarse crossings |
|---|---:|---:|---:|
| Baseline hash | 0.0596545282 | 0 | 0 |
| Greedy | 0.0141819099 | 0 | 0 |
| Local refinement | 0.0140551525 | 0 | 0 |

The refined method decreases the prespecified normalized squared imbalance objective by 76.4391% versus baseline and 0.8938% versus greedy. This is not an improvement in detection accuracy. Local refinement is best among the three tested objectives, not globally certified. All preserve measured group integrity.

| Tier | Method | Train | Validation | Test | Mean absolute deviation (pp) | Empty stratum-partitions |
|---|---|---:|---:|---:|---:|---:|
| All | Baseline | 6,074 | 3,443 | 1,289 | 7.2705 | 0 |
| All | Refined | 7,565 | 1,622 | 1,619 | 0.0346 | 0 |
| Locked | Baseline | 311 | 57 | 73 | 8.1762 | 1 |
| Locked | Refined | 310 | 66 | 65 | 5.1543 | 2 |
| Expanded | Baseline | 319 | 57 | 76 | 8.2468 | 1 |
| Expanded | Refined | 318 | 66 | 68 | 5.2225 | 2 |
| Expanded-only | Refined | 8 | 0 | 3 | 13.3333 | 2 |

For all 10,806 rows, refined allocation is 70.0074%, 15.0102%, 14.9824%. Worst full-source-label stratum departure drops from 47.0645 percentage points to 0.1613. Locked-candidate mean absolute deviation improves from 8.1762 to 5.1543 pp, but empty locked stratum-partitions increase from one to two. Expanded-only rows comprise 11 exploratory additions, and none are in validation under refinement. These are material tradeoffs, not an unqualified balanced-candidate benchmark. The reported objective explicitly emphasizes all and locked strata, not expansion-only. The full supplied table is required before identifying which additional strata are empty.

## Sparse-class infeasibility
FSD source-label scam within both locked and expanded frames has two rows and two distinct coarse keys. Each intact key can be assigned only to a single partition; therefore three nonempty partitions for this stratum are impossible without new evidence, changing the experimental design, or duplicating data (which is not recommended). This is a necessary-condition infeasibility observation. Other simultaneous support or balance constraints may also be infeasible. No source label is an independently verified fraud incident. Sparse or missing strata must not be masked by large source totals or inflated through oversampling.

## Next phase decision
Phase 27.13H reported aggregate balance simulation is complete. The locally refined split is a strong candidate feasibility design for **full-corpus** source-label balancing only; it is not a final evaluation split. Before moving toward experimental testing, obtain the full local JSON for a source-by-label-by-partition support audit and decide whether to use a distinct external/leave-source-out feasibility design, a pooled descriptive candidate assessment, or defer a three-way candidate-level experiment until adequate independently adjudicated data exists. Do not claim population generalization, a temporal split or zero semantic/campaign leakage. Human adjudication remains deferred. Independent labels, trained models, experimental detection metrics and release authorization remain absent. H01 historical URL-domain experiment remains separately blocked.
