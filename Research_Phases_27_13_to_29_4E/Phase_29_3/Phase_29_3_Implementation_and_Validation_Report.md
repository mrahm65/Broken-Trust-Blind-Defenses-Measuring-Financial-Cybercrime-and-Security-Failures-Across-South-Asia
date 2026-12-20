# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Phase D8.2D.29.3 — Decision-point evidence schema and synthetic validation

**Date: 20 December 2026. Status: SYNTHETIC TECHNICAL VALIDATION COMPLETE.** Internal design and software-validation package; no human study, fraud detector, provider telemetry, actual episode evidence or new empirical findings. Phase 29.2 was locally verified by the investigator (12 manifest entries). The frozen Phase 29.2 protocol and summary are included byte-for-byte, with their digests in the Phase 29.3 summary.

### 1. Objective and contribution to the research

Implement a conservative decision-time evidence classifier that represents the difference between (a) available original evidence, (b) verified scope-limited absence, (c) later evidence and (d) incomplete or uncertain evidence. It supports the proposed RQ1 evidence-coverage measure and checks feasibility prerequisites for RQ2 paired incremental-context evaluation. It does not establish that any real entity can observe a signal, that evidence enables accurate detection, or that a fraud can be prevented.

The earlier seven-source corpus contains 30,720 source rows and 23,752 distinct exact-normalized groups according to the local reported audit (Phase 29.1). Those aggregates are background, not records processed here. The synthetic workflow unit is an episode–actor–endpoint view, not an individual message, country or fraud incident. Payer authorization and merchant/recipient acceptance are different endpoints; one is not evidence of the other's timing.

### 2. Implementation

- Strict, versioned synthetic JSON schema. Closed fields, fixed enumerations, synthetic IDs and mock digests. Reject duplicate JSON keys, nonfinite JSON, duplicate records, malformed chronology, unknown actor/endpoint combinations, and incompatible matched pairs. No loader accepting real dataset paths.
- Each mock observation has a typed signal and artifact type, a synthetic provenance and integrity status, evidence interval, verified actor access basis and window, actor availability interval, capture/acquisition times, simulated independent-verification status, and optional scope/ordering flags. These fields model evidence requirements; boolean flags are assumed facts in the fixtures and are **not** a real authentication algorithm.
- A present cue is eligible only if integrity/provenance/match/review, legitimate access and historical timing all pass. Strict ordering precedes the earliest endpoint bound. Exact timestamp equality requires both intervals to be points and independently documented pre-commit ordering (simulated here). Later acquisition of an old record alone does not establish the cue's original availability; explicit historical evidence is required.
- Verified absence requires covered observation scope from episode start through latest decision bound, complete legitimate access during that interval, and an independently verified scope record. It measures absence within the scope, not absence of fraud. A retrospective negative record never becomes a pre-decision model feature.
- A later record is marked retrospective-only only when first availability after the endpoint is verified for that signal/actor. Later capture alone is not sufficient. This conservative interpretation can return unknown for apparently contradictory mock records. An explicit review conflict blocks the entire signal; verified presence versus a claim of full absence or first-late availability is unresolved. Other unresolved observations do not erase independently established noncontradictory presence.
- Actor and endpoint separation: no borrowing from the provider, user, merchant or messaging-platform view. Fixed applicability rules are proposed design choices for mock mechanisms, not claims about actual payment infrastructure. In particular, no-message pathways exclude original-message baseline comparisons.
- Exact/template/provenance group keys cannot cross declared development/test partitions; matched pairs must occupy the same partition and have compatible design fields. These are synthetic integrity checks, not proof of campaign or source independence. Digests bind synthetic artifact tokens, not actual artifact bytes. No actual partition assignments, draws, model features or identifiers are exported.
- Aggregate CLI is offline, loads only the bundled fixture after manifest verification, and creates a new local output directory. Existing output paths and Git checkout directories are blocked. It outputs fixed aggregate fields, not evidence or reviewer records. No external packages are required.

### 3. Evidence states

| State | Interpretation |
|---|---|
| PRESENT_VERIFIED_PREDECISION | Mock verified signal available to the specified actor by the decision point |
| ABSENT_VERIFIED_WITH_COVERAGE | Mock verified absence over the required observation scope |
| PRESENT_ONLY_RETROSPECTIVELY | Mock first availability established after endpoint |
| UNKNOWN_TIME | Unresolved evidence ordering, historical availability or boundary |
| UNKNOWN_ACCESS | Legitimate availability/access not established for this actor |
| UNKNOWN_ARTIFACT | Missing or untrustworthy record, incomplete negative coverage or conflicting verification |
| NOT_APPLICABLE | Excluded by the frozen proposed mechanism/endpoint signal rule |

Only the first state contributes to the mock pre-decision eligible signal set. No absence, unknown, later evidence, source label, mock pair role, decision outcome, or other actor's record is exported as a feature.

### 4. Observed synthetic software-test results

All 57 regression tests passed in the package-building environment (Python standard library). The synthetic fixtures are intentionally tiny and constructed to exercise failure paths.

| Quantity | Count |
|---|---:|
| Artificial episodes | 10 |
| Artificial observation records | 35 |
| Episode–actor–endpoint combinations | 36 |
| Prespecified signal slots (four per view) | 144 |
| Applicable signal slots | 100 |
| Matched artificial pairs | 3 |
| Matched pair actor–endpoint views | 12 |
| Matched pair views with text-baseline support on both sides | 1 |
| Declared grouping-key crossings | 0 |

| State | Slots |
|---|---:|
| Present verified pre-decision | 7 |
| Absent verified with coverage | 6 |
| Present only retrospectively | 6 |
| Unknown time | 5 |
| Unknown access | 3 |
| Unknown artifact | 73 |
| Not applicable | 44 |

The 73 unknown-artifact slots are intentional, mostly unfilled mock records (66); they do not estimate real-world missingness. All seven states appear. For the eight synthetic message-payment/user/authorization views: V=3, K=3, U=3, and two fully resolved views with no pre-decision presence. The missing-evidence presence bound is [3/8, 6/8] = [0.375, 0.750]. This is explicitly an artificial worked example of denominator handling. It is not a confidence interval, fraud rate, or detection metric. It does not infer inaccessible provider signals are absent.

V counts views with at least one verified pre-decision signal. K counts views where every applicable signal's status is resolved (present, absent, or verified later-only; K can overlap V or resolved-no-present). U counts views with no verified present signal and at least one unresolved signal. V + U + resolved-no-present = N. Report bounds by mechanism/actor/endpoint; do not pool these views as independent episodes. Text-plus-context feasibility requires verified original mock message and at least one other pre-decision signal in the same view. Paired support is a design check, not paired accuracy.

### 5. Tests and reproducibility

The suite checks malformed timestamps and intervals, same-time/uncertain endpoint ordering, historical availability, provenance/integrity, access restrictions, negative coverage, contradictory evidence, absence of leakage from retrospective signals, schema errors, partition grouping, match compatibility, aggregate accounting, fixed expected fixture results, order invariance, and output protections. The fixture generator reproduces the input data structure. The verified SHA-256 manifest checks distributed files, not authenticity of third-party artifacts or authorship of the manifest. Run the verification, test suite and CLI as shown in README_FIRST. Reproduced JSON should match the delivered aggregate byte-for-byte.

### 6. Limitations and next phase

This is a synthetic technical prototype. It does not authenticate any actual evidence, demonstrate independent gold labels, validate the real-world applicability matrix, compute available lead-time intervals, enforce OS-level access control, or measure behavior, fraud prevalence, classifier accuracy, intervention efficacy or prevented loss. The supplied mock scope and rights flags are not institutional approval. No actual detector or experiment split is implemented; no link traversal or network requests occur. The matching rules currently require matching mechanism, channel, language, endpoint set, and declared partition; actual study matching requires further timing/service/workflow criteria, verified source provenance and reviewer approval. No budget or sampling authorization for the 120-group plan is assumed.

**Next: Phase 29.4 — documentary artifact inventory and eligibility feasibility.** Under the currently applicable, recorded scope, inventory already held evidence and classify existence of originals, independently verified time, endpoint evidence, actor access basis and legitimate match availability without actual sampling or new raw data transfer. First confirm operational scope, prior calibration overlap and reviewer/adjudicator capacity. Keep original records private; share only explicitly authorized aggregates. If timed actor evidence or legitimate comparators are unavailable, narrow the scientific claim before training or controlled real evaluation.
