# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.3F — Five-source actual overlap results
**Date:** December 19, 2026. **Classification:** Restricted internal aggregate.  
**Status:** Five-source local overlap analysis complete; full seven-source coverage pending.

### 1. Evidence and scope
This supplement transcribes the researcher's actual PowerShell console and derives aggregate arithmetic. It is not independent reprocessing of the source records or verification of the original aggregate-file bytes. The prior original local audits and supplements remain unchanged. Seven expected source fingerprints matched. Five sources had researcher-recorded authorization for offline aggregate profiling. IN02's fresh and registered CSV hashes both matched the previously audited member exactly: SHA-256 `b1d78936cc18c0251d2f865f7ce190e9caccbb0164489624ba7507bc80303901`. Publisher reference: https://huggingface.co/datasets/anmolshrivastav/scam-ham-india. The publisher declares Apache 2.0 and describes mixed real and synthetic messages. The researcher attested upstream rights, privacy controls, and institutional scope, but the supporting documents were not independently inspected here.

### 2. Observed profiles
| Source | Rows | Nonempty | Exact groups | Excess duplicate rows (nonempty) | Exact label conflict groups | Typed coarse groups |
|---|---:|---:|---:|---:|---:|---:|
| BD_BTTC | 10,283 | 10,283 | 10,262 | 21 | 1 | 6,897 |
| BD_FSD | 523 | 523 | 519 | 4 | 0 | 517 |
| IN02 | 2,272 | 2,271 | 2,261 | 10 | 0 | 2,173 |
| IN03 | 5,971 | 5,971 | 5,831 | 140 | 34 | 5,723 |
| IN04 | 2,267 | 2,267 | 2,053 | 214 | 0 | 1,987 |

IN02 has one blank-text record, 1,377 ham and 895 spam source-label rows (counts include the blank-text record). Its largest typed coarse group has 12 rows and 48 typed keys merge multiple exact keys. Duplicate excess is 10 of 2,271 nonempty rows. The 35 within-source exact label conflict groups (BTTC 1; IN03 34) remain unresolved. Source-reported labels are not independent gold labels.

### 3. Major empirical finding: IN02 and IN04 near containment
The ten reported pair comparisons contain only two nonzero pairs: BD_FSD/IN03 (2 shared exact and 2 shared typed coarse groups) and IN02/IN04 (2,052 shared exact and 1,986 shared typed coarse groups). Other eight tested pairs have zero reported overlap under these normalizations. Both nonzero pairs have zero reported typed-coarse-only shared groups and zero shared exact groups with different source-label sets. That does not independently verify label correctness.

IN02 and IN04 have 2,261 and 2,053 exact normalized keys, respectively. The intersection of 2,052 keys represents **99.95% of IN04 keys and 90.76% of IN02 keys**. Their exact-key union has 2,262 keys: 209 exclusive to IN02, one exclusive to IN04, and 2,052 shared. Their exact-key Jaccard similarity is 90.72%. At the typed coarse-key level, 1,986 keys are shared (99.95% of IN04 coarse keys; 91.39% of IN02 coarse keys).

These figures establish near containment of normalized key sets, not direction of copying, row multiplicity in the overlap, shared author attribution, authenticity, temporal origin, or fraud prevalence. Evidence is compatible with shared upstream data. Do not use the two datasets as independent train and test sets. Preserve both source IDs and lineage; group shared exact keys and typed coarse keys globally before any split. Consider a joint source family for sensitivity analyses, and only evaluate source-exclusive keys as a diagnostic (IN04 has just one), not as a meaningful independent validation population. This is a recommendation, not a split or deduplication of the original files.

### 4. Derived combined counts
* Total source rows: 21,316; one blank; 21,315 nonempty rows.
* Sum of per-source exact-group counts: 20,926.
* Within-source nonempty duplicate excess: 389.
* Five-source union of distinct exact keys: 18,872; global nonempty duplicate excess: 2,443.
* Typed coarse-key union: 15,309.
* Ten of 21 candidate pairs analyzed (47.62%); 11 remain untested.

The union arithmetic subtracts the two observed pairwise intersections from the sums; because the only nonzero pairs are disjoint as source pairs, no triple intersections can occur under the reported keys. These totals do not represent independent campaigns or real incidents. The two country archive designations do not establish national representativeness or message collection geography. The previously frozen Bangladesh annotation plan remains unchanged.

### 5. Remaining gates and next checkpoint
IN01 and PK01 are not yet authorized for overlap. The IN01 candidate repository is https://huggingface.co/datasets/bolewara/hinglish-scam-text-dataset/tree/main. Its documentation describes 3,787 examples, JSON format, CC BY 4.0, code 0 as benign and 1 as scam/fraud, and a mixture of English SMS Spam Collection records, curated examples and handwritten Hinglish examples. This is candidate publisher-declared coding, not independent financial-fraud label validation; upstream data-use terms and version must be verified. Expected previously audited IN01 canonical member: data.json, 472,689 bytes, SHA-256 `4c2ea6d6c9303f6b7e27740cb3bbebde57ec3cc10ec7b7f9e565e99b5d483f16`. Verify the fresh file against that digest before registering as IN01.json and confirming scope. PK01 publisher bytes and reuse terms remain pending.

No raw messages, URLs, phone numbers, private authorization records, actual samples, new gold labels, trained detector, measured performance, temporal validation or public release authorization are included or established.
