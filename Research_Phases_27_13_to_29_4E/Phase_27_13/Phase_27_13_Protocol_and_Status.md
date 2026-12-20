# Phase D8.2D.27.13 — Prospective Phishing Intelligence Collection and Human-Reviewed Pilot

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Prepared:** 2026-12-19 (Baton Rouge)  
**Classification:** RESTRICTED INTERNAL — NO PUBLIC RELEASE  
**Status:** STARTED; offline intake software tested on synthetic fixtures. Actual collection and human-reviewed pilot not started.

## 1. Correct inherited state

The Phase 27.12 archive, SHA-256 `21564f8f76ce28d25abe2e855fcda210d5c54045d09200020d33c13f2c64a6bc`, was read and its reported status retained. It has 18 candidate hostnames across 13 provisional groups, 20 locally validated source-archive hashes, 18 validated source anchors, and 0 acquired provider bytes, independent gold labels, and matched benign controls. Those candidate hostnames are documentary evidence, not a verified phishing training set. No Phase 27.12 label or experimental metric is promoted here.

This separate prospective study is deliberately not a substitute for recovering October historical snapshots. Observations collected now cannot establish knowledge before earlier victim exposure.

## 2. Provider access and intended collection

Official documentation reviewed 2026-12-19:

| Source | Evidence offered | Role and constraints |
|---|---|---|
| PhishTank developer documentation (https://www.phishtank.org/developer_info.php) | Hourly online verified feed, reported and verified time fields | Intake source after permitted access. Manual download or authorized API use; retain actual acquisition time. Community verification is a provider-level signal, not independent human gold. |
| Tranco (https://tranco-list.eu/) | Dated and permanently identified domain rankings | Candidate popularity/control sampling frame only. The domain rank is not a verdict on a particular page, time, or transaction. Respect provider attribution/licensing. |
| OpenPhish academic program (https://www.openphish.com/academic_use.html) | Academic applicants may receive time-limited feed access and a 30-day archive | Optional corroborating source only following approval and explicit researcher/reviewer access rights. Application is not sent. |
| OpenPhish terms (https://www.openphish.com/terms.html) | Terms constrain research use and disclosure of proprietary information | Do not distribute the feed, its URLs, or derived records absent permission. Obtain separate authorization if human reviewers need access. |

No new raw provider file was downloaded this phase; the official pages are documentation only. Phase 27.12 recorded DNS failures for provider acquisition. The workspace has not independently authenticated a feed file or access grant.

## 3. Proposed feasibility pilot (must be frozen before first eligible collection)

- Primary geographic and service scope: Bangladesh mobile financial services and agent-assisted banking impersonation, initially bKash, Nagad, Rocket and relevant Bangladesh agent-banking services. Geographic expansion must be separately justified.
- Target unit: exact URL plus provider observation timestamp and source identifiers. Count unique observations separately from registrable-domain groups and campaign groups. Provider-reported URLs are handled only as offline text.
- Proposed sampling window: 14 consecutive calendar days beginning on the first pre-registered prospective capture day. Capture at one fixed UTC slot daily, proposed 00:30 UTC; record true completion UTC and missed/delayed captures. A daily pilot misses within-day churn and cannot estimate minute-scale detection latency. Agree on the slot and start before any eligible capture; do not retroactively register older observations as prospective.
- Screening: define and freeze an exact target-brand and service alias dictionary, version/hash it before reading feed content. Screen the provider's target metadata under that dictionary; manual independent relevance adjudication follows, including unknown-target records if an independently defined sampling stratum is authorized. Do not equate an unknown target with a non-scam.
- Proposed feasibility goal: 20–30 independently reviewed in-scope provider candidates and up to an equal number of independently verified controls; retain all eligible records if fewer. This is a workflow pilot, NOT a powered detection evaluation. Log the eligible frame and selection probability; use fixed-seed selection within prespecified strata when eligible records exceed capacity. Deduplicate exact repeated observations without losing timestamps, and assign campaign groups after review.
- Retain original capture bytes, receipt hash, actual download timestamp, source-native identifiers, access record, provider identity evidence, schema/check status, and a documented review trail. Freeze raw data; corrections are new versions, not edits to original receipts.
- First observation is the first captured snapshot containing a record; a provider's reported/verified times are separate. A capture is not necessarily attack onset, exposure, harm, or a detector alert. Missing captures and provider coverage bias are censoring/selection problems, not negatives.

## 4. Comparison design and adjudication

Use legitimate workflow examples collected within the same prospective observation window, matched on service type, brand/region when possible, unit type and timestamp. For example, verify authorized public business workflows with independent institutional documentation and an approved time-stamped snapshot method. Do not conduct financial transactions or provide credentials. Do not collect third-party browsing histories without authorization.

A Tranco popularity sample may be retained as a separate exploratory sampling frame; it is not comparable to a threat feed without an explicit design accounting for collection differences. If no common measurement population can be defined, report only descriptive pilot results, not real-world FPR, prevalence, or precision. Confirm legitimate behavior at the matched observation cutoff with independent evidence; absence from a phishing feed does not establish benignness. Keep unmatched candidates explicit rather than forcing matches.

Two qualified human reviewers must independently judge each permitted evidence unit with blind labels: MALICIOUS, BENIGN, UNCERTAIN, OUT_OF_SCOPE. Each records independent evidence references, observation time, decision time, reviewer ID, scope, reasoning and attestation. The adjudicator records both locked decisions, conflict status, evidence and final label, plus an explicit human sign-off. AI can support organization, but cannot authenticate reviewer identity or produce human decisions. Reviewers must be authorized recipients of provider materials; do not circulate licensed data merely because a reviewer is on the project.

Use header-only templates for A, B, adjudicator and private capture log. Their empty state is intentional. Reviewer IDs/evidence pointers are to be generated from actual lawful captures, not invented here.

## 5. Evaluation gates

- Before modeling: establish source and capture provenance, permission scope, independent positives and same-window independently reviewed legitimate controls, relevant sampling population, valid temporal observation cutoffs, tenant/shared-host grouping, and approved grouped temporal holdouts.
- Freeze feature eligibility as of a preregistered index decision timestamp. Later verdicts, later CT/DNS metadata and retrospective reports are not contemporaneous features. Avoid live queries to malicious sites; use authorized historical or prospectively captured passive data.
- Detection accuracy, pre-harm protection and prevented losses remain unsupported until real gold labels, appropriate denominators, and event timing exist. A small workflow pilot estimates feasibility only. Report source bias and uncertainty; plan larger sample size and event definitions before claims.
- A capture receipt's SHA-256 proves byte-level integrity, not origin/authenticity or legality. Manually confirm origin from authorized provider evidence; do not conflate programmatic structural pass with approval.
- All datasets, identifiers, reviewer details, licensed source contents and operational receipts remain private. The public project repository may only receive a separately reviewed sanitized progress note. Public release authorization is NO.

## 6. Actual Phase 27.13 execution results

| Item | Result |
|---|---|
| Phase 27.12 upstream ZIP read and hash checked | 1 |
| Official provider documentation pages reviewed | 4 |
| Offline registrar implemented | Yes |
| Synthetic tests run/passed | 15/15 |
| Provider snapshots registered | 0 |
| New actual provider records | 0 |
| Independent human decisions | 0 |
| Independently verified matched controls | 0 |
| Experimental metrics | 0 |
| Public release | NO |

The software currently supports local PhishTank CSV/CSV.GZ and Tranco CSV/CSV.GZ. It does not download feeds, parse OpenPhish, establish actual capture authenticity, assign labels, sample targets, or generate metrics. Human and governance verification remain external tasks. The schedule, scope and pilot size are proposed choices requiring approval. The first genuine evidence milestone is one captured and independently provenance-reviewed provider snapshot. No further measurement phase should be declared complete until this occurs.

