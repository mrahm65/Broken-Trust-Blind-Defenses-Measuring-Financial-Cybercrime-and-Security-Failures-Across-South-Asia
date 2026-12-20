# Phase D8.2D.27.14.1 — Data-Use Permissions and Institutional Clearance

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Review date:** December 19, 2026  
**Classification:** Restricted internal — no public release authorized  
**Status:** Public license and institutional guidance screening complete. Project-specific clearance pending.

## 1. Decision

Proceed with approval documentation, not with sampling. Both exact dataset versions declare CC BY 4.0 on their publisher records. Under that license, copying and adaptation are permitted subject to applicable conditions, including attribution and indicating modifications. This is a positive public copyright-terms finding, not a determination of human-subject status, participant consent, privacy safety, permission to disclose third-party personal information, or LSU approval.

The Phase 27.13F investigator-reported canonical CSV comparisons both matched exactly. The present review consulted the publisher pages, not the raw records or a new download. The download completion time is not documented in the comparison register. Prior byte equality is not evidence that every label is accurate or every record is safe to expose.

## 2. Exact versions and provenance

| Source | Exact release | Declared license | Publisher-reported provenance | Remaining issue |
|---|---|---|---|---|
| FSD | Financial scams detection dataset, v2, Al Rafi Ahmed and Gazi Faizul Islam | CC BY 4.0 | Collection with consent and anonymization described by publisher | Consent scope and residual identifiers not independently evaluated |
| BTTC | BTTC - A Bangla Tri-class Text Corpus for Spam, Ham, and Promotional Messages, v1, Labib Tahmid et al. | CC BY 4.0 | SMS and public Telegram sources; privacy masking described, including partial numbers/domains | Residual identifiability, source-specific scope and annotation safety not independently evaluated |

FSD canonical data: 47,442 bytes; 523 rows (310 scam, 213 ham), Phase E local audit. BTTC canonical data: 7,616,329 bytes; 10,283 rows (3,904 ham, 3,695 promo, 2,684 spam), Phase E local audit. These source labels are not independent gold labels. The two DOI-linked releases and SHA-256 values are in the source register.

Attribution for any eventually authorized reuse must identify creators, release title/version, DOI and CC BY 4.0 license link, and clearly describe any redaction, normalization or other changes. Preserve applicable attribution notices. Verify third-party material and any separately stated conditions before use. Do not imply endorsement. No public sharing decision is made.

## 3. Institutional scope

LSU IRB guidance distinguishes research using secondary information that investigators cannot readily link to individuals from research involving accessible identifiable private information. The institution provides project-specific review routes, including exempt review where applicable. Researchers uncertain about applicability should seek the official determination. Existing approval and CITI training alone do not establish scope for this specific activity. If an existing protocol applies but material changes are needed, consult LSU about an amendment; if there is no applicable approval/determination, request the appropriate route. Do not self-certify exemption.

The draft inquiry in this package describes the intended secondary-data pilot and asks whether existing approval covers it. The PI should confirm the appropriate route and the permitted handling/review conditions before any real review packets are generated. The reviewers are proposed to act as research personnel, not recruited behavioral-study participants; clarify whether collection and analysis of their coding decisions or identities raises additional requirements.

## 4. Pilot design to approve

Retain the Phase 27.13L frozen design for approval as a feasibility pilot: 119 primary reference groups (50 locked, 9 expansion-only, 60 nonkeyword) plus five distinct exact-key items from the single separated dominant-template group. One eligible exact key per selected primary group. Total 124 proposed items and 248 initial item reviews across two independent reviewers, excluding calibration and adjudication. The diagnostic group is not five independent groups and is excluded from primary probability inference.

The population contains 7,325 eligible primary groups, 19 strata, and one separate 2,174-row diagnostic group. Two noncertainty strata have planned n=1, preventing ordinary within-stratum variance estimation; the weight-only Kish diagnostic (55.16) is neither power nor an empirical accuracy measure. Confirm the workload and feasibility-only purpose before selection; if a variance-oriented design is wanted, revise and freeze it before drawing. No selection seed is generated here.

Only privacy-minimized, authorized local material may be reviewed. Reviewers will receive equivalent representations, blind to prior source labels and each other's decisions. Use synthetic or separately authorized nonoverlapping calibration examples. Disagreement, uncertainty and inadequate evidence stay in a separate adjudication process. A message-level scam indication is not proof of realized harm or authenticated attribution. This is not H01 historical domain ground truth or a training/test benchmark.

## 5. Gate decision and immediate action

The public license screen is complete for both release pages. Operational gates L1–L8 remain pending; L2 has partial public evidence but still requires local confirmation of scope, attribution and applicable restrictions. The investigator must document actual supporting evidence and authorized decision roles in the checklist. Do not record approval merely because a template exists. Keep institutional documents, reviewer information, and any evidence of personal information in a restricted local location, not in chat or public GitHub.

1. Confirm the pilot budget with the PI.
2. Ask the PI whether an existing LSU determination covers this specific secondary-data review; use the drafted inquiry if clarification is necessary.
3. Finalize the approved data handling plan, designated roles and labelbook/calibration.
4. Confirm sampling algorithm, provenance and explicit local draw authorization only after required prerequisites.
5. If any permission or safety gate cannot be met, defer the draw.

H01 historical-domain experimentation remains separately blocked on verified historical observations and independent time-matched ground truth. No actual sample was drawn, no independent human labels were collected, no metrics or public release were authorized.

## 6. Sources checked

- FSD, exact v2 publisher release: https://data.mendeley.com/datasets/znsk27yk3h/2 ; DOI https://doi.org/10.17632/znsk27yk3h.2
- BTTC, exact v1 publisher release: https://data.mendeley.com/datasets/5wrm959d6f/1 ; DOI https://doi.org/10.17632/5wrm959d6f.1
- Creative Commons Attribution 4.0 International: https://creativecommons.org/licenses/by/4.0/
- LSU IRB, Do I Need IRB Review?: https://search.lsu.edu/research/compliance/review_boards/irb/do_i_need_irb_review.php
- LSU IRB submission guides: https://lsu.edu/research/compliance/review_boards/irb/submission_guides.php
- Local upstream: Phase 27.13F Actual Publisher Comparison; Phase 27.13L Sampling Plan and Adjudication Protocol, Verification Summary, and Frozen Stratum Allocation.

This report records a public-source screening, not legal advice or an institutional determination.
