# Phase D8.2D.27.13G — Candidate-Selection Sensitivity and Leakage-Controlled Evaluation Readiness

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence baseline and scope
The researcher reported both canonical CSVs byte-identical to newly downloaded reported publisher copies in Phase 27.13F. The exact release hashes and prior row checks are reused unchanged; there is no new independent download in this phase. FSD (523 rows) and BTTC (10,283 rows) previously supplied 441 keyword-matched rows, 438 exact normalized groups, 361 coarse sensitivity groups. These are provisional, not verified scams. Human adjudication is deferred; this phase performs a local aggregate-only audit on already held data where permitted by the researcher's institutional/data-use conditions. If those conditions do not permit aggregate analysis, do not execute before obtaining clearance.

## 1. Selection robustness
The inherited Phase 27.13E normalization and regex keyword check form the locked reference cohort. The exploratory alternative takes the union of that cohort and prespecified literal alias matches with Unicode letter/mark/number/connector-aware boundaries. Alternative aliases are deliberately limited to plausible spelling variants, not an exhaustive or officially verified brand registry; common lexical words may be ambiguous. The alternative is tested only as sensitivity; it cannot validate the meaning of a brand reference or measure precision or recall. New-only group counts are explicitly distinguished from the full expanded union. Brand counts are incidences, not additive totals. No source label is converted into a gold fraud label.

For each source, each original source-label class and each allowed channel/annotation-process category, report denominators, locked and expanded row counts and fraction selected, and expansion-only rows. Source metadata categories are preserved; unavailable fields remain absent. Metadata outside the safe allowlist is reported as an unspecified category, not leaked. Counts exclude blank normalized text, if any; compare the per-source total versus nonblank rows in the integrity report. Exact and coarse group sizes are measured in-memory; no fingerprints, URLs, per-row locators or raw texts are exported.

## 2. Partition leakage simulations (not model evaluation)
Simulate three deterministic hash-bucket schemes over all nonblank records, target 70/15/15 with a fixed public seed. Each strategy is applied on the full two-corpus pool so any matching group in a noncandidate record is not automatically placed in another partition.
- row_random: deterministic hash of source and row ordinal, a row-level naive comparison.
- exact_group: deterministic hash of exact normalized text, co-locating exact duplicates.
- coarse_group: deterministic hash of the historical coarse key, which masks numeric sequences and URLs. Co-locates exact-normalized duplicates and coarse matches.

Report distinct exact/coarse groups spanning multiple partitions and realized row counts by preserved source label, plus candidate-specific crossing counts. Counts are descriptive group leakage diagnostics, not detection performance. Exact/coarse hash grouping is not a guarantee against semantic duplicates, template families with other variable fields, shared upstream lineage, or real campaign leakage. No temporal claim is possible because prior audit lacks reliable collection timestamps. Split ratios and small class composition can be unstable; outputs are simulations only, not a frozen final benchmark or assigned fold files.

## 3. Decision rule and next milestone
Freeze the prior 438 exact groups as a documented provisional reference frame, not definitive dataset membership. Report any alias expansion separately; no auto-relabeling or deletion. Inspect measured class selection rates and grouping feasibility. If coarse grouping yields zero crossing groups, it validates only that grouping rule in the simulation. Subsequent work will need independent evidence-grounded labels, a sampling design covering non-keyword controls, privacy clearance, provenance controls, source-aware holdout logic and reliable timestamps before defensible detection accuracy or pre-harm claims. Treat FSD and BTTC distinct source taxonomies; no binary collapse of BTTC spam to true financial scam.

## 4. Status
- Verified publisher-copy comparison inherited from researcher-reported Phase 27.13F output.
- Local aggregate audit implementation and 13 synthetic unit tests completed.
- Actual Phase 27.13G statistics: pending real run on researcher laptop; no fabricated counts.
- Human review deferred; no private locator map, review packets, gold labels, model training, detector metrics or public release.
- No change to H01 historical URL-domain experiment, which remains blocked by verified temporal ground truth and comparison-data needs.
