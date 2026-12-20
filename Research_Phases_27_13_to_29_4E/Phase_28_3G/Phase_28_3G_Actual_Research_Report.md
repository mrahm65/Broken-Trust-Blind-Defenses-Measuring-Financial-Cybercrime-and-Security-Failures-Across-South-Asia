# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.28.3G — Six-source actual overlap results
**Date:** December 20, 2026 (client local date). **Classification:** Restricted internal aggregate.  
**Status:** Six-source local overlap analysis complete; Pakistan profile and all six associated comparisons pending.

### 1. Evidence and scope
This supplement transcribes the actual researcher-provided PowerShell console and derives aggregate arithmetic; it does not independently reprocess raw records or verify the original aggregate-file bytes. Original local audit folders and earlier supplements remain unchanged. The run reported seven source fingerprints matched and six sources authorized/profiled for aggregate overlap. IN01 fresh and registered publisher candidates both matched the prior audited member SHA-256 `4c2ea6d6c9303f6b7e27740cb3bbebde57ec3cc10ec7b7f9e565e99b5d483f16`. The candidate publisher repository (https://huggingface.co/datasets/bolewara/hinglish-scam-text-dataset) declares CC BY 4.0 and numeric source-label semantics 0 benign/legitimate, 1 scam/fraud. The source combines pre-existing SMS corpus material with curated and handwritten examples; neither financial-fraud label validity nor Indian collection geography is independently established. The researcher attested applicable data-use scope, upstream rights, institutional clearance and privacy controls, but underlying supporting documents were not independently inspected here.

### 2. Source profiles
| Source | Rows | Nonempty | Exact normalized groups | Duplicate excess (nonempty) | Exact within-source label-conflict groups | Typed coarse groups |
|---|---:|---:|---:|---:|---:|---:|
| BD_BTTC | 10,283 | 10,283 | 10,262 | 21 | 1 | 6,897 |
| BD_FSD | 523 | 523 | 519 | 4 | 0 | 517 |
| IN01 | 3,787 | 3,787 | 3,558 | 229 | 0 | 3,536 |
| IN02 | 2,272 | 2,271 | 2,261 | 10 | 0 | 2,173 |
| IN03 | 5,971 | 5,971 | 5,831 | 140 | 34 | 5,723 |
| IN04 | 2,267 | 2,267 | 2,053 | 214 | 0 | 1,987 |

IN01 has 3,040 source-label 0 records, 747 source-label 1 records, no blanks, 229 exact excess rows (6.05% of nonempty rows), 17 coarse groups with multiple exact keys and a largest coarse group of 14 rows. The five-source profiles remain consistent with the preceding run. Within-source exact label-conflict count remains 35.

### 3. Nonzero pairwise overlap
| Pair | Shared exact normalized keys | Shared typed coarse keys | Coarse-only shared keys | Literal source-label-set mismatch incidences |
|---|---:|---:|---:|---:|
| BD_FSD / IN01 | 2 | 2 | 0 | 2 |
| BD_FSD / IN03 | 2 | 2 | 0 | 0 |
| IN01 / IN03 | 3,279 | 3,267 | 7 | 3,279 |
| IN02 / IN04 | 2,052 | 1,986 | 0 | 0 |

The other 11 tested pairs had zero reported overlap under these key definitions; PK01's six pairs were not tested. IN01/IN03 share 3,279 of 3,558 IN01 exact keys (92.16%) and 3,279 of 5,831 IN03 keys (56.23%). Pairwise exact union: 6,110, including 279 IN01-exclusive and 2,552 IN03-exclusive keys (exclusivity only relative to the paired source). Exact Jaccard similarity: 53.67%. Seven shared typed coarse keys have no shared exact key for that pair. Previously identified IN02/IN04 near containment persists: 2,052 shared exact keys, covering 99.95% of IN04 and 90.76% of IN02.

**Interpretation of label differences.** The audit compares native label sets as strings, without semantic mapping. IN01 numeric strings and IN03 text labels are disjoint vocabularies, so all shared exact keys register literal label-set differences even if the intended concepts agree. BD_FSD/IN01 has the same issue. The 3,281 pairwise mismatch incidences are not 3,281 verified semantic disagreements or independent records; they require separate harmonization/adjudication. Generic spam, ham, financial fraud and smishing are not interchangeable.

### 4. Combined counts with inclusion-exclusion
- Source rows: 25,103; blank rows: 1; nonempty rows: 25,102.
- Sum of per-source exact groups: 24,484; within-source duplicate excess: 618 nonempty rows.
- Sum of pairwise exact intersections: 5,335; sum of per-source coarse groups: 20,833; sum of pairwise coarse intersections: 5,257.
- The only triangle in each nonzero overlap graph is BD_FSD/IN01/IN03. Its three-way exact intersection may be 0, 1 or 2, since each BD_FSD pair shares two keys. Its three-way coarse intersection is independently bounded by 0 through 2. All other triple and higher intersections must be zero because a nonzero triple entails nonzero intersections for each of its pairs.
- Distinct exact keys across the six sources: 19,149–19,151. This is 24,484 minus 5,335, plus the unknown triple intersection.
- Global nonempty duplicate excess: 5,951–5,953. Distinct typed coarse keys: 15,576–15,578. Exact totals will require a local aggregate three-way count, not further assumptions.
- Pair coverage: 15/21 (71.43%).

The bounded totals are not unique real incidents, campaigns, people or fraud events. Source-country archive designations do not verify origin or representativeness.

### 5. Experimental implications and remaining source
The audit demonstrates serious risk of cross-source leakage. Preserve both source IDs and lineage, prohibit shared exact or coarse groups spanning training/validation/test partitions, and account for the overlapping source families before a source-held-out experiment. Do not infer copying direction or common operators. Grouping can be conservative and should be validated; compare results under different normalization schemes. Hold disputed semantic labels for independent adjudication. The frozen Bangladesh pilot remains unchanged; no new sampling or training is authorized by these aggregate results.

PK01 is pending. Prior audit identified sms.csv, SHA-256 `4c830e5f522cf232c10123af000a4d0db6f89767cdac3b04c176fd5a2c960770`, 5,617 rows (fraud 1,119; normal 2,999; promotional 1,499). Its candidate paper is https://doi.org/10.1155/acis/4685873. Its data-availability statement points to https://github.com/rafiyz/Spam-SMS/tree/main; the previously captured repository metadata has license=null. Publisher-byte verification and applicable dataset reuse terms remain pending; article-level open access is not necessarily dataset-level permission. If the file is no longer publicly available, request an authorized copy and explicit scope from the author(s); do not infer permission from repository metadata or the paper alone. A successful seven-source run would cover 30,720 source rows and 21/21 pairs, not a completed validated South Asian benchmark.

No raw messages, URLs, phone numbers, private approval records, actual samples, new gold labels, training, measured detector performance, temporal validation or public release authorization are included or established.
