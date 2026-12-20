# Phase D8.2D.28.4C — common-role pilot capacity and independent-review protocol (PROPOSED)

## Purpose

Turn the three-country archive feasibility results into a defensible pilot to assess whether source-reported roles support independent financial-fraud/MFS security annotations. A source-claim contrast is used only to stratify recruitment of records for review, not to set gold labels or represent real-world prevalence.

## Pilot capacity

Require country-exclusive coarse groups with at least one retained exact group, and one provisional role among all retained exact members. Exclude all 23 retained mixed-role coarse groups from the primary pilot. Multi-role exact groups and country-shared coarse groups remain excluded from the primary frame. This definition of role-pure refers only to the post-exclusion frame; it does not claim original excluded members were homogeneous.

For a country-role stratum, let S be the nonexclusive coarse support and M the number of retained mixed-role coarse groups in that country. Pure retained coarse support is at least max(0,S−M) and at most S. This lower bound is conservative because not every mixed group contributes to each role. Distinct country and pure role strata cannot share a coarse group.

| Archive country | Normal lower bound | Explicit candidate lower bound | Normal quota | Explicit candidate quota |
|---|---:|---:|---:|---:|
| Bangladesh | 1,667 | 292 | 20 | 20 |
| India | 6,179 | 198 | 20 | 20 |
| Pakistan | 2,335 | 876 | 20 | 20 |

Total proposed primary workload: 120 distinct coarse groups, one retained representative exact member per group and two independent ratings per item = 240 initial ratings, plus separate adjudication if required. No sample is drawn by the capacity checker. This is an initial feasibility and labelbook/calibration assessment, not a powered confirmatory study; quotas intentionally oversample rare candidate strata. Exact pure-group universe sizes and actual inclusion probabilities cannot be recovered from the reported aggregates. The quota is a proposed investigator decision requiring approval.

## Before sampling (all pending until documented)

1. Confirm scope for independent human review and rights for each source, approved local storage and minimization, and privacy-safe researcher/reviewer access. The existing offline aggregate authorization is not in itself review or release authorization.
2. Approve the six-stratum budget and distinct purpose relative to prior Bangladesh pilot. Verify no overlap with prior or future held-out calibration/annotation items; all members of a coarse family must remain together if subsequently partitioned.
3. Recruit two independent reviewers with language competence and a distinct adjudicator; calibrate on non-overlapping examples, clarify disagreements and freeze the codebook.
4. Reconstruct and fingerprint the local group universe using previous source checks. Verify one group can enter at most one stratum. Obtain investigator approval for the actual draw. Freeze uniform-without-replacement group selection within strata using a seed committed before selection, then uniform representative exact-member selection within selected groups (selection probabilities recorded privately if required). Keep deterministic sampling and reviewer-ID keys separately; no public row locators.
5. Do not replace items because of disagreeable labels. Record unavailable or insufficient evidence separately. Any replacement or nonresponse design must be defined before drawing.

## Reviewer decisions (draft, not gold)

Review independent of the source role, dataset name, and assigned archive country where possible; avoid leaking source labels in packet IDs and filenames. Preserve context necessary for an evidence-grounded decision and document what masking changed. No live URL traversal, calling phone numbers, credential submission, or real transactions. Mask personally identifying information and dangerous or live links; retain only the minimum needed for the approved task.

For each representative, reviewers should separately record:
- Apparent financial-service/MFS relevance: yes / no / uncertain; explain evidence and avoid equating a brand keyword with fraud.
- Apparent communicative intent: fraud or attempted deception indicated / non-fraud indicated / uncertain / insufficient material; do not infer actual successful fraud.
- Evidence level: text only / corroborating authorized artifact / insufficient; distinguish research reviewer judgment from independently verified incident status.
- Apparent security mechanism and pre-authorization signal visibility, only where supported by the observed artifact; unavailable fields remain unknown.
- Evidence-supported geography: documented / unknown; archive country is not proof.
- Evidence reference, reviewer confidence, and rationale, kept private.

Normal samples are candidate contrasts, not verified benign controls. Promotion, generic spam, and mixed spam/scam are distinct source-reported categories for potential later challenge review. Text alone often cannot validate incident authenticity, event time, provider-side visibility, or legitimate workflows.

## Analysis after authorized pilot (not performed)

Report completion and insufficiency rates by stratum; reviewer agreement on each label dimension before adjudication; disagreement reason categories, and adjudicated counts where appropriate. If interpreting group sampling probabilistically, use the frozen stratum frame sizes and account for representative selection; do not report balanced sample rates as population prevalence. Keep gold claims bounded by actual evidence; agreement is not proof that the source role is true. Only then decide whether an expanded group-aware benchmark with matched benign controls and temporally defensible testing is feasible. No model training or performance estimates are authorized by this protocol.
