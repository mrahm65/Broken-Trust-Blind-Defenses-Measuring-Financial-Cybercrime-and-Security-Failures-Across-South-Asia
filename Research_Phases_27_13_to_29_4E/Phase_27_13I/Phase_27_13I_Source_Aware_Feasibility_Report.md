# Phase D8.2D.27.13I — Source-aware experimental feasibility and holdout assessment

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal.

## Evidence and execution
Analyzed the full researcher-supplied Phase 27.13H JSON, reconciling every strategy's per-stratum partition counts with its balance summary, preserving the original data-source label definitions. The reported canonical CSV hashes and all frame counts matched the earlier local audit. Local refinement started from greedy and accepted 18 whole-key moves over two passes, with objective 0.0140551525 and zero measured exact/coarse crossings. The full input aggregate is copied without modification and its SHA-256 is recorded. This is independent analysis of aggregate output, not a new rerun or independent observation of the raw datasets. The earlier Phase 27.13E/27.13G researcher-supplied aggregate outputs provide cross-source overlap and baseline candidate-frame evidence.

## 1. Refined source-label support (expanded exploratory candidates only)
| Source | Source label | Train | Validation | Test | Total |
|---|---|---:|---:|---:|---:|
| BTTC | ham | 12 | 3 | 2 | 17 |
| BTTC | promo | 210 | 44 | 46 | 300 |
| BTTC | spam | 88 | 18 | 19 | 125 |
| FSD | ham | 6 | 1 | 1 | 8 |
| FSD | scam | 2 | 0 | 0 | 2 |

The FSD scam-labeled candidate stratum is the only empty validation/test source-label stratum of the expanded and locked frames. It has two distinct coarse keys, which cannot occupy three partitions. Refined assignment puts both in training. This makes an FSD within-source MFS-candidate scam test impossible under this particular assignment and all three strata nonempty infeasible. No source labels are gold truth. BTTC's spam class is broader than financial fraud; promo is not a verified benign class. BTTC ham test has only two keyword-matched rows, so even the support of that class is very thin. A three-way split of the full source corpus does not resolve these candidate-level issues.

## 2. Dominant coarse key — material grouping sensitivity
A single coarse key includes 2,174 BTTC ham rows, or 55.6865% of that source-label stratum. These rows alone are 20.1185% of the pooled 10,806 rows. The key may contain additional source-label rows (not reported in the aggregate). Baseline BTTC ham train/validation/test allocations are 1,256/2,423/225; refined allocations are 2,733/586/585. Since an intact key has 2,174 ham rows, its allocation to validation in baseline and to training in refined is logically implied by these counts, even though exact assignment memberships were not included. The actual reason for its size is unknown. Numeric/URL masking can merge unrelated standardized messages; a coarse match cannot prove a shared campaign, authentic sender, or common criminal operator. A dedicated aggregate sensitivity audit should examine the number of distinct exact keys within the dominant group and alternative deterministic grouping rules, without exporting raw texts, identifiers or template content. Retain the existing group rule and counts as reference, and never weaken leakage protections merely to attain target ratios.

## 3. Source holdout assessment
Prior Phase 27.13E aggregate reported zero full-corpus cross-source exact and coarse groups between FSD and BTTC. Phase 27.13G likewise reported zero cross-source groups for both candidate frames. Based on those measured rules, leaving an entire source out is **structurally feasible** without measured cross-source key overlap; no source holdout performance experiment was executed here. Source holdout does not establish absence of paraphrase, shared upstream provenance, semantic duplicates or campaign overlap. There are only two measured source datasets, not an independent sample of South Asian providers or countries.

| Held-out source | All rows | Locked rows | Expanded rows | Expanded original source labels |
|---|---:|---:|---:|---|
| FSD | 523 | 10 | 10 | 8 ham; 2 scam |
| BTTC | 10,283 | 431 | 442 | 17 ham; 300 promo; 125 spam |

Holding FSD out from BTTC leaves only 10 keyword candidates and two scam-labeled rows; training on FSD before testing BTTC also has only 10 keyword candidates. A quantitative cross-source MFS evaluation lacks adequate independently adjudicated positives and negatives, comparable labels and a representative sampling frame. Whole-source holdout counts describe support only. No collapse of FSD scam and BTTC spam or of ham/promo into a fraud/no-fraud target is justified.

## 4. Defensible design decision and next milestone
Do not freeze the refined split as a final experimental benchmark. Retain it as a feasibility result. The collected message sources support exploratory text/data-quality analysis and provisional sampling-frame construction; a verified MFS fraud evaluation requires independent source-grounded relevance and intent labels, genuine comparison examples including non-keyword controls, source-specific privacy/rights clearance, and a group-aware design. Historical timestamp and pre-harm claims remain unsupported; H01 URL-domain experiment is still distinct and blocked. The work is Bangladesh-focused; do not infer South Asian generalization solely from two text sources.

Next research milestone: D8.2D.27.13J — Dominant Template-Group and Normalization Sensitivity Audit. Start with the 2,174-row ham key using aggregate-only local analysis; compare exact and alternate coarse keys, document largest group sizes and cross-source/exact-label mixing under candidate grouping, and quantify whether generic masking has collapsed many distinct messages. Human review remains deferred. No new gold labels, training, performance metrics or public release.
