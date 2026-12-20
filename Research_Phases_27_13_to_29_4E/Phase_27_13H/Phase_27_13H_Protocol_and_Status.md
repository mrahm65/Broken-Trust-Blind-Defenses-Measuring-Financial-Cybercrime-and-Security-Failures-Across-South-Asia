# Phase D8.2D.27.13H — Group-Constrained Partition Optimization and Source-Label Balance

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence and research problem
The researcher-executed Phase 27.13G reported 10,806 nonblank rows, 10,781 exact normalized groups and 7,326 coarse groups. Locked frame: 441 rows, 438 exact groups, 361 coarse groups. Expanded exploratory frame: 452 rows, 449 exact groups, 370 coarse groups. The row-level split crossed 11 exact and 306 coarse groups. Exact grouping removed exact crossings but left 336 coarse crossings. Coarse grouping removed measured crossings by construction yet created imbalanced source-label strata. BTTC ham received 225/3,904 (5.76%) test rows under a 15% target. Human review is deferred. These are prior local reported aggregates, not new Phase 27.13H execution results.

## Methods
Reuse the exact pinned archives and inherited Phase 27.13E/G normalizers, literal-selection rules and coarse key. Gate on hashes, source-label counts and all nine Phase 27.13G frame counts. Compare three deterministic group-constrained methods, target 70/15/15:
1. **Baseline hash:** same coarse-key hash scheme and seed as Phase 27.13G.
2. **Greedy:** prioritize groups by largest relative contribution to an objective stratum, then total size, then fixed hash tie order. Assign each whole group to the partition with the smallest incremental objective.
3. **Local refinement:** start from the better objective of baseline and greedy; scan whole groups in deterministic order and accept only objective-decreasing moves for at most eight passes. Stop earlier at a pass with no improving moves. Do not break a group, and do not export assignments.

The prespecified objective sums squared fractional deviations from the 70/15/15 targets. Each of the two nonempty tiers (all rows and locked candidate rows) receives equal total weight; each nonempty dataset plus original source-label stratum in that tier gets equal weight. For a stratum of size N, contributions are proportional to (assigned rows - target rows)^2 / N^2. This makes small strata relevant rather than silently allowing large strata to dominate. The exploratory expanded and expanded-only selections are evaluated after optimization, not optimized directly. This is not an algorithm to infer fraudulent labels. Preserve FSD scam/ham and BTTC spam/ham/promo source-label categories, never collapse them into verified binary truth.

## Outputs
- Exact and coarse crossing counts for each strategy, by verifying all original rows map to one assignment per normalized exact/coarse key; any nonzero crossing fails the invariant.
- Normalized balance objective (descriptive and unitless), realized counts, per-stratum maximum and mean absolute percentage-point deviations, and empty stratum partitions. Report overall, locked, expanded and expanded-only tiers separately; distinguish fractional targets from attainable integer counts.
- Sparse-support audit: for each tier/source/label stratum, count distinct coarse keys, largest key share, and excess of largest key over the largest target. Fewer than three keys makes three nonempty partitions impossible for that stratum; three or more is only a necessary condition, not proof that all simultaneous constraints are feasible.
- Greedy and deterministic local improvement diagnostics, including actual number of moves/passes and starting strategy. The refined solution is guaranteed not to worsen the best of the two starting objectives (checked); global optimality is not certified. Other balancing objectives may yield different solutions.

## Interpretation and limitations
Measured zero exact/coarse crossing is a grouping invariant, not proof of no paraphrase, semantic, campaign-level or upstream-lineage leakage. Target 70/15/15 is a design choice, not an empirical requirement. Optimization on source labels is preliminary split-feasibility engineering, not evaluation on independent truth labels. Some sparsely represented source-label/candidate strata may be impossible to distribute to all partitions (e.g. Phase 27.13G reports only two FSD scam keyword rows). Do not oversample or fabricate to fill missing strata. No partition is an approved final benchmark; no split membership, content, URLs, message fingerprints or per-row identifiers are returned. Since historical collection times are absent, temporal leakage and pre-harm claims cannot be addressed by this simulation. H01 remains a separate blocked historical URL-domain experiment. No reviewer packets, gold labels, models, detector metrics or public release.

## Status
Phase 27.13G supplement installation confirmed by researcher. Phase 27.13H implementation complete; 13 synthetic unit tests passed. Actual dataset run pending. Human review deferred; applicable local data-use conditions still apply.
