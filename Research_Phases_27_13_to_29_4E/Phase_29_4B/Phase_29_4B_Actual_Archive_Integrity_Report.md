# Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## D8.2D.29.4B — Actual local publisher archive inventory results
**Date:** 20 December 2026  
**Classification:** RESTRICTED INTERNAL — NO PUBLIC RELEASE.

**Status:** Investigator-reported local inventory complete; aggregate reconciliation complete. Phase 29.4C separate-artifact metadata discovery is prepared, not performed on the laptop.

### 1. Evidence basis and actual results

The investigator supplied the complete JSON console output for Phase 29.4B and previously reported 29 tests run, 28 passed, one skipped. The specific skipped test reason was not in the supplied excerpt. The reported reference-register SHA-256 equals the exact earlier delivered registry digest (60c2b37b530f2a5ab8fc1083a04ebf73608ec8f87aa10e8726a814db877499b3). The expected byte total was independently recomputed from the frozen 20-entry register. The aggregate counts, digest, scan-coverage flag, and bytes reconcile. This is reconciliation of investigator-reported local execution, not direct remote access to the laptop.

| Quantity | Reported actual |
|---|---:|
| Registered publisher article documents | 20 |
| Exact local matches | 20 |
| Match rate | 100% |
| Expected bytes | 6,306,754 |
| Confirmed matching bytes | 6,306,754 |
| Nonmatching copies | 0 |
| Unreadable copies | 0 |
| Registered documents not located | 0 |
| Directory roots accepted | 2 |
| Directories examined | 149 |
| Directory/ZIP entries examined | 933 |
| Explicit ZIP files opened | 1 |
| Candidate copies checked | 20 |
| Local scope coverage | Complete within declared supported scope |

The scan reports no depth, entry, candidate or ZIP-member limits reached; no directory or ZIP read errors; no unavailable roots; 16 excluded directory entries by scanner design. This is not an unrestricted forensic search. No conflict among encountered copies was reported. The exact matches establish byte preservation relative to the previous register within the supported scope. The reported 20 matched copies correspond to 20 unique expected publisher documents; expected-byte count equals confirmed-byte count. They do not establish that the publisher assertions are true, that all payment episodes are independent, or that the files are historical original scam artifacts.

### 2. Evidence tiers and unresolved gaps

Phase 29.4A previously reconciled 18 hostname references across six linked case IDs/archives, from the Phase 27.12 candidate ledger. These six are not necessarily distinct campaigns, and not the full corpus of twenty registered documents. Four official reference candidates are not verified matched legitimate workflows. The Phase 29.4B scan authenticated **neither original payment content nor historical timing**; its zero verified scam artifacts, zero verified decision times, zero historical actor-access observations, and zero verified legitimate comparison workflows mean those were outside the hash-only scan, not that nothing exists on the laptop.

The next scientific gate for the proposed decision-point measurement is whether separately held original artifacts and independently supported timing/access evidence actually exist. A byte-identical publisher HTML document is a useful reproducibility record and may contain source-reported accounts, but cannot substitute for original message, authorized log, original screenshot, verified payment decision record, or independently verified comparable workflow. Do not infer pre-decision observability from report publication or file modification times.

### 3. Phase 29.4C — preparation of a local candidate-file discovery tool

The new offline script inventories file metadata and explicit ZIP central-directory metadata, looking for filename or directory hints of the twenty case IDs. It does not read file content or open ZIP member bytes, render HTML, make network requests, extract archives, visit suspicious addresses, or run an actual pilot. It excludes the known publisher filenames, the generated D8_Human_Annotation subtree, provider-snapshot subtree, Git folders, and linked directories while traversing broader roots. An explicitly selected evidence directory can be inventoried separately if permitted. Supported format categories include image/media, web capture, message export, structured records, documents, archives and other. A format is **not** the artifact type, content, authenticity, time, linkage, or payment outcome. A case ID hint is **not** confirmed linkage. Multiple hints are marked ambiguous; unlinked files remain unassigned. The scan reports file/member occurrences, not deduplicated artifacts. Traversal is bounded and may be partial. It cannot identify originals that lack useful names, and repeated overlapping inputs may contain copied representations; matching filename/path hints require local verification.

With optional private index enabled, the script records local paths and ZIP member names of case-hinted files for local examination. That private index **must remain local**; share only the reviewed aggregate JSON. No private locator, actual artifact content, account data, reviewer identity, suspicious URL or live endpoint is included in the delivered package.

22 synthetic regression tests passed on the build machine, including exact case-hint recognition, ambiguity, publisher exclusion, metadata-only scan, ZIP-member restrictions, aggregate privacy, output restrictions, and partial scan handling. Actual Phase 29.4C discovery output is pending.

### 4. Next decision and stopping conditions

After the local metadata run, use its private locator only as a checklist to identify original evidence that may actually support the payment workflow. If available, originally captured, independently authenticated and authorized records must be checked for provenance, integrity, episode match, actor access, event and decision time, historical availability, independently established outcome, and a verified legitimate comparison. Any uncertainty remains unknown. Do not send actual images/messages/receipts through chat or create real annotation packets merely because filenames match. The local scope confirmation authorizes only inventory of selected existing holdings; it does not establish actual annotation approval.

If no eligible original timed artifacts are held, stop trying to treat publisher pages as a pre-authorization measurement corpus. Consider (a) a narrower documentary reconstructability paper, or (b) separately authorized prospective/mock evidence acquisition with verified matched legitimate workflows. No real experiment or detector-performance claim is possible from these archive checks alone. Phase 28.4E pilot approval, independent review scope/personnel and separately held prior calibration overlap remain unresolved. No actual sample draw, reviewer decisions, gold labels, model training, detection metrics or public release in this phase.
