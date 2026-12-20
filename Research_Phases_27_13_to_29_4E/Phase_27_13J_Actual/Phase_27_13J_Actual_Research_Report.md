# Phase D8.2D.27.13J — Actual research report
**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal; no public release.

## Evidence and status
The researcher ran the supplied Phase J package on the Windows laptop. All 17 synthetic tests passed locally, followed by the actual audit status AGGREGATE_TEMPLATE_SENSITIVITY_COMPLETE. The successful status implies the pinned input integrity, frame reconciliation and unique maximum gates in the supplied program were satisfied. The actual console reports the complete dominant key, six rule summaries and all 18 rule-view summaries. This document transcribes and analyzes those reported results; the original full Phase_27_13J_Aggregate.json has not yet been received or independently checked. No raw-record rerun was performed here.

## 1. Dominant template group
The unique maximum within BTTC ham has 2,174 rows, accounting for 55.6865% of the 3,904 BTTC ham rows and 20.1185% of the full 10,806-row frame. The complete key contains exactly these 2,174 rows, all BTTC ham. Each has a distinct normalized exact key. Thus there are no normalized exact duplicate pairs within this dominant group, despite its coarse-key concentration. The displayed token indicators identify 2,174 rows with outside-URL digit runs and zero with recognized URLs. Typed masking and preserving URLs each retain a single group; preserving outside-URL numerical values separates every row. The evidence identifies digit-run masking as the main source of this specific grouping concentration, not URL masking. It does not identify the meanings of the numbers, the validity of ham labels, or whether messages reflect independent communications. A common textual skeleton could plausibly represent related communications or a generic pattern; this distinction requires semantic and provenance evidence.

| Rule | Subgroups | Largest subgroup | Reference-pair separation |
|---|---:|---:|---:|
| reference | 1 | 2,174 | 0.0000% |
| typed_both | 1 | 2,174 | 0.0000% |
| preserve_urls | 1 | 2,174 | 0.0000% |
| preserve_numbers | 2,174 | 1 | 100.0000% |
| preserve_digit_lengths | 10 | 1,130 | 62.4481% |
| exact | 2,174 | 1 | 100.0000% |

The original key has 2,362,051 unordered within-group row pairs, all linking distinct exact keys. Retaining digit-run lengths yields ten subgroups, with the largest holding 1,130 rows (51.9779% of the original key) and separates 62.4481% of reference pairs. The remaining pair concentration is not equivalent to a count of independent campaigns. The pair percentages are taken from rounded console values; exact subgroup-size distributions and unrounded pair counts are not available in this transcript.

## 2. Full-corpus and candidate sensitivity
The following rows show the number of groups and original Phase H reference groups crossing fixed-seed simulated hash partitions. Each alternative refines the reference key, and exact groups are kept intact by construction. Zero reference crossings under the reference rule is a designed property, not an empirical guarantee of no real-world leakage.

| Rule | All groups | All reference crossings | Locked groups | Locked crossings | Expanded groups | Expanded crossings |
|---|---:|---:|---:|---:|---:|---:|
| reference | 7,326 | 0 | 361 | 0 | 370 | 0 |
| typed_both | 7,414 | 36 | 361 | 0 | 372 | 1 |
| preserve_urls | 7,429 | 40 | 361 | 0 | 372 | 1 |
| preserve_numbers | 10,770 | 314 | 438 | 23 | 449 | 24 |
| preserve_digit_lengths | 7,739 | 141 | 382 | 8 | 393 | 8 |
| exact | 10,781 | 331 | 438 | 21 | 449 | 21 |

The full corpus grows from 7,326 reference groups to 10,781 exact groups, and the largest group falls from 2,174 to 3 rows. In the candidate frames, the largest reference group is eight rows. Exact-only grouping yields 21 original-reference crossings in each keyword frame; preserving numbers yields 23 locked and 24 expanded crossings. Therefore an exact-only split can separate messages that are still considered related under the conservative reference normalization. The alternatives use different deterministic hash keys, so differences in crossing counts reflect both subdivision and hash assignment. These are not Phase H optimized partitions or performance comparisons. Crossing counts are counts of reference groups touching multiple simulated partitions, not confirmed campaign leaks or counts of exposed rows.

## 3. Design decisions and next milestone
Retain Phase H grouping as the conservative leakage-control reference (not automatically as a final benchmark). Preserve the exact and alternate grouping results as sensitivity evidence. Do not treat 2,174 distinct exact keys as 2,174 independent campaigns or classify masked messages as false positives merely because they coalesce. Do not optimize a grouping rule to produce favorable detection metrics. The earlier FSD scam candidate shortage and absence of verified time-matched comparison data persist.

The full original Phase J aggregate is needed to reconcile detailed source-label support, pair counts, dominant-group metadata and candidate membership. Next proposed step, after aggregate reconciliation: Phase D8.2D.27.13K — Group-Aware Annotation Sampling and Evidence Readiness. Construct an aggregate-only pilot sampling plan stratified by source label, channel, candidate status and reference-group concentration; retain a non-keyword comparison frame; avoid raw reviewer packets until rights/privacy clearance and independent reviewers are available. No labels, detector performance metrics, human-subject results, H01 temporal performance or public release authorization are created by this work.
