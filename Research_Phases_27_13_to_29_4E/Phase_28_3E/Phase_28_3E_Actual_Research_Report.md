# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.3E — Four-source actual overlap results
**Date:** December 19, 2026. **Classification:** Restricted internal aggregate.  
**Status:** Four-source local overlap analysis complete; full seven-source coverage pending.

### 1. Evidence and scope
This supplement is a transcription and arithmetic reconciliation of the researcher-supplied actual PowerShell console, not independent reprocessing of source records or verification of original aggregate-file bytes. The original local audit and earlier supplements remain unchanged. The previously reported Phase 28.3 synthetic tests passed. The run reports all seven expected source fingerprints matched, and four sources authorized for offline overlap. IN04's newly downloaded canonical CSV was reported to match its previously audited member exactly (238,896 bytes; SHA-256 `e6a28126d1c4ec9d805a10cd89f2de2bb63650532102e9f35ab05c909c3a79f3`). Source reference: https://github.com/junioralive/india-spam-sms-classification. The researcher recorded the repository MIT license and attested applicable upstream rights, privacy controls and institutional scope; those supporting documents were not independently inspected here.

### 2. Observed profiles
| Source | Rows | Exact normalized groups | Duplicate excess rows | Exact conflict groups | Typed coarse groups |
|---|---:|---:|---:|---:|---:|
| BD_BTTC | 10,283 | 10,262 | 21 | 1 | 6,897 |
| BD_FSD | 523 | 519 | 4 | 0 | 517 |
| IN03 | 5,971 | 5,831 | 140 | 34 | 5,723 |
| IN04 | 2,267 | 2,053 | 214 | 0 | 1,987 |

All four had zero blank-text rows. IN04 source labels: ham 1,522; spam 745. Its duplicate excess is 9.44% of rows (214/2,267); this is not the percentage of rows belonging to duplicates. Thirty-one IN04 typed coarse groups merge multiple exact keys, and its largest typed group has 27 rows. The BTTC dominant group remains 2,174 rows (21.14% of its corpus). The conflict groups reported for BTTC and IN03 must remain unresolved until independent adjudication rather than being voted away.

### 3. Reported pairwise comparisons
| Compared pair | Shared exact groups | Shared typed coarse groups |
|---|---:|---:|
| BD_BTTC / BD_FSD | 0 | 0 |
| BD_BTTC / IN03 | 0 | 0 |
| BD_BTTC / IN04 | 0 | 0 |
| BD_FSD / IN03 | 2 | 2 |
| BD_FSD / IN04 | 0 | 0 |
| IN03 / IN04 | 0 | 0 |

The console lists only the nonzero pair, and reports all six possible pairs among these four sources compared. Accordingly, the other five are recorded as observed zero under this normalization, not as untested. The two shared coarse groups also have shared exact keys. No shared exact group with different source-label sets was reported. This does not validate labels or rule out source reuse, translation, paraphrase or other undetected overlap.

Derived total rows: 19,044; distinct normalized exact keys across the four-source union: 18,663; within-source duplicate excess: 379; overall duplicate excess: 381; distinct typed coarse keys: 15,122. These union totals follow from the one nonzero pair, with no possible triple intersection given the reported zero pairs. They are key counts and not independent campaigns or real-world incidents. Typed groups are an exploratory normalization-based proxy, not campaign attribution.

### 4. Coverage and restrictions
Six of 21 possible comparisons (28.57%) have been run. IN01, IN02 and PK01 remain unprofiled; 15 pairs remain untested. These two archive-country designations do not establish geography of collection, national representativeness or a full South Asian benchmark. IN01 numeric source-label semantics remain unresolved; PK01 rights and source-byte verification remain pending (captured repository metadata reported no license). The existing frozen Bangladesh annotation plan is not changed by this supplement.

No raw text, URL/phone columns, locators or private approval records are included. Source-specific spam, ham, promotional, scam and smishing labels must not be equated with harmonized verified financial fraud or benign ground truth. No actual samples, independently adjudicated labels, model training, detector metrics, a time-matched negative dataset, or public release are established.

### 5. Next checkpoint
Verify the fresh IN02 canonical CSV against the Phase 28.1 audited digest `b1d78936cc18c0251d2f865f7ce190e9caccbb0164489624ba7507bc80303901` (255,834 bytes). Candidate publisher: https://huggingface.co/datasets/anmolshrivastav/scam-ham-india; file listing names `scam_hum_india.csv`. The card declares Apache 2.0 and mixed real/synthetic data. Save the unmodified file locally as IN02.csv; confirm the current version, upstream conditions and exact authorized analysis scope before enabling IN02 overlap. Keep this source in a mixed-origin comparison track, not an authentic fraud gold set. Do not draw samples or train models under this checkpoint.
