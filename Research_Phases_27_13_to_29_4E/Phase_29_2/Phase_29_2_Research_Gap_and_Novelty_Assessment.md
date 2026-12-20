# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Phase D8.2D.29.2 — Security contribution and literature positioning
**Date:** 20 December 2026  
**Status:** Targeted literature screen completed; proposed contribution, not novelty proven. Internal draft.

### Executive assessment

**Recommendation: retain the project title, narrow the core scientific question, and avoid spending additional phases merely enumerating generic SMS datasets.** The strongest defensible direction is a measurement of *pre-authorization defensive evidence coverage* in documented payment-related deception, conditioned on the legitimate role of each observer and on what was available at the relevant decision point. Use independently verified artifacts and matched legitimate workflows to distinguish what a detector could know from what a retrospective analyst knows. Demonstrate which documented opportunities actually support a defensible intervention, which require another authorized actor, and which remain unresolved. Do not claim that a missing artifact proves architectural blindness.

A* security publication is a research target, not a status. The current 30,720-row corpus does not by itself provide a top-tier security contribution. Corpus dependency is an important prerequisite result. A new field measurement, defensible observer/time constraints and meaningful security evaluation are still required. If sufficient verified payment artifact pairs cannot be obtained, narrow the paper rather than invent outcomes.

### Evidence brought forward from Phase 29.1

| Measured aggregate | Count |
|---|---:|
| Seven source-corpus rows | 30,720 |
| Nonempty rows | 30,719 |
| Distinct global exact-normalized key groups | 23,752 |
| Typed coarse template keys | 19,966 |
| Global duplicate excess | 6,967 (22.68% of nonempty rows) |
| Exact keys with multiple provisional reported roles | 588 |
| Country-exclusive, single-role exact keys | 22,962 |
| Proposed two-role review frame | 14,253 exact members in 11,577 coarse groups |

The reported local audit reveals substantial source dependency: 2,052/2,053 IN04 exact keys also occur in IN02, and 3,279/3,558 IN01 keys occur in IN03. These are containment results under specified normalization, not demonstrated copying direction, independent fraud incidents, financial losses, or observed victims. Country designations refer to local archive-source metadata, not verified national origin. Do not base cross-country prevalence on these corpora. Phase 29.1 was reconciled from investigator-provided local output, not a separate raw-data rerun by the assistant. Current package listing proves extraction, not that the investigator's local SHA-256 verification completed; run verify_package.py if the pass line was not observed.

### 1. Scope of literature screening

25 relevant records were screened: 20 peer-reviewed works, two items treated as preprints, and three institutional publications (not peer-reviewed). See the evidence register for each record's actual inspection depth and stable URL. The screen used web searches for mobile money, agent-mediated payment trust, UPI, smishing measurement and defenses, dataset leakage, and payment authorization/warning interventions. Selected full-text passages of particularly close studies were checked; other entries were evaluated from official/publisher or author abstracts or indexed excerpts. Some publisher full pages were inaccessible. This is a targeted related-work assessment, not exhaustive systematic review, citation count audit or proof of priority. References L01–L25 identify records in the accompanying CSV and linked bibliography; title-keyed entries require final author verification.  

### 2. Prior-art boundaries and closest competitors

**A. Payment protocol and application weaknesses.** Reaves et al. [L01] investigated branchless banking application security; Kumar et al. [L05] analyzed UPI through seven apps. More recent work by Xiao et al. [L21] investigates formal protocol security and cryptographically binding user consent to order semantics. These establish that payment architecture, authentication and authorization are already actively studied. Do not claim that our observational records reveal a newly discovered protocol vulnerability. Distinguish technically unauthorized transfer from a user-authorized transfer induced by deception: successful authentication does not prove genuine payment intent.

**B. Mobile fraud involving agents and multiple actors.** The closest South Asian qualitative work is Razaq et al. [L06], CSCW 2021, which studied 96 participants in Pakistan and explicitly mapped intervention points involving multiple human actors. Existing IEEE S&P work on Kenya and Tanzania [L11] examines user-agent workarounds; SOUPS 2025 designs alternative privacy-preserving agent protocols [L16]. The especially important 2026 USENIX Security distinguished paper by Adewusi et al. [L20] studies 30 Rwandan business owners/employees, documenting difficulties in accessing trustworthy payment confirmations and investigating alternative workflows. This is extremely close to the concept of evidence ownership across trust boundaries. Our differentiator cannot be the observation that recipients sometimes cannot directly inspect authoritative evidence. It must be an independently measured, time- and observer-conditioned comparison across deception-related payment decisions, with an explicit distinction between payer authorization and recipient's later acceptance of goods or services.

**C. Smishing and ecosystem measurement.** Tang et al. [L07], ACM CCS 2022, recovered 21,918 reported spam texts across 75 languages and evaluated existing ecosystem protections. Nahapetyan et al. [L10], IEEE S&P 2024, identified 67,991 phishing messages from a much larger gateway corpus, grouped message variants, connected infrastructure and studied defensive visibility, including earlier indications in infrastructure records. Their contribution section explicitly uses template-based grouping. Therefore, template masking, source-diverse SMS measurement, campaign grouping, early URL/infrastructure visibility and evaluating generic telecom defenses are not novel by themselves. L02 and L03 provide earlier SMS measurement and legitimate bulk-message controls.

**D. User security advice and contextual reasoning.** Mungara et al. [L14], USENIX Security 2025, surveyed the official UPI security-advice landscape through 26 interviews and 16 advice sources. Tabassum et al. [L12] studied how users judge suspicious and legitimate messages. Wang et al. [L15], SOUPS 2025, evaluated an LLM-powered smishing system that adds external context and offers explanations, including a human study. Khushbu et al. [L13], a 2024 Research Square preprint, reports Bengali bKash-related text classification. Even MFS-specific message classification and enriched contextual explanations have prior art. Do not propose “add LLM” as the core novelty. Static evidence availability is not evidence of user comprehension, security-advice adoption, or prevention of payment.

**E. Evaluation methodology.** TESSERACT [L04] and Arp et al. [L08] establish security-relevant temporal/spatial evaluation controls and widely encountered ML pitfalls; SMS dataset quality [L17], phishing URL cross-dataset quality [L18], and PhreshPhish [L19] directly constrain dataset-audit novelty. A different dataset and new language are useful but not sufficient. Our project should use its measured overlap findings as an empirical reason for design choices, not present ordinary group splitting as an invention.

**F. Payment warnings and policy.** L09 already evaluates designed fraud warnings, including an Alipay field A/B test. Warning efficacy is not a new idea. Payment-scam controls are discussed by institutions [L23–L25]; the RBI 2026 discussion paper distinguishes user-authorized deceptive payments from technical compromise and notes the difficulty of intervening in instant transfers. These support practical motivation, not proven control deployment in any of the seven corpora. The broader review [L22] is useful background, not support for an asserted technical gap.

### 3. Proposed contribution: decision-constrained defensive evidence measurement

**Central question:** Among independently verified payment-related deception episodes and matched legitimate workflows, how does the ability to support a correct defensive decision change when the input is limited to evidence available to a specific authorized actor at a specific pre-authorization or recipient acceptance decision?

A message may be apparently ordinary and legitimate in isolation, yet a lawful, earlier artifact may establish context relevant to verification. Conversely, a post-incident report can reveal what could not have been known at decision time. Measure those cases separately. A comparison using only independently authenticated evidence and independently reviewed ground truth tests the *incremental utility* of additional context and the evidence dependency of controls. Do not use retrospective clues as if available before the decision.

Proposed contributions, conditional on evidence and execution:
1. An event- and viewpoint-based evidence protocol, with auditable timestamps, artifact provenance, access conditions, and an explicit uncertainty/unknown state. A sparse corpus of news summaries alone cannot fulfill this.
2. A paired empirical comparison of text-only, permitted contextual evidence and role-specific snapshots, with a separately identified retrospective reference. Measure coverage, error, abstention, and matched legitimate-control false positives, stratified by payment mechanism and decision stage. Compare on identical adjudicated groups, with a sensitivity analysis for incomplete evidence; avoid causally interpreting access differences across providers.
3. A lineage- and template-aware evaluation design grounded in the observed seven-source overlap; show that dataset labels and corpus origin confound security conclusions and that group-constrained comparisons change estimates if actually measured.

The third contribution is enabling evidence. The first two must yield a new, practically relevant, well-supported security observation. A plausible hypothesis is that evidence relevant to authentic payment intent is distributed across actors, so context improves decisions for some mechanisms but either does not help or cannot be lawfully obtained for others. This is an empirical hypothesis, not a demonstrated finding.

### 4. Falsifiable questions and meaningful failure modes

- **RQ1 — Evidence coverage:** At a defined decision endpoint, which independently established indicators are documented as available to which actor? If timed provenance is missing, report unknown, not invisible. If authorized access to a signal cannot be demonstrated, report it as hypothetical. Distinguish early authentication from later loss.
- **RQ2 — Controlled incremental utility:** On the same adjudicated episodes, do permitted contextual evidence and a role-appropriate decision rule improve fraud-candidate recognition relative to text-only, with an acceptable and prespecified cost on matched legitimate workflows? Null result: no improvement or increased false alerts; report rather than tune the conclusion.
- **RQ3 — Evaluation robustness:** How strongly do exact/template and source-provenance overlap, label vocabulary, and selection bias affect estimated detector performance or evidence coverage? Hypothetical country holdouts remain source-family proxies until origin is verified. No actual performance at present.
- **RQ4 (conditional extension):** If approved sandbox study or appropriately consented prospective records become available, does a predefined evidence-triggered intervention improve the proportion of correct simulated decisions? This is separate from offline classification, requires separate review and cannot be substituted by synthetic regression tests.

### 5. Paper architecture and decision gate

Use one coherent study rather than three parallel disconnected datasets: (i) documentary/prospective verification yields eligible decision episodes; (ii) controlled corpus supplies candidate language stress tests and deduplication; (iii) independently adjudicated paired evidence snapshots underpin the actual measurement. Surveys or administrative statistics support context only. Main paper should distinguish actual and provisional evidence, include negative findings and scope, and avoid unsupported national origin.

**Candidate venue positioning (subject to results):**
- USENIX Security / IEEE S&P / ACM CCS / NDSS: primary if the measured evidence gap has concrete security-system implications and convincing independently reproducible evaluation.
- SOUPS / usable security: if the eventual main contribution concerns actor comprehension and controlled user decision experiment rather than security system measurement.
- Do not promise a specific tier, acceptance probability, or conference deadline. No current CFP verification was part of this phase.

**Go/no-go:** Before model work, demonstrate enough independently authenticated, timed and matched episode pairs to answer RQ1/RQ2. Quantify missingness. Freeze consent, source rights, storage and study scope. If no partner or historical evidence establishes actor/time availability, stop the real-world efficacy claim: restrict the work to documentary evidence reconstructability and dataset audit, or redesign the study using a permitted mock/sandbox with explicitly synthetic outcomes. Neither alternative proves real-world payment prevention.

### 6. Readiness and next phase

Phase 28.4E documented that the earlier Phase 27.14.2 exercise was synthetic-only; separately stored prior draws/calibration remain unresolved. Phase 28.4C/D's 120-group pilot remains proposed, not approved. It is not a substitute for a power calculation or workflow dataset. Independent annotation scope and reviewer/adjudicator availability remain unconfirmed. Actual data draws, model training, metrics, real transactions, contact with suspected scams, and public release have not been performed in this phase.

Proceed with Phase 29.3 — Decision-Point Evidence Schema and Feasibility Implementation on synthetic fixtures only; then review the pre-existing documentary artifact inventory under the appropriate recorded scope. An independent reviewer must later verify artifact authenticity, chronology, and interpretation. This phase adds a narrowed research direction and literature screen, not new empirical results.

See companion research protocol, literature register, novelty claim gates, and search log. 
