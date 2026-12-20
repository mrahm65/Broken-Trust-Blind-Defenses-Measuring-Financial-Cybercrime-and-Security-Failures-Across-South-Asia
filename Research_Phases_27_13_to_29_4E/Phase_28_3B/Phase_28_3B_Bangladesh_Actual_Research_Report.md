# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia
## D8.2D.28.3B — Bangladesh Actual Overlap Audit (subset)
**Date:** 19 December 2026 (US Central). **Classification:** Restricted internal aggregate. **Status:** Actual Bangladesh subset audit complete on researcher laptop; regional overlap audit incomplete.

### Evidence
Researcher confirmed applicable clearance/privacy controls and local operational authorization for BD_BTTC and BD_FSD via the private authorization workflow. This is researcher attestation, not independent verification of institutional records. The researcher supplied console output reporting 7/7 matching source hashes, unambiguous candidate schemas, and authorized profiles for the two Bangladesh sources. The five India/Pakistan source candidates remained not authorized for overlap. The original aggregate JSON and source archives were not reprocessed in this supplement; these values are transcribed and arithmetically reconciled from reported console output.

| Measure | BD_BTTC | BD_FSD |
|---|---:|---:|
| Source rows | 10,283 | 523 |
| Nonempty text rows | 10,283 | 523 |
| Exact-normalized groups | 10,262 | 519 |
| Exact duplicate excess rows | 21 | 4 |
| Exact groups with conflicting source labels | 1 | 0 |
| Typed coarse groups | 6,897 | 517 |
| Typed coarse groups containing multiple exact keys | 547 | 2 |
| Largest typed coarse group (rows) | 2,174 | 3 |

Only 1 of the 21 possible seven-source pairs was compared: BD_BTTC versus BD_FSD, a within-Bangladesh inter-corpus comparison. The delivered auditor prints a pair in the nonzero list if either shared exact-normalized groups or shared typed-coarse groups exceeds zero. The empty nonzero list therefore supports zero under both keys for this one pair. It is not evidence of zero overlap across all seven corpora. In total the two profiles contain 10,806 rows, 10,781 exact-normalized groups, 25 excess duplicate rows and 7,414 typed coarse groups. The 2,174-row dominant BTTC typed group accounts for 21.1417% of BTTC rows (approximately 21.14%). Coarse masking deliberately merges some distinct texts; these are conservative template-group diagnostics, not confirmed campaigns. Exact normalized duplicates are not necessarily exact byte duplicates.

### Interpretation
Source hash/reported row counts match previous evidence. BTTC's single exact-normalized group with divergent source labels remains a label-quality concern; no independent adjudication has been made. The dominant coarse group could strongly distort ordinary random row splitting; preserve group-aware holdout design and separately assess normalization sensitivity. The earlier Bangladesh frozen pilot is not modified. Zero observed inter-corpus overlap under two normalization rules does not prove independent collection, no translated/paraphrased duplicates, distinct campaigns, or detection generalization.

### Next
Prioritize Indian archive IN03 for the next authorized source-lineage comparison because the Mendeley v1 record (https://doi.org/10.17632/f45bkkt8pr.1) declares CC BY 4.0, reports 5,971 rows and matching source-label counts, and describes upstream sources. Archive-country attribution is not verified: the publisher reports Internet-derived material and acknowledges other collections. Exact publisher byte comparison and relevant reuse/privacy and institutional scope remain pending for IN03. Verify the authorized canonical copy against the prior local file, then include it only if applicable scope and privacy controls are confirmed. Other India and Pakistan sources remain unprocessed until eligible. No raw text, gold labels, sample draw, training, detection metrics or public release.
