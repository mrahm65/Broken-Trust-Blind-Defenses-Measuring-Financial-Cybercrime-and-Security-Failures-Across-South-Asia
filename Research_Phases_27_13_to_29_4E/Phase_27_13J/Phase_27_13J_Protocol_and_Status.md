# Phase D8.2D.27.13J — Dominant Template-Group and Normalization Sensitivity Audit

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Status:** IMPLEMENTED; SYNTHETIC TESTS PASSED; LOCAL REAL-DATA AUDIT PENDING  
**Classification:** Restricted internal; no public release.

## 1. Motivation and research question

Phase 27.13I identified a single Phase H coarse key containing 2,174 BTTC ham-labeled rows (55.6865% of 3,904 BTTC ham rows; these rows alone account for 20.1185% of the 10,806-row pooled corpus). Other source labels may share this key; the existing aggregate does not establish its total group size or number of distinct exact messages. A coarse grouping may be excessive because the rule masks both URL strings and digit runs. It may also be appropriately grouping templated communications. Neither conclusion follows simply from group size.

Research question: How sensitive are measured template concentration and cross-partition group overlap to deterministic refinements of the existing coarse grouping, without changing the selection frame, labels or upstream byte inputs?

## 2. Inputs and reconciliation

Use only the FSD and BTTC ZIP archives already present locally. Phase F researcher-reported publisher CSV comparison was an exact byte match for both. The new script pins the same archive digests and canonical CSV digests, retains the Phase E and G implementation unchanged, and checks the exact count tuple:
- Full corpus: 10,806 rows, 10,781 normalized exact keys, 7,326 coarse keys.
- Locked keyword selection: 441 rows, 438 normalized exact keys, 361 coarse keys.
- Expanded selection: 452 rows, 449 normalized exact keys, 370 coarse keys.

Locate the largest coarse key by its count within **BTTC ham** (not by global size). Require the maximum to be exactly 2,174 and unique. If tied, the audit blocks rather than selecting an arbitrary key; aggregate tie count remains available. Profile all source-label rows sharing that key as well as the target stratum alone. Do not assume that there are only 2,174 rows in the entire key.

Observed source labels are publisher-reported, not independently adjudicated gold labels. The FSD scam stratum still has only two candidate rows, so template refinement cannot create new independent positives.

## 3. Prespecified grouping rules

Phase E exact normalization (Unicode NFKC, case folding and whitespace collapse) remains fixed. Phase H coarse family masks the recognized URL strings, then digit runs, and collapses whitespace. Phase J varies the masking layer, not the original Unicode/case normalization. All five alternatives retain the existing Phase H key as a parent, so none merges two reference groups. Alternative typed-token representations keep literal spans and spacings; they are not a pure one-factor recreation of the old regex pipeline.

| Rule | Definition |
|---|---|
| reference | Unchanged Phase H coarse key |
| typed_both | Typed URL and digit-run tokens; preserve literal spans and spacing |
| preserve_urls | Keep complete matched URL spans, mask digit runs outside URLs |
| preserve_numbers | Mask matched URLs, preserve digit runs outside recognized URLs |
| preserve_digit_lengths | Mask matched URLs and retain length (not value) of outside-URL digit runs |
| exact | Retain Phase E normalized exact message key |

The URL pattern and digit regex are lexical approximations, not verified artifact extraction. Digits inside recognized URLs are treated as part of the URL, not independent numeric tokens in the typed alternatives. Tuple-typed tokens avoid conflating arbitrary literal text with a masking token. All keys, messages and assignments remain in process memory. No templates, URLs, messages, row locators, or message-level hashes appear in the output.

## 4. Aggregate measures

For all rows, locked candidates, and expanded candidates separately:
- Group count, singleton groups, largest group row count and share.
- Number of groups with more than one exact key.
- Cross-source group mixing and within-source label mixing (not proven mislabels).
- Distinct groups and largest group per source-label stratum, and whether each stratum has at least three groups (necessary, not sufficient, for three nonempty partitions).
- Number of reference groups structurally subdivided by each rule.
- Within-group unordered row-pair counts; reference-pair separation rate; within-variant pairs linking distinct exact keys. For a group of n rows, unordered pairs = n(n-1)/2. Pair rates weight large groups heavily and are not independent observations.
- Fixed-seed 70/15/15 hash simulations report only counts, exact crossings, variant crossings and reference crossings. The reference uses the Phase G/H baseline seed and key. Alternative keys have different deterministic hashes, so partition-count differences are not solely a grouping effect. These are not a rerun of Phase H optimization, new experimental splits or measurements of detection efficacy.

For the dominant reference group additionally report full source-label composition, distinct exact keys, maximum exact-key multiplicity, locked/expanded row counts, allow-listed channel and annotation-process counts, and recognized mask-token presence. Each refinement is evaluated for the entire group and its BTTC ham subset. Empty strata yield null rates rather than invented zeros.

## 5. Inference and decision criteria

If the key contains one/few exact messages, report concentrated exact duplicates. If it contains many distinct exact keys, report grouping sensitivity and which refinements separate its rows. Neither outcome, nor a finer group's improved balance, supports relaxing the reference leakage barrier without semantic/provenance review. A reference crossing under an alternative hash simulation demonstrates vulnerability to the original grouping rule, not proven real campaign leakage; a zero count is not a guarantee against paraphrases or true campaign overlap.

Retain the reference as the conservative sensitivity bound. Do not select any finer rule as the final evaluation split from these counts alone. No messages, labels or assignments are exported for blinded adjudication. Human review remains deferred. Rights/privacy clearance, independent adjudication, authentic comparison controls, temporal observation verification, H01 URL-domain experiment, detector training, performance and public release remain separate unresolved gates.

## 6. Execution

Use README_FIRST.md on the Windows laptop. Seventeen synthetic tests passed in the authoring environment. These tests exercise deterministic keys, refinement, pair accounting, tie handling, crossing checks, local integrity and no-content output. They are not results on the real datasets. The actual Phase J results must be produced locally. Share only the resulting restricted aggregate, subject to your research data policy.
