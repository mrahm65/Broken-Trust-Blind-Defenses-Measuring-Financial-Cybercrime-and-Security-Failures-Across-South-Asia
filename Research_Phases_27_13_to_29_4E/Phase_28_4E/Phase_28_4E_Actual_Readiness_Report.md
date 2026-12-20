# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.4E — Prior pilot verification and operational readiness checkpoint
Date: December 20, 2026  
Classification: RESTRICTED INTERNAL AGGREGATE

### Verified scope

The investigator ran the read-only inventory across Phase 27 directories under the local D8_Human_Annotation tree. It listed 71 candidate files in 14 phase directories. The inventory includes plans, manifests, blank reviewer templates, actual aggregate audits and synthetic-validation summaries. It does not establish that no separately stored prior sample exists.

The investigator then reported values from the Phase 27.14.2 summary:

| Field | Reported value |
|---|---|
| actual_sample_drawn | false |
| actual_reviewer_packets_created | false |
| actual_draw_authorized | false |
| actual_draw_requested | false |
| synthetic_review_pairs | 124 |
| synthetic_initial_review_decisions | 248 |
| detection_metrics | 0 |
| release_authorized | false |

These values agree with the reference Phase 27.14.2 summary. The reported 124 review pairs and 248 initial decisions are synthetic, not actual human labels.

### Blank custodian record integrity

The investigator reported 15 template data rows and SHA-256:

bd92bcb654c2de9d353c424daabe9142627e25ae37f9e893c2d1642456ae3c39

The original local reference CSV has that identical digest and exactly 15 administrative fields, all with empty value_or_private_reference entries. Therefore the laptop-reported file is consistent with the unchanged blank reference template; those rows are not selected messages. The independent reference digest was computed here but the laptop digest came from the supplied console.

### Conclusion and next decision

**Documented Phase 27.14.2: synthetic only; no real draw reported.** This resolves the status of the documented phase and its blank custodian draw template. It does not prove that other record locations, pilot activities, or calibration samples do not exist. The cross-country frame's prior-overlap gate therefore receives a partial pass, not a fully verified zero-overlap statement.

Phase 28.4D technically reconstructed 11,577 primary coarse groups and 14,253 retained exact members. The 120-group allocation and 240 proposed initial ratings remain proposals. The investigator previously indicated that the budget is not yet approved and independent-review scope needs confirmation. Two independent reviewers and a distinct adjudication role are not confirmed. No real draw or reviewer packet is authorized by this checkpoint.

To finish the overlap gate, the investigator should check separately held calibration or prior-sample records for the same datasets and document either verified nonexistence or relevant earlier group membership locally. Where actual prior items exist, exclude complete compatible coarse families and reconstruct the final stratum counts and commitment. Where no prior items exist, record the scope of the check, not an absolute claim about all possible records. Do not upload any raw message content, private locators or approvals.

While the human-review gates remain open, the safe substantive next research activity is to synthesize the completed corpus provenance, dataset lineage, normalization choices, role harmonization, holdout exclusions and limitations into a manuscript methods/results section. No detector performance, gold labels, geographic incident prevalence, or independent fraud verification should be inferred from these aggregates. No public GitHub release is included.
