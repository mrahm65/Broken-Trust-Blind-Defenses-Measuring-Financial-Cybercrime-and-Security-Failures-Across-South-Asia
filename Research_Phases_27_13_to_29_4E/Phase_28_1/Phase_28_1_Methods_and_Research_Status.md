# Phase D8.2D.28.1 — South Asian Multi-Country Dataset Integrity and Eligibility Audit

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal  
**Status:** Local audit implementation and synthetic validation complete. Actual archive inventory and source/eligibility assessment pending researcher execution.

## 1. Research purpose and scope

Bangladesh Phase 27.14.2 passed the reported local 45-test suite and remains the deep empirical case study. The 124-item independent-annotation pilot remains separate; no Bangladesh pilot sample is drawn here. Phase 28.1 inventories the comparison data to determine which sources can support a defensible regional study. Country labels are directory/catalog hints; they are not verified country-of-origin classifications.

The eight additional archives were reported by the researcher in an earlier PowerShell inventory: India (1.82 MB), Pakistan (33.70 MB), Sri Lanka (11.55 MB), Nepal (4.33 MB), Afghanistan (35.64 MB), Bhutan (15.61 MB), Maldives (38.91 MB), Myanmar (6.27 MB). The sizes are researcher-reported approximate MiB values, not a new local measurement. Seven form the intended South Asia comparison scope with Bangladesh; Myanmar is a separate optional regional comparison, not automatically pooled.

This is a documentation and eligibility audit, not a classification benchmark, causal experiment, prevalence estimate, or completed cross-country result. In particular, a country-named archive may include global sources, duplicates, synthetic examples, survey questionnaires, raw microdata or reports. Nothing is assumed from its name.

## 2. Offline integrity and privacy protocol

The supplied standard-library Python implementation uses exact archive names from the prior console inventory and reads the originals without extracting files or contacting external services. Run it locally only under the applicable approved data-use and storage arrangements. Earlier reported institutional clearance does not automatically verify the scope or license of every new dataset.

- Record archive presence, byte count and SHA-256 of the bytes actually inspected.
- Inspect ZIP members directly in memory; read complete permitted members and verify ZIP CRC plus compute SHA-256. No executable, pickle, workbook macro, external link or suspicious content is executed or visited.
- Bound resource use: root archive 256 MiB, member 128 MiB, total uncompressed work 512 MiB per country (including inspected nested members), 32 MiB structured file profiling or nested ZIP payload, 10,000 non-directory entries per ZIP, one nested ZIP level, high compression expansion protection, 2 million records, 2,048 columns, 4 MiB field cap. Unsafe paths, symlinks, encrypted or ambiguous duplicate filenames, unsupported archive types, CRC failures, resource-limit exclusions and inaccessible material are explicitly marked. The limits are conservative engineering choices, not evidence of absence.
- Inventory reports, text/documentation hints, spreadsheets, statistical data files, images, code and model formats without executing or parsing them. XLS/XLSX/ODS, DTA/SAV and other non-supported tabular files require format-specific follow-up, as do PDFs and license/readme contents. GZIP and other nested archive formats are not unpacked; deeper nested ZIPs and excluded files remain partial.
- Profile CSV (comma-separated), TSV (tab-separated), UTF-8/UTF-8 BOM or explicit UTF-16 BOM only. Other encodings, delimiter formats, malformed records, duplicate normalized headers and size limits need controlled follow-up. JSON arrays of homogeneous-key objects and JSONL/NDJSON are supported; for JSON object wrappers only a single recognized list under data/records/items/rows is supported. These are structural checks, not source or label validation.
- Return aggregate column counts and counts of exact *allowlisted field-name aliases* by category (message, URL, label, time, source, survey, transaction, documentary, potential identifier, annotation). These are heuristics and may miss non-English or unexpected column names, or misclassify generic labels such as type/status/description. A current timestamp column does not establish historical observability.
- When exactly one recognized label field exists, report counts for allowlisted labels and numeric/boolean text literal values without mapping their meanings. Unknown values are pooled as OTHER_NOT_EXPORTED; empty values are MISSING. Multiple recognized label fields are not resolved automatically. Record well-shaped versus malformed counts. No ordinary row-level text, URLs, survey responses, identities, label examples, arbitrary header names or extracted documentation contents are exported.

Member names and member SHA-256 values are kept in the separate local private inventory to allow the researcher to identify candidate datasets without exposing raw data. Opaque member IDs are inventory ordinals scoped to that country and run, not stable record identities. The summary/console has no member names or complete member digests. The entire run is restricted, not a public release.

## 3. Source-aware triage

Prioritize candidate labeled text and URL datasets for domain-specific measurement **only after** their source documentation is verified. Profile categories are indicators:

| Observed schema or artifact | Candidate role | Required follow-up |
|---|---|---|
| Message and label-like fields | SMS/text annotation or separate text baseline | Authenticity, language, label definition, time, privacy, authorization |
| URL and label-like fields | Candidate historical URL study | Historical snapshots, source timing, independently verified positive/negative labels |
| Survey-like fields or survey/statistical files | Survey exposure, access, consumer-protection context | Questionnaire, weights, sampling frame, question equivalence; not URL/message ground truth |
| Documentary-like fields/reports | Incident/mechanism qualitative evidence | Publisher, dates, article anchoring, attribution limits |
| Transaction-like fields | Candidate financial measurement | Authorization, scope, population and facility, field interpretation and missingness |
| Unclassified or unsupported content | Unresolved | Format-specific safe inventory and documentation |

Multiple files may be train/test/full versions of the same corpus. Row counts are per file and **must not be summed** into independent incidents, datasets, or unique messages. No label in this audit is gold. Generic source labels (spam/ham, promotion/normal, 0/1, etc.) do not establish MFS-specific fraud. Missing recognized schema fields are not evidence of no fraud or no available data.

## 4. Cross-country overlap and comparability

Exact SHA-256 equality of complete non-archive file bytes identifies duplicated files, not repeated incidents or related operators. The private inventory allows resolving which originals overlap; aggregate reports contain within-country duplicate member occurrences and pairwise distinct shared file-digest counts across readable files. ZIP wrappers and unsupported outer archives are excluded from the overlap comparison to avoid counting both the bundle and its contents. A missing or non-comparable archive produces a null overlap count rather than a false zero. A partial comparison cannot establish absence of duplicates. File-level equality is not row-level leakage detection: re-encoded or split versions, near-duplicate messages, common templates and repeated surveys need separate audits.

Do not merge country corpora or use country names as fraud ground truth. Before comparative experimentation, establish verified country evidence, collection and publication periods, sampling designs, source licenses and consent/IRB scope as applicable, modality and label compatibility, and independent validation. Compare within compatible modalities and explicitly separate source or survey effects. Myanmar is optional, and will not be silently included in the South Asia estimand.

## 5. Actual output contract

The script creates a new local output folder outside Git and the source tree:
1. Phase_28_1_Aggregate.json — country-level status, anonymized member profiles, coverage and overlap diagnostics; inspect before sharing.
2. Phase_28_1_Archive_Status.csv — archive presence/size/hash/integrity and duplication totals.
3. Phase_28_1_Schema_Profiles.csv — member ordinals, data format, schema indicators and allowed-label aggregates.
4. Phase_28_1_Cross_Country_File_Overlap.csv — complete, partial or unavailable file-level pairwise overlap.
5. Phase_28_1_Member_Inventory_PRIVATE.json — private original member filenames, member hashes and profile mapping. Do not upload this file or use it as a public catalog.

ARCHIVE_INSPECTED indicates all members within the supported ZIP scanning scope passed CRC/hash and no nested archive blocker. It does **not** imply each file was semantically parsed, any actual country classification is correct, or that its data is eligible for experimentation. LOCAL_INVENTORY_WITH_BLOCKERS preserves partial results. Script exits successfully after writing a report even when some archive checks are blocked; inspect the actual status.

## 6. Synthetic validation and outstanding gates

31 unit tests passed on wholly artificial archives and schema examples, covering missing/corrupt archives, CRC, file overlap, duplicate names, traversal, symlinks, bounded nested ZIPs, resource caps, CSV/JSON/TSV profiles, label privacy, no overwrites, source/Git output protection, and unavailable overlap. No comparison archive from the laptop was read in the development workspace. Actual archive hashes, member counts, licenses, datasets and experiment eligibility remain unknown. No samples, real labels, human results, model training, detection metrics, or public release.

After the researcher runs the script, reconcile the aggregate and identify source-level documentation for Phase 28.2. Resolve archive blockers first; then obtain permission and institution-specific scope for actual data use, provenance and label/timestamp verification, and compatible evaluation design. Continue Bangladesh independent annotation separately once operational permissions are documented.
