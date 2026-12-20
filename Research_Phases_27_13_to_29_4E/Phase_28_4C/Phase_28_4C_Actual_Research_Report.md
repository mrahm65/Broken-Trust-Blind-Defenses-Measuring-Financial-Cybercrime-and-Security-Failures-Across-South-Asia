# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.4C — Actual independent-review pilot capacity check

Date: December 20, 2026  
Classification: RESTRICTED INTERNAL AGGREGATE

### 1. Evidence and status

The researcher's laptop reported 11/11 synthetic tests passing and PROPOSED_PILOT_CAPACITY_CHECK_COMPLETE on the actual local Phase 28.4B aggregate. The console reports the input SHA-256 as 722b2d86e095a73462775b8cf2120a84cfca7f4f925d408a059d6a93a6c71d62. The six strata, bounds, quotas, workload and status match the preceding proposed projection. This report transcribes and checks the supplied console results; it is not a separate raw-record rerun or an independently verified hash of the laptop file.

### 2. Actual capacity result

| Archive designation | Reported role | Eligible exact groups | Nonexclusive coarse support | Pure retained coarse lower bound | Upper bound | Proposed quota |
|---|---|---:|---:|---:|---:|---:|
| Bangladesh | Normal/nonspam | 4,105 | 1,684 | 1,667 | 1,684 | 20 |
| Bangladesh | Explicit fraud/smishing candidate | 309 | 309 | 292 | 309 | 20 |
| India | Normal/nonspam | 6,199 | 6,185 | 6,179 | 6,185 | 20 |
| India | Explicit fraud/smishing candidate | 257 | 204 | 198 | 204 | 20 |
| Pakistan | Normal/nonspam | 2,335 | 2,335 | 2,335 | 2,335 | 20 |
| Pakistan | Explicit fraud/smishing candidate | 1,083 | 876 | 876 | 876 | 20 |

All six proposed quotas are supported by the lower bounds. The smallest stratum lower bound is 198 (India, explicit candidate), 9.9 times the proposed quota. Because the pure retained country-role strata are disjoint, the lower bounds sum to 11,547, the upper bounds to 11,593. These are bounds on the number of primary coarse groups, not record-level assignments. Purity refers only to retained single-role exact members; excluded original members may have different roles.

### 3. Proposed pilot workload and scientific purpose

The proposed 120-group pilot (20 per archive-country and common role) selects one representative retained exact group per coarse family. Two independent ratings per representative imply 240 initial ratings, plus separate adjudication/calibration as needed. The purpose is to establish review feasibility, evidence sufficiency, and an independently assessed MFS/financial-security labelbook. This is a practical proposed balanced budget, not a statistical power calculation or a prevalence sample. Reported normal/nonspam is not verified legitimate or time-matched benign evidence, and reported fraud/smishing is not independently established MFS fraud.

The country tags denote archive attribution, not verified incident location; country, data source, collection procedure, language and class definition may be confounded. The other countries in the wider research scope are not represented by the seven-source message frame.

### 4. Next operational phase (28.4D)

The reported lower bounds establish capacity but cannot establish exact group membership, frame size or actual inclusion probabilities. The included aggregate-only reconstruction script will recheck the previous source identities, hashes, local aggregate authorization, profiles, native/role overlaps, 28.4B holdout counts and the actual input hash and 28.4C capacity report. It reconstructs the exact eligible post-exclusion frame in local memory, keeping original cross-country coarse ownership before exclusions, and rejects mixed-role retained coarse families from the primary frame.

It reports exact pure retained counts and hypothetical group sampling fractions (20/N if later approved) by stratum, plus a single aggregate commitment over the canonical primary universe. It exports no raw data, per-group hashes, record locators, samples, assignments or reviewer packets. The aggregate frame commitment is restricted internal provenance, not a public anonymization guarantee. Actual local frame reconstruction has not yet run. Twelve synthetic invariant tests pass; they do not establish actual dataset execution.

The separate approval register remains blank. Before drawing, verify non-overlap with previous pilots and calibration sets, freeze a seed and selection algorithm, obtain approval for the budget and scope of independent review, and verify the reviewer and adjudicator roles and privacy handling. Existing authorization for aggregate processing is not authorization for reviewer assignment or public release. Reapproval is not required if evidence of an existing applicable approval is available, but it must be recorded locally. Do not send private approval records, dataset messages or identifying information in chat or to GitHub.

### 5. Current gates

- Six proposed strata capacity: passed as reported.
- Exact frame freeze: pending local actual run.
- Pilot approval: not recorded; local output explicitly states false.
- Prior-pilot/coarse-family overlap: not yet established.
- Independent gold labels: zero.
- Sampling, reviewer packets, split assignments, model training, performance metrics: not performed.
- Release authorization: false.

Do not advance from feasibility to detector training on source labels; actual review and evidence-grounded endpoint decisions remain necessary.
