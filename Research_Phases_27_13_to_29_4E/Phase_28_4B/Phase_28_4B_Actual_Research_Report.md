# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.4B — Country-aware holdout support and leakage feasibility

Date: December 20, 2026  
Classification: RESTRICTED INTERNAL AGGREGATE  
Evidence: researcher-pasted actual laptop console output, transcribed and arithmetically reconciled with prior Phase 28.4A and 28.3I aggregates. This report did not separately reprocess the raw corpus.

### 1. Actual outcome

The authorized seven-source audit returned COUNTRY_HOLDOUT_SUPPORT_FEASIBILITY_COMPLETE. Previous aggregates reconciled. The audit's normalizations and source-role crosswalk are unchanged. Counts concern Bangladesh-, India- and Pakistan-designated source archives, not verified message origin, victims, or incident locations. The other countries in the research scope are not included in this message-corpus evaluation frame.

| Measure | Count |
|---|---:|
| Global exact normalized groups | 23,752 |
| Global typed coarse groups | 19,966 |
| Cross-country coarse groups | 297 |
| Exact groups within cross-country coarse groups | 324 |
| Multiple reported-role exact groups excluded first | 588 |
| Additional single-role exact groups excluded for cross-country coarse membership | 202 |
| Retained country-exclusive single-role exact groups | 22,962 |
| Retained coarse groups | 19,238 |

The exact-group attrition is 790 (3.33%); 96.67% are retained. Exclusions are disjoint by priority: 588 + 202 + 22,962 = 23,752. Of the 324 exact groups in cross-country coarse families, 122 were already excluded by multiple-role status, so counting all 324 as an additional exclusion would double-count 122. Of the 19,966 coarse groups, 297 are cross-country and 431 other country-exclusive coarse groups have no retained exact members; 19,238 remain. Cross-country ownership is evaluated on the complete frame before role exclusions.

### 2. Eligible country support

| Archive designation | Exact groups | Coarse groups | Mixed-role retained coarse groups |
|---|---:|---:|---:|
| Bangladesh | 10,778 | 7,411 | 17 |
| India | 7,589 | 7,440 | 6 |
| Pakistan | 4,595 | 4,387 | 0 |
| Total | 22,962 | 19,238 | 23 |

Coarse counts are smaller than exact counts because some distinct exact messages share typed templates. Mixed-role coarse groups contain multiple different reported roles among retained single-role exact members; they are not the same as the 588 excluded exact groups. Coarse role support can count one coarse group in more than one role column and is consequently nonexclusive.

### 3. Role support and task selection

| Reported role | Bangladesh exact | India exact | Pakistan exact | Total exact |
|---|---:|---:|---:|---:|
| Nonspam/normal | 4,105 | 6,199 | 2,335 | 12,639 |
| Promotion | 3,692 | 0 | 1,177 | 4,869 |
| Generic spam | 2,672 | 1,033 | 0 | 3,705 |
| Explicit fraud/smishing candidate | 309 | 257 | 1,083 | 1,649 |
| Mixed spam/scam candidate | 0 | 100 | 0 | 100 |

Compared with 28.4A's global single-role counts, cross-country exclusions remove 171 normal, 4 promotion, 1 spam, 25 explicit candidate and 1 mixed candidate exact groups (202 total).

Only two roles have nonzero support in every country: reported normal/nonspam and explicit fraud/smishing candidate. A common five-role held-out-country task does not have complete class support. India lacks promotion; Pakistan lacks generic spam; the mixed spam/scam role only occurs in India. These absences are properties of dataset collection and role definitions, not prevalence estimates. Treat other roles as separate challenge strata in a future design, not as automatically benign or malicious.

A two-role *review sampling contrast* is supported: 14,288 single-role exact groups, of which 1,649 are explicit candidates. The Pakistani archive contributes 1,083 of these explicit candidates (65.68%); equal weighting of rows or exact groups will therefore emphasize its source. The source-labelled contrast is not an independently verified binary fraud-detection endpoint. In particular, normal/ham does not mean a verified benign or time-matched control, and explicit fraud/smishing does not establish financial or MFS fraud. Pakistan has only one source in this frame, so archive country, source, collection procedure, and possible language differences are confounded.

### 4. Hypothetical holdout support

| Held-out archive country | Development exact | Test exact | Development coarse | Test coarse | Exact crossings | Coarse crossings |
|---|---:|---:|---:|---:|---:|---:|
| Bangladesh | 12,184 | 10,778 | 11,827 | 7,411 | 0 | 0 |
| India | 15,373 | 7,589 | 11,798 | 7,440 | 0 | 0 |
| Pakistan | 18,367 | 4,595 | 14,851 | 4,387 | 0 | 0 |

Each development/test pair reconciles to the retained country-exclusive frame. Zero exact and coarse key crossings follow from the conservative ownership and exclusion rules. This is not evidence of zero campaign, semantic near-duplicate, source-process, or temporal leakage; no actual experimental assignments were saved. The exact candidate role has test support of 309, 257, and 1,083 exact groups, with 309, 204, and 876 nonexclusive coarse groups respectively. Country-exclusive coarse support, rather than raw rows, is the more relevant starting point for pilot planning.

### 5. Research decision and limitations

Do not train a cross-country detector on the provisional role crosswalk as if it were ground truth. Prioritize independent MFS relevance and evidence sufficiency annotation, then define a defensible task and appropriate matched controls. The proposed Phase 28.4C supports a balanced feasibility review of 120 distinct retained coarse groups (20 per country and each of the two shared roles). This number is a proposed practical annotation budget, not a statistically powered detector evaluation. The aggregate bounds suffice to establish proposed capacity without another raw message processing pass; exact eligible group membership must be reconstructed and checked prior to any authorized draw. The proposed pilot is separate from the earlier 119-group Bangladesh sampling plan; prior sample overlap must be addressed before treating pilots as independent.

Eight synthetic feasibility tests passed on the researcher's laptop. The supplied actual run reports zero independent gold labels, no samples, no exported split assignments, no training, no detection metrics, and no public release authorization. All files remain restricted internal aggregate material. No GitHub release is included.
