# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Phase D8.2D.29.1 — Manuscript methods and empirical corpus audit

**Date:** 20 December 2026  
**Status:** Internal manuscript draft; aggregate evidence only; no public release authorization.  
**Evidence level:** Investigator-reported local execution outputs, preserved in Phases 28.2–28.4E and reconciled arithmetically here. This phase does not independently access or rerun the seven raw message corpora.

### 1. Research scope and contribution boundaries

Financial-scam measurement requires defensible evidence units and valid comparisons before any detector evaluation. We audit the structure, dependencies and source-reported label semantics of candidate message corpora associated with Bangladesh, India and Pakistan. We ask (RQ-A) how much nominal corpus size is redundant under exact normalization and coarse template grouping; (RQ-B) how source dependencies and incompatible label vocabularies affect independent evaluation; and (RQ-C) whether country-designated, group-exclusive evaluation and independent review are technically feasible.

These are corpus-audit questions, not the full project research questions concerning pre-authorization visibility, defensive performance, or actual financial harm. The earlier documentary-investigation and prospective artifact-collection streams remain separate. The present results do not establish the prevalence of MFS fraud, provider failures, independent ground truth, national origin or causal effects. An A*-venue submission would require a substantive security-measurement contribution beyond this audit; novelty has not been independently assessed in this synthesis.

### 2. Corpus construction and provenance

Local archive inventory (Phase 28.2) covered eight additional archive-country designations: India, Pakistan, Sri Lanka, Nepal, Afghanistan, Bhutan, Maldives and Myanmar (an explicitly identified regional extension). Bangladesh had a separate Phase 27 audit. Across those eight archives, 145 inventoried members passed integrity checks, 31 row-profile records and 22 possible documentation members were identified. All 28 archive-country file-byte comparisons were reported as zero exact-byte-overlap pairs. This file-level finding neither guarantees message-level independence nor verifies original publishers. The archive inventory contains five distinct candidate labeled message files (19,914 source rows) and six survey files (8,002 source rows); source rows are not necessarily unique respondents or messages. Survey and administrative evidence must not be pooled into the labeled message corpus.

The seven-source corpus analyzed herein includes the two Bangladesh sources (BTTC and FSD), four India-designated sources (IN01–IN04), and one Pakistan-designated source (PK01). Public-source references and rights screening were recorded previously in Phase 28.2; later local byte comparisons and investigator-confirmed authorization permitted offline aggregate processing. The investigation does not independently establish the institutional scope, underlying data-use rights, authorship, authenticity, collection dates, country of origin, or redistribution permission. Source names are archive designations; several corpora include mixed upstream or synthetic material according to earlier documentation. IN01 uses numeric labels whose provisional positive role combines spam/scam; IN02 and IN04 are generic spam/ham sources; IN03 has distinct spam/smishing labels and possible multi-origin material; PK01 is an archive-country-designated fraud/normal/promotion source, not a verified national probability sample. BTTC's spam label does not establish financial fraud. FSD's scam label does not establish verified harm or MFS-specific fraud.

| Source | Source rows | Exact groups | Typed coarse groups |
|---|---:|---:|---:|
| BD_BTTC | 10,283 | 10,262 | 6,897 |
| BD_FSD | 523 | 519 | 517 |
| IN01 | 3,787 | 3,558 | 3,536 |
| IN02 | 2,272 | 2,261 | 2,173 |
| IN03 | 5,971 | 5,831 | 5,723 |
| IN04 | 2,267 | 2,053 | 1,987 |
| PK01 | 5,617 | 4,892 | 4,683 |
| Sum of source counts | 30,720 | 29,376 | 25,516 |
| Global union (nonempty) | 30,719 nonempty rows | 23,752 | 19,966 |

### 3. Measurement methods

**Exact keys.** Normalize each text using Unicode NFKC, Unicode case-folding, whitespace splitting and rejoining with one space. Nonempty normalized text defines an exact group. A single blank was omitted from normalization-based group comparisons, but retained in the source-row count. Different raw texts can normalize to the same key; this is not raw-byte identity.

**Typed templates.** On exact-normalized text, identify URL spans using the scheme/www alternative and digit runs with Unicode digit matching. Preserve ordered literal spans, and replace the identified spans with typed URL and NUMBER tokens distinct from literal strings. This is a deterministic syntactic grouping rule rather than a campaign identifier. It can merge semantically unrelated variants or miss translated, paraphrased, obfuscated or different-script equivalents. Phase 27.13J showed sensitivity to numeric masking: a large BTTC group consisted of 2,174 distinct exact keys, all containing digits outside URL spans; preserving numbers separated that group. This motivates reporting both grouping rules rather than claiming that coarse equivalence proves same campaign.

**Overlap.** For each unordered source pair, compute cardinality of the intersection of normalized-key sets; report directional containment as intersection divided by the reference source's distinct-key count. Compute global union and membership multiplicities directly (Phase 28.3I). Pairwise sums are pair incidences; a key occurring in three sources contributes three pair incidences. Membership excess is the sum of per-source distinct keys minus the global distinct count. Row-level duplicate excess is nonempty source rows minus the global exact-key union; it is not the proportion of rows belonging to repeated groups. All comparisons use the preserved offline local data; no live links were visited as part of this consolidation.

**Reported roles.** Preserve native labels and map them, source by source, to five provisional roles: nonspam/normal, promotion, generic spam, explicit fraud/smishing candidate, and mixed spam/scam candidate. Mapping is in Table 4. The numeric IN01 positive role remains mixed; never equate generic spam with fraud. Source-label string mismatch is not semantic disagreement. Roles are not adjudicated labels or proof of authentic scam behavior. Quarantine exact keys with multiple mapped reported roles for the proposed common-role review frame.

**Country-exclusive holdout design.** Derive archive-country ownership of each typed coarse group on the complete corpus before attrition. Remove multi-role exact groups first, then any remaining exact key whose coarse group spans archive countries. This order makes attrition exclusive while avoiding a leakage artifact created by deleting problematic members before ownership computation. Within each country, collapse duplicate exact keys; keep only groups whose retained members have one reported role for the proposed primary frame. “Pure” only describes the retained members; excluded original members can carry other roles. Country-exclusive ownership means source partition design, not verified geographic origin.

### 4. Actual aggregate findings

#### 4.1 Nominal size overstates distinct evidence

The 30,720 input records contain 30,719 nonempty records and 23,752 global distinct exact keys. The duplicate excess is 6,967 (22.68% of nonempty records), decomposed into 1,343 within-source excess records and 5,624 excess source memberships. The typed-template union has 19,966 distinct groups, versus 25,516 summed source memberships.

Across all seven sources, 5,452 exact keys (22.95% of the distinct exact union) appear in more than one source: 5,280 occur in two, 172 in three. Exactly two normalized keys occur in BD_FSD/IN01/IN03; 170 occur in IN01/IN03/PK01. No exact key occurs in four or more sources. Pairwise intersection counts sum to 5,796 and must not be interpreted as 5,796 distinct replicated keys. The corresponding coarse-template union comprises 14,594 single-source, 5,194 two-source, and 178 three-source keys. These are measured corpus relationships rather than inferred upstream copying directions.

#### 4.2 Source independence cannot be assumed

All 21 possible source pairs were compared. Six pairs had positive intersections. IN02 and IN04 share 2,052 exact keys, or 99.95% of IN04's exact groups and 90.76% of IN02's. IN01 and IN03 share 3,279 exact keys, or 92.16% of IN01's exact groups and 56.23% of IN03's. Other positive exact intersections include BD_FSD/IN01 (2), BD_FSD/IN03 (2), IN01/PK01 (174), and IN03/PK01 (287). These relationships indicate possible leakage if these datasets are assigned as independent train/test sources. A zero intersection is evidence only under the specified rule, not proof of independent collection. No corpus was silently removed.

![Directional exact containment](figures/Figure_1_Exact_Containment.png)

**Figure 1.** The cell is the percentage of the row source's exact keys also present in the column source; the diagonal is omitted. Directional denominators differ; zero values denote no exact overlap under the fixed normalizer. Numbers reflect reported local aggregate audits and arithmetic checks.

#### 4.3 Label-vocabulary mismatch is distinct from role inconsistency

Of 5,796 shared-exact-key pair incidences, 3,742 have different literal source-label sets. Among those, 3,011 (80.46%) have equal provisional role sets. At the pair-incidence level, 729 role-set pairs are disjoint and 2 intersect but differ. Globally, 588 exact keys (2.48% of the exact-key union) have multiple provisional roles; 3 contain both the normal and explicit-candidate roles. These quantities identify review priorities, not labeling error rates. A crosswalk cannot resolve ambiguous messages, establish positive authenticity, or independently validate negative controls.

#### 4.4 A cross-country grouped evaluation is structurally feasible, not validated

Of 23,752 exact keys, 588 are multi-role. Across the complete corpus, 297 coarse groups span archive countries and contain 324 exact keys; 122 of those were already excluded for multiple roles, so the additional country-shared attrition is 202. The country-exclusive single-role pool is 22,962 exact keys (96.67% of the global exact union), in 19,238 coarse groups.

| Archive country | Eligible exact | Eligible coarse | Normal (reported exact) | Explicit candidate (reported exact) |
|---|---:|---:|---:|---:|
| Bangladesh | 10,778 | 7,411 | 4,105 | 309 |
| India | 7,589 | 7,440 | 6,199 | 257 |
| Pakistan | 4,595 | 4,387 | 2,335 | 1,083 |

These are the two reported roles supported by every country. Promotion, generic spam and mixed spam/scam are retained as distinct roles in Table 5; they are not interchangeable negatives or positives.

| Hypothetical held-out archive country | Development exact keys | Test exact keys | Exact/coarse crossings |
|---|---:|---:|---:|
| Bangladesh | 12,184 | 10,778 | 0 / 0 |
| India | 15,373 | 7,589 | 0 / 0 |
| Pakistan | 18,367 | 4,595 | 0 / 0 |

The zero crossings are by construction under the stated exclusion/grouping rule, not a detector result or proof of no unobserved leakage. No actual train/test assignments or trained model are created by this work.

#### 4.5 Independent-review frame is measurable; annotation is not authorized

Removing 23 mixed retained coarse groups eliminates 79 further exact members, leaving 22,883 exact members in 19,215 pure retained coarse groups across all five roles. Restricting to the two common roles yields 14,253 retained exact members in 11,577 coarse groups. The earlier conservative capacity bounds are now reconciled to exact aggregate support.

| Archive country | Normal coarse groups | Explicit-candidate coarse groups | Proposed total groups |
|---|---:|---:|---:|
| Bangladesh | 1,672 | 309 | 40 |
| India | 6,185 | 200 | 40 |
| Pakistan | 2,335 | 876 | 40 |

![Exact-group eligibility and proposed frame](figures/Figure_2_Frame_Attrition.png)

**Figure 2.** Counts of distinct exact groups remaining under successive filters; the first two exclusions are disjoint by design. The final bar is the frame, not a drawn sample. The proposed quota is 20 coarse groups per country and reported role (120 groups, 240 initial independent ratings if one exact member per group receives two ratings). Quota availability does not establish representativeness, adequate statistical power or participant authorization.

### 5. Validity, ethics and reproducibility

- **Construct validity:** reported fraud/smishing and nonspam/normal are provisional labels, not independently confirmed financial harm or legitimate control behavior. Keyword hits do not establish MFS specificity. Future coding should distinguish explicit financial fraud mechanisms, payment relevance, evidence sufficiency, and pre-harm observability; insufficient evidence is a valid outcome.
- **Internal validity:** exact/coarse grouping mitigates specified leakage, not paraphrase, translation, common upstream or common collection infrastructure. Numeric template masking can over-merge; analyze alternative normalization and stricter lineage exclusions as sensitivity checks.
- **External validity:** archive-country labels are not verified geographic origins. Dataset language, upstream source, acquisition time, duplication and role composition are confounders. No national prevalence or causal cross-country comparison is supported. The five remaining South Asian archive designations and Myanmar are not scored as experimental message-test countries.
- **Statistical validity:** the pilot has unequal stratum sampling fractions, often small group sizes, and intentionally balanced rather than natural class frequencies. A 120-group budget is a proposed feasibility mechanism, not a powered detector evaluation. Confidence intervals must respect sampling units, scope, and within-group dependence.
- **Evidence and privacy:** do not redistribute raw SMS, URL lists, phone numbers, reviewer identities, private authorizations or group keys. All aggregate tables use opaque source codes. This internal draft is not approved for public GitHub release.
- **Reproducibility:** archived summaries, input SHA-256 ledger, a table/figure regeneration script and a package manifest are included. Reproduced arithmetic checks are not an independent verification of the raw datasets. Earlier raw-data audits run on the investigator's laptop under the recorded limited offline authorization.

### 6. Status and next work

Phase 28.4E reports 71 candidate filenames in 14 Phase 27 directories. Phase 27.14.2 reported 124 synthetic review pairs and 248 synthetic initial decisions; no actual sample, packets or metrics. The blank 15-row administrative custodian template hash matched the reference. Neither a blank template nor a filename search establishes absence of separately stored prior samples/calibration files. Explicit pilot approval, independent annotation scope, reviewer/adjudicator availability, and resolution of other prior selections remain pending. Therefore this phase ends at aggregate synthesis. See the proposed analysis plan for methods work that can continue without drawing any actual records.

**No new gold labels, actual sample, reviewer assignments, training, detector metrics, or release authorization.**
