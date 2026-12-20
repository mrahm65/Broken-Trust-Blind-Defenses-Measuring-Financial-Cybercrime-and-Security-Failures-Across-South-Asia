# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## Phase D8.2D.29.4C — Actual metadata discovery and original-evidence feasibility

**Date:** 20 December 2026. **Classification:** RESTRICTED INTERNAL. No public release.

The investigator's reported local scan completed within the supported declared scope. The actual JSON console output is included as a transcription, with reconciled format counts and summary. The assistant has not accessed the private index, source artifacts, or investigator laptop. Counts are file or ZIP-member occurrences, not unique artifacts, payment incidents, or verified case linkages.

### 1. Actual results and conservation

| Metric | Investigator-reported count |
|---|---:|
| Directory roots accepted | 2 |
| Directories examined | 50 |
| Entries examined | 189 |
| Regular file occurrences | 129 |
| ZIP file member occurrences | 10 |
| Total file/member occurrences | 139 |
| Registered publisher-filename occurrences excluded | 20 |
| Nonpublisher occurrences | 119 |
| Single-case filename hint | 6 |
| Multiple-case ambiguous filename hint | 0 |
| No recognized case filename hint | 113 |
| Distinct registered cases with at least one other filename hint | 2 of 20 (10%) |
| Registered cases with no separately recognized filename hint in scan | 18 of 20 |
| Private locator index rows | 6 |

Conservation: 129 + 10 = 139; 139 - 20 = 119; 6 + 0 + 113 = 119. Scan coverage complete within supported scope was reported, with one excluded directory, no link/Git skips, read errors or budget/depth limits reached. Earlier Phase 29.4B independently reconciled the investigator's 20/20 publisher archive hash matches; the exclusion count here is filename-based, not another rehash.

| Format hint | Case-linked filename | Unlinked | Total |
|---|---:|---:|---:|
| Structured record | 5 | 94 | 99 |
| Document | 1 | 5 | 6 |
| Web capture | 0 | 14 | 14 |
| Image/media | 0 | 0 | 0 |
| Message export | 0 | 0 | 0 |
| Archive or other | 0 | 0 | 0 |
| **Total** | **6** | **113** | **119** |

The two case hints are filename-based only. There is a structured record format in both hinted cases and a document format in one; the per-format case counts are nonexclusive. The 14 unlinked web capture-format occurrences have not been classified as publisher, original or legitimate pages. They are not in the six-row private locator index. The 94 unlinked structured-record occurrences likewise may include research tables, document indices or original records; this scan does not settle the issue. A broad scan does not search every possible folder, content, archive nesting or case-linkage convention. The prior scanner's excluded generated annotation/provider subtrees and other unsupported holdings are out of scope.

### 2. Scientific interpretation

Only 2/20 case labels have a nonpublisher filename hint, **not** 2/20 verified original payment episodes. No case-linked image/media, web capture or message export formats were discovered, but this does not prove historical unavailability of screenshots, messages or originals. The six case-associated formats are candidates for local holdings identity triage. They could all be research-generated tables or derivative reports. No original artifact, payment decision time, historical actor access, independently matched legitimate control, or adjudicated outcome was established by filename/format scanning. The historical SHA-256 match of publisher archives supports reproducibility of the documentary corpus, not the truth of publisher claims or a causal security experiment.

The proposed main paper requires verified pre-decision evidence, independently established timing/access, matched legitimate workflows, and human reference outcomes under appropriate recorded scope. The current documentary stream is not yet adequate for a real pre-authorization observation study. Avoid continuing to add generic metadata audits as a substitute for these evidentiary requirements.

### 3. Phase 29.4D — focused holdings-identity triage of six private leads

This package includes an interactive, offline script that reads only the earlier six-row private filename index. It checks that the file has the expected schema, six single-case hints, five structured formats and one document format, and two case hints. It then asks the investigator for the holdings identity of each occurrence using existing knowledge and permitted provenance documentation. The five allowed operator categories are:

1. Research-generated/derivative (known as such).
2. Publisher or secondary reporting document (known as such).
3. Potential original record, still unverified (reasonable provenance lead, not an authentication).
4. Other known nonoriginal material.
5. Unresolved/not assessed; use this when unsure or not authorized.

No automatic inference from extension or name, no actual artifact contents opened, no file downloads, no suspicious website interaction, no independent decisions or actual labels. The script records local operator-triage decisions and a separate reviewed aggregate. The six occurrences are all triaged; this is not a sample draw. It counts potential original occurrences and filename case hints, not distinct originals. The input private locator remains local; the private output includes local row/case hints and must not be uploaded. The tool cannot establish that a self-reported category is correct. The package's manifest and regression tests certify software integrity/behavior only. 14 regression tests passed in the build environment.

### 4. Decision following the triage

- If any occurrence is a potential original, determine whether a separately documented provenance source, acquisition date, matching case, actual endpoint timing and lawful access record are held under approved scope. Do not claim these until independently established. Actual annotation and human outcome review require separate readiness gates.
- If all six are known derivatives or unresolved, the case-linked stream has no operator-identified original lead. Check whether any of the unlinked web capture/structured records, separately stored authorized receipts, or other approved holdings have independently established provenance. Do not assign them by guessing. No actual content inspection is authorized by the metadata scan.
- If original timed evidence remains unavailable, narrow the study to documentary reconstructability and independently measured corpus dependencies, or design a separately authorized prospective or sandbox study with legitimate comparisons. Stop claiming a real-world pre-authorization classifier or intervention benefit until data and independent verification justify it.

Phase 28.4E's pilot approval, independent review scope and prior-calibration exclusion remain unresolved. No original verified record, gold label, training, detection metric, sample draw or public release is asserted here.
