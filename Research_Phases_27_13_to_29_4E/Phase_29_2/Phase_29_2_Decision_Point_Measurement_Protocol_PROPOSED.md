# Proposed evidence-constrained defensive measurement protocol

**Status: design draft only. No real episode selected, annotated, or measured.**  
Project title: Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia.

## 1. Scope and threat model

Study a documented deception-related request connected to a payment decision. Distinguish (a) observed contact/lure, (b) account or payment authorization decision, (c) settlement/confirmed transfer, (d) recipient acceptance or fulfillment, and (e) after-event investigation. Use authorization as a pre-payment anchor when available; studies concerning merchant confirmation instead use recipient acceptance as a distinct endpoint. An attempt is not a completed transfer. A retrospective publisher description is not an original payment UI or pre-decision event log. Not every generic spam, financial brand mention, or URL is evidence of fraud. Distinguish APP/deceptive authorization, technically unauthorized transfer, failed attempt, legitimate transaction, and indeterminate; do not infer loss without separate evidence.

Potential observers: user/device UI, messaging platform, agent/merchant, payment provider; each has distinct permitted data and context. This is a conceptual model, not a claim of access. Do not collect provider internal logs or customer data without authorization, scrape private communications, visit suspicious infrastructure, submit credentials, interact with fraud actors, initiate payments, or bypass platform controls. Use offline verified artifacts and safe mock workflows. The "provider view" is an empirical view only if a provider authorizes and supplies relevant data with provenance; otherwise it is unobserved/hypothetical.

## 2. Data model and evidence states

Unit = verified episode, grouped conservatively by campaign/template and provenance, not raw message row. Assign opaque local IDs, held separately from evidence. Each artifact gets a provenance ID, type, integrity hash, original capture and evidence time interval, acquisition/capture time, observer, permitted-access basis, verified match to episode, and review status. Never disclose raw contact details or account identifiers. Store actual sensitive values only in the approved restricted repository; share sanitized aggregate records if permitted.

For each (episode, observer, decision endpoint, candidate signal), record:

- PRESENT_VERIFIED_PREDECISION: provenance and permitted access established, available strictly before (or at a documented pre-commit decision);
- ABSENT_VERIFIED_WITH_COVERAGE: observation scope demonstrably covers this signal, and it is absent within that scope;
- PRESENT_ONLY_RETROSPECTIVELY: evidence establishes arrival after endpoint, not usable in a pre-decision condition;
- UNKNOWN_TIME: timestamp/order is insufficient to establish pre-decision visibility;
- UNKNOWN_ACCESS: no verified legitimate availability to this actor;
- UNKNOWN_ARTIFACT: no trustworthy record or incomplete observation;
- NOT_APPLICABLE: signal logically irrelevant under a previously specified mechanism; record reason.

Do not conflate absence with unobserved; record conflicts as unresolved and preserve prior versions. A reconstructed timestamp based on publication date alone cannot be treated as transaction time. Allow interval ordering A.latest <= t.earliest only if availability and pre-commit interpretation are justified; equality/ambiguous ordering is unresolved unless evidence captures the sequence. Retrospective artifact recovery without historical acquisition proof may establish evidence type, not actual availability. An actor's access is time- and role-specific; additional context may not be a superset if the observers differ.

Ground truth: independent dual review of eligible evidence with source-reported role blinded where appropriate; separate adjudication. The reviewer of outcome may have post-event evidence, but those artifacts remain strictly inaccessible to the experimental predictor. Missing outcome = insufficient evidence; no gold label. Need documented authorization scope, reviewer capacity, calibration exclusion and privacy retention. Existing 120-group plan is unapproved and planned for a different sampling frame; do not automatically repurpose it.

## 3. Proposed evaluation conditions

- TEXT_BASE: eligible original pre-decision message text only, safely redacted consistently. Restrict to episodes with message evidence; do not treat no-message mechanisms as false negatives.
- TEXT_PLUS_PERMITTED_CONTEXT: same episodes, same baseline plus independently verified earlier artifacts accessible to a specified actor. A later lookup is not pre-decision evidence. Where artifact timing or permission is unresolved, withhold and record.
- ACTOR_SNAPSHOT: actual evidence subset for a particular actor at the specified endpoint, no imagined telemetry. Distinguish nonnested comparisons. Compare only compatible endpoints and support.
- RETROSPECTIVE_REFERENCE: independent case reviewer with authorized eventual evidence, not an operational detector or upper bound unless a mathematical claim and conditions justify it. Never mix outcome evidence into model training/inference.
- MATCHED_LEGITIMATE: legitimate workflows comparable by service/mechanism, channel, language and relevant context (time when verified). Use authorized samples or independent verified records. Ham labels alone do not certify legitimate payment workflows.

No trained model necessary for initial feasibility. If independently labeled and timed cases later justify evaluation under explicit permission, preregister a simple risk-cue rule and a calibrated language baseline; train/tune on development only. Add an evidence-aware comparator with identical input constraints. Do not claim real provider performance unless obtained through an independently authorized, valid measurement. Frozen thresholds and hypotheses before test access. If no common support, report non-comparable.

## 4. Endpoints and denominators

For each mechanism, role and endpoint report:
- N_target: episodes eligible for that question, including unknown evidence states.
- V: episodes with at least one verified applicable pre-decision evidence item from the prespecified set.
- K: episodes with complete, interpretable coverage of the applicable set (per explicit evidence requirements). Report V separately from K; one cue does not imply reliable detection.
- U: episodes whose evidence availability for that prespecified set cannot be resolved. Classify episode-level status as any confirmed available, all applicable indicators verified absent/after endpoint, or unresolved. For this partition, report V / N_target and interval [V/N_target, (V+U)/N_target], solely as a missing-evidence bound on presence of at least one applicable indicator; no inference of true population probability or of detecting a scam.
- Coverage (decisions): non-abstaining decisions / all eligible episodes; separately report error conditional on decision and unconditional escaped-candidate and false-alert fractions. With independently adjudicated positives and matched independently verified negatives, compute sensitivity and false-positive rate with explicit unknown/abstain counts. If sample prevalence is selected, avoid extrapolating precision to deployment.
- Paired incremental utility: for identical eligible adjudicated groups in TEXT_BASE and permitted context, compare correct/incorrect/abstain transitions, including when an additional signal creates false confidence. Use paired outcome differences, group/episode clusters, and intervals conditional on the actual sample design. If abstention can have a cost, specify cost or report a separate coverage-error trade-off. Nonnested actor views not pooled as a causal effect.
- Timing: if both time bounds independently verified, report interval for earliest recorded eligible signal relative to endpoint. No time-to-detection estimate from report publication or file mtime.
- Stratify mechanism/role/source and observed source-language coverage; avoid low-count subgroup claims and national estimates. Sensitivity checks for normalization, provenance family grouping, duplicated episodes, outcome ambiguity and unknown eligibility. Report all exclusions/counts and uncertainty.

These planned definitions do not imply that an intervention succeeds, that a message caused a loss, or that a missing signal is inherently undetectable. Real behavior or prevented financial loss requires a different prospective measurement design.

## 5. Feasibility and stop conditions

1. Freeze literature comparator and units; build synthetic evidence fixtures without realistic personal data or live endpoints.
2. Validate fail-closed timestamp handling, missing permissions, unknowns, duplicates, endpoint separation and prohibition of hindsight evidence. Synthetic pass = software validation only.
3. Under confirmed scope, inventory documentary artifacts: which have original verified content, event time, intended decision and actor-specific access basis? Inventory only first; do not assign new actual samples or use unverified original investigation images.
4. Verify eligibility of positives and matched legitimate workflow evidence separately. Calculate support and missingness before setting budget; plan precision/power based on group-level variation and desired minimum meaningful effect. If infeasible, narrow scope before actual draws.
5. Resolve prior pilot/calibration overlap, confirm independent reviewer and adjudicator availability, secure approved scope, rights and pilot authorization before real annotation or model experiments.
6. Freeze provenance-aware partitions and experiment plan with advisor. Report findings under evidence limitations. Share only explicitly approved artifacts and approved aggregates.

Current operational status: blocked for actual sampling, training, or deployment. No public release.
