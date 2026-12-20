# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia
## D8.2D.28.3C — Three-source actual overlap result
**Date:** 19 December 2026 (US Central). **Classification:** Restricted internal aggregate. **Status:** Actual three-source subset complete; full regional study incomplete.

### Evidence boundary
The user reported the downloaded IN03 publisher reference as 595,987 bytes, SHA-256 649844f1c62a6b27e145eaf17a65f7010c56c390e11a794ea8329993a05ba71e, matching the prior locally audited canonical member digest. License screening of the exact Mendeley version indicated CC BY 4.0 (DOI 10.17632/f45bkkt8pr.1). The user affirmed applicable data-use rights, institutional scope, privacy controls and authority for local offline aggregate processing. This is researcher attestation and reported fresh-copy equality, not independent verification of the originating publisher download or approvals. The assistant transcribed user-provided console results and reconciled totals; original source bytes were not reprocessed.

### Actual source profiles
| Measure | BD_BTTC | BD_FSD | IN03 |
|---|---:|---:|---:|
| Rows | 10,283 | 523 | 5,971 |
| Exact normalized groups | 10,262 | 519 | 5,831 |
| Within-source duplicate excess rows | 21 | 4 | 140 |
| Within-source exact groups with multiple source labels | 1 | 0 | 34 |
| Typed coarse groups | 6,897 | 517 | 5,723 |
| Typed coarse groups with multiple exact keys | 547 | 2 | 54 |
| Largest typed coarse group (rows) | 2,174 | 3 | 8 |

Seven source hashes matched; three profiles completed; all source rows nonempty. Four other sources remained not authorized. Only three of 21 possible source pairs were compared. Two pairs were absent from the nonzero console list and thus reported zero under both overlap keys. BD_FSD versus IN03 shared two exact-normalized groups and two typed-coarse groups, none coarse-only, and no differences in retained literal source-label sets across the two exact groups. The label-set agreement is not independent adjudication or common semantic ground truth.

Combined coverage: 16,777 file rows, 16,612 source-specific exact groups, 16,610 distinct exact groups after subtracting the two shared groups, 165 within-source duplicate excess rows, 167 excess rows relative to combined exact group count, 13,135 distinct typed-coarse groups. There are 35 within-source conflicting exact-group counts, of which 34 occur in IN03. They are conflicts under the original source labels, not necessarily erroneous individual annotations.

### Research implications
First measured nonzero overlap between the Bangladesh archive's FSD and the India archive's IN03. This demonstrates why source-held-out evaluation needs cross-source duplicate and template grouping. Do not allocate the same normalized group to separate experimental partitions. Preserve independent labels and document cross-source co-residence; keep conflicting groups unresolved until adjudication. IN03's labels ham/spam/smishing and FSD's ham/scam are different source taxonomies; literal label agreement is not proof of equal semantics. The IN03 publisher describes Internet-derived and other upstream collections, so the archive's country label is not verified geography. No inference of shared criminals, campaigns, national fraud rates, or detector performance is supported. The 2,174-row BTTC typed coarse group remains a normalization sensitivity concern. The frozen Bangladesh human pilot is unchanged.

### Next phase
Prioritize obtaining the original PK01 publisher repository metadata and dataset reuse conditions (article: https://doi.org/10.1155/acis/4685873). The linked repository was not accessible via the web retrieval tool; article access does not establish dataset licensing. Inspect the existing Pakistan archive's captured repository metadata privately and locate a fresh authorized source copy. IN04 is an alternative next source: the GitHub repository https://github.com/junioralive/india-spam-sms-classification declares MIT and describes Msg/Label columns; upstream rights and publisher byte comparison remain pending. The remaining IN01/IN02 provenance and real/synthetic distinctions remain unresolved. No new actual samples, training, metrics, gold labels or public release.
