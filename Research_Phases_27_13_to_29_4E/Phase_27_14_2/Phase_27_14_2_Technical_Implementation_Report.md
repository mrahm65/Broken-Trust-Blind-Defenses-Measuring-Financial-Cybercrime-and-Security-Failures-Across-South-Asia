# Phase D8.2D.27.14.2 — Controlled Sampling Implementation and Synthetic Validation

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal  
**Status:** Technical implementation and synthetic validation complete. Real draw explicitly deferred by investigator.

## 1. Institutional and operational status
The investigator reported having institutional clearance in chat. Record this as RESEARCHER_REPORTED_CLEARANCE, not as independent verification of an institutional determination or of the scope and conditions. The investigator should keep the approved determination and applicable scope reference privately. Do not upload institutional records, research evidence, reviewer identities, locators or approval logs here or to public GitHub.

The request authorizes this technical implementation and synthetic testing only, explicitly excluding actual sample selection. It is not L8 operational authorization. The approval register carries forward the other outstanding prerequisites (budget, data-use conditions, data protection, roles, labelbook/calibration, sampling and seed custody). All required operational gate evidence and the applicable clearance scope must be recorded before a separate actual execution authorization.

## 2. Preserved frozen design
The original Phase 27.13K aggregate and Phase 27.13L frozen allocation are included unchanged. The original verifier independently reproduces the 19 stratum allocations and checks the pinned aggregate digest, counts, inclusion probabilities and design weights. No recategorization, budget transfer or refinement of reference groups was introduced.

| Pool | Available primary reference groups | Planned selected primary groups |
|---|---:|---:|
| Locked | 361 | 50 |
| Expansion-only | 9 | 9 |
| Nonkeyword | 6,955 | 60 |
| Total primary | 7,325 | 119 |
| Separate dominant diagnostic | 1 | 5 distinct exact keys within that one group |

The five diagnostic keys from the one 2,174-row group are not five independent clusters; all primary design inference excludes them. 124 proposed items, 248 initial individual coding decisions at two reviewers. Source labels and keywords are not independent gold labels.

## 3. Sampling algorithm
Algorithm version D8.2D.27.14.2-HMAC-SHA256-FY-v1:
- Reconstitute pinned global coarse reference groups and nested normalized exact keys. Preserve Phase K category precedence, stratum identity and eligible subsets, including the rare FSD scam-candidate census.
- Reconcile every stratum's group count, row count, exact-key count, eligibility counts and pool co-residence. Reject duplicate row locators, cross-group exact keys, wrong diagnostic frame and inconsistent counts.
- Order groups and keys deterministically by their string keys (Python Unicode code-point ordering). Use JSON-encoded, domain-separated contexts with a 256-bit seed and HMAC-SHA256 counter blocks; rejection sampling avoids modulo bias. Select groups with partial Fisher-Yates without replacement within each stratum. Certainty strata keep all groups. Select one eligible distinct exact key per selected group using separate contexts. Diagnostic uses a distinct context and selects five keys without replacement.
- First-stage probability n/N; second-stage conditional probability 1/M, where M is the eligible distinct exact-key count within the drawn group. Primary key probability n/(N*M); group and key weights N/n and N*M/n. Keep exact rational values. Diagnostic weights are omitted from the primary design.
- Opaque 128-bit IDs derive from a separate 256-bit ID key and selection ordinal via HMAC; check collision. They are not raw-text hashes or source record identifiers. The synthetic demo uses deliberately fixed public demo seeds/keys; never reuse these for actual sampling. Real seeds/ID key must be generated and held locally in approved custody, recorded before outcomes, and not included in reviewer copies.
- The future source adapter includes the prior pinned ZIP and canonical CSV checks, full frame reconciliation, Phase J dominant profile, Phase K plan and Phase L allocation checks; it returns in-memory eligible groups only. It has no command line and was not validated on real dataset bytes in this phase. It must be integrated into an authorized actual-run wrapper with real access controls, private provenance and secure output review later. The core's Python functions are reusable, not a security or institutional approval enforcement mechanism.

For future execution, keep all equivalent eligible record locators as a protected custodian mapping; an approved deterministic representative-selection/minimization rule for duplicate equivalent keys must be finalized before reviewer material generation. No such real evidence representation or packet has been produced. Preserve frozen selection and report missing/insufficient evidence without substitutions.

## 4. Synthetic validation
The artificial fixture contains 10,806 invented row identifiers and 10,781 artificial exact keys in 7,326 reference groups, including a 2,174-key wholly artificial diagnostic group. These reproduce the frozen structural count totals and eligibility strata, not real messages or natural corpus content.

| Check | Synthetic result |
|---|---:|
| Integrated and upstream unit tests | 45 passed |
| Frozen strata | 19 verified |
| Primary selections | 119 |
| Diagnostic selections | 5 |
| Unique exact keys selected | 124 |
| Unique opaque IDs | 124 |
| Primary group-weight sum | 7,325 |
| Duplicate selected primary groups | 0 |
| Cross-group exact-key crossings | 0 |
| Real source files read in demo | 0 |

Tests cover order invariance, deterministic repeatability, changed seed, census support, rational design weights, group and exact overlap checks, count gates, ID blinding, output protection, and reviewer validation/routing. Adapter failure on missing source is tested; no successful real-source reconstruction or real draw was performed. The demonstrations export aggregate summaries only.

## 5. Reviewer preparation
The unchanged Phase F relevance/intent labelbook is included. Reviewer form schema adds a proposed evidence_sufficiency field to make insufficient-evidence routing explicit; this additional field must be approved and calibrated before real review. Blinded form body contains only opaque item IDs, relevance, intent, and sufficiency; blank templates are delivered. The actual evidence packet (not implemented/executed) would require approved minimized representations, independent access, and private evidence-rationale logging.

Separate reviewer assessments are validated for complete IDs, category consistency, and sufficient/insufficient evidence. Insufficiency requires unresolved intent; do not force a non-scam or out-of-scope label on inadequate evidence. QA calculates descriptive unweighted agreement, Cohen's kappa (null when undefined), category support and intent agreement conditional on both reviewers judging MFS relevance. Results separate primary and diagnostic roles using custodian mapping. All disagreements, even agreed uncertainty/unresolved decisions, and all insufficient-evidence items enter a pending adjudication queue. This is a routing framework, not an adjudicator verdict or gold-label freeze. On generated artificial decisions it routes 33 of 124 pairs, solely to verify behavior; these are not human disagreement or empirical measurement.

## 6. Limitations and next milestone
This phase provides standard-library code, tests, synthetic aggregate demonstrations, blank forms and a checklist. Software cannot prove independence, institutional permission, actual privacy protection or authentic fraud. Two noncertainty strata have planned n=1, so ordinary within-stratum first-stage sample variance cannot be estimated there; group weight-only Kish ESS 55.16 is not power or measured accuracy. This is a feasibility pilot, not a prevalence or detector benchmark. Current H01 historical URL/domain ground truth remains separately blocked.

Next: confirm the outstanding operational gates and scope locally, finalize approved data handling, exact-key representative procedure, reviewer calibration and seed custody, then implement the authorized real-run wrapper and obtain explicit permission for a real sample draw. No real data read or sampled here, no human decisions, no experimental detection metrics, and no public release authorized.
