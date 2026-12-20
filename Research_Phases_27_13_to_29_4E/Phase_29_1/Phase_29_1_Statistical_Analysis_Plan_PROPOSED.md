# Proposed next-stage statistical and experimental analysis

Status: prospective design only, not approved or executed. Project: Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia.

## Estimands and units

1. Existing aggregate corpus estimands: distinct normalized exact keys, typed coarse keys, source containment, source multiplicity and eligibility; see completed methods and results.
2. Proposed annotation feasibility estimands: fraction of *retained coarse groups* with an independently evaluated randomly chosen exact member judged eligible, non-fraud, fraud-like, or evidence-insufficient under a preapproved labelbook. MFS-specificity and pre-harm observability are separate fields; avoid deriving them from original class.
3. For the proposed stratified frame, select groups without replacement, then uniformly select one retained exact member within each selected group. Group-level inclusion probability in stratum h is n_h/N_h; exact-member inclusion probability is n_h/(N_h*m_g) for group size m_g. These are different estimands; if an exact-member mean is intended, use inverse inclusion weights and a known frame denominator. Report strata separately, then aggregate with correct frame weights if justified. Do not report sample composition as population prevalence.
4. Twenty groups per stratum: the precision is limited; this is a calibration and feasibility pilot. Even under independent simple random observations, an illustrative Wilson 95% interval at 10/20 is approximately 30%–70%, before design or adjudication uncertainty. Larger independent groups and a precision/power calculation are needed for detector evaluation.

## Preregister before actual operations

- Obtain explicit budget approval and documentary confirmation of independent annotation scope, privacy controls, and qualified reviewer A/B and separate adjudicator. Confirm no overlap with prior actual review/calibration selections or build a versioned exclusion list.
- Freeze source hashes, eligible frame algorithm and commitment, eligible group counts, representative selection rule, seed custody, role crosswalk and rules for mixed/insufficient evidence.
- Define inclusion criteria for MFS-specific content, pre-harm decision point and what constitutes admissible evidence. Never infer attempted/completed financial loss from a message alone, and never visit suspect URLs or contact recipients.
- Separate reviewer calibration from the evaluation sample, and freeze labelbook before any actual evaluation; randomize and blind source labels, country designation and predictions where feasible. Retain language needed to assess message semantics.
- Two independent ratings per item; keep the original review decisions and separately adjudicate disagreement. Do not default insufficient evidence to benign. Report missingness and adjudication coverage. Report raw agreement, chance-adjusted agreement (e.g. Cohen's kappa for nominal paired decisions) with uncertainty and class prevalence; use bootstrap over selected groups within strata when appropriate. For very sparse categories report counts rather than unstable coefficients.
- Keep restricted data local, in approved storage. Share only approved aggregates.

## Later experiment (requires separate approval and a validated label set)

- Prespecify development vs locked held-out groups, source and archive-country holdouts, threshold selection on development only, plus sensitivity to alternate grouping and overlap exclusion. Use nested grouping for model selection. Fit text preprocessing and features on development data only.
- Baselines: simple lexical/context cue rule, character n-gram classifier, word/character TF-IDF logistic regression. Comparators and models must be calibrated for the stated defensive task, with transparent limitations. Test whether source identity or language alone predicts reported labels as a confounding audit, not as a deployable fraud detector.
- Evaluate on independently adjudicated eligible records; report precision, recall, F1, PR-AUC where appropriate, false-positive rates against adjudicated controls, confusion matrices, sample support and confidence intervals. PR-AUC is prevalence-sensitive; no national comparisons without valid underlying population inference. Report indeterminate cases separately, including coverage/error tradeoff if abstention is used.
- Group-based uncertainty and paired comparisons: use group-level resampling within a prespecified frame, show variation by source/held-out designation; prevent leakage in bootstrap/model tuning. Report performance against source labels only as a clearly separated weak-label exploratory result if ever approved.
- Validate MFS-specific and matched legitimate workflows plus temporal provenance in a separate evidence stream; label/time gaps remain a barrier to security effectiveness claims.
- Before a top-tier submission, add verified literature positioning and a security measurement study linking pre-harm observability to actionable, independently measured defense limitations, not only message classification. Do not claim publication novelty or venue acceptance from this plan.

## Current gates

No actual sample, no separate reviewer assignment, no detector fit, no performance calculation, no public release. Phase 29.1 intentionally proceeds with manuscript drafting and aggregate verification only. The 120-group plan is not approved, independent annotation scope/reviewer availability need confirmation, and separately stored prior sample/calibration history is unresolved.
