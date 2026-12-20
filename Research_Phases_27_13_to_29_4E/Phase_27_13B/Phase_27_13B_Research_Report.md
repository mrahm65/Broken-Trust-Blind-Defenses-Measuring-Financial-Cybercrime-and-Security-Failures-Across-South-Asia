# Phase D8.2D.27.13B — MFS-Specific Evidence Coverage and Cross-Dataset Audit

**Project:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** Restricted internal research analysis; no public release of the original corpora.  
**Evidence basis:** Aggregate PowerShell/Python results produced on the researcher's Windows laptop and pasted into the conversation. The assistant did not access the raw archive files or independently execute the audit on the laptop.

## 1. Real observed results

All six reported ZIP CRC checks passed. Their six supplied SHA-256 digest strings match the previously retrieved GitHub dataset manifest for FSD, BTTC, BengaliSMS, Bangalabarta, BanglaPhish and Dismislab. This comparison establishes consistency with that prior catalog on the basis of the reported digests; it does not establish original publisher provenance, label validity, license clearance or independent raw-file verification.

Canonical full views (rather than adding the full file to its distributed splits):

| Corpus | Rows | Unique normalized nonempty messages | Any brand keyword rows | Share of rows |
|---|---:|---:|---:|---:|
| FSD | 523 | 519 | 10 | 1.91% |
| BTTC | 10,283 | 10,262 | 431 | 4.19% |
| BengaliSMS | 7,005 | 6,996 | 517 | 7.38% |
| Bangalabarta clean | 1,205 | 1,205 | 77 | 6.39% |
| BanglaPhish master | 6,000 | 5,416 | 774 | 12.90% |

The Bangalabarta raw variant separately reports 2,772 rows, 1,205 normalized unique messages and 127 keyword rows. Do not add this to the clean view. The normalization in the current script is NFKC, case-folding and whitespace collapse; unique counts are not necessarily directly comparable to earlier stronger normalization rules. A difference between row count and unique nonempty messages may include blank rows, not only duplicates.

## 2. Material research findings

- The entire Bangalabarta archive fingerprint union (1,205, as inferred from its full clean/raw views and split structure, with 1,205 shared fingerprints reported) is strongly overlapping with BengaliSMS. There are also 38 shared fingerprints each for BTTC–BengaliSMS and BTTC–Bangalabarta. The split/master union size should be explicitly printed in the next run to confirm complete containment. Do not use Bangalabarta as independent external validation of BengaliSMS.
- FSD has exactly two bKash keyword incidences in records with the source label scam. BTTC shows 181 brand–SPAM incidences (not necessarily unique messages); spam is not the same as verified financial fraud.
- BengaliSMS has 334 smish-labeled brand incidences (77 DBBL, 90 Nagad, 14 Rocket, 2 Upay, 151 bKash); rows may match multiple brands. The output does not establish the exact number of distinct smish rows with any brand keyword. The full corpus has 517 any-keyword rows across all labels.
- BanglaPhish has 600 scam-labeled brand incidences, 175 legitimate-labeled incidences, and 774 any-keyword rows across both labels. The previous audit identifies this corpus as synthetic; it is suitable for separately identified controlled benchmarking subject to rights, not for estimating real-world scam prevalence or deployment effectiveness.
- FSD, BTTC, BengaliSMS, Bangalabarta and BanglaPhish have their original source label vocabularies. Do not merge scam, smish and spam into an interchangeable positive class without a documented outcome definition.
- Dismislab is an investigation index, not a recognized message corpus: the script did not identify a usable message column. Its printed zero overlap is *not evaluated*, not a demonstrated disjoint corpus. It should enter the study via documentary evidence and case linkage.

A keyword signal does not make a message MFS-related, malicious, legitimate or an impersonation attempt; Bengali brand strings can also have ordinary meanings, and messages may contain several brands. The earlier brand keyword patterns may miss transliterations, misspellings and indirect service references. No message text was shared, no new labels were assigned, no provider telemetry was acquired, and no detector was trained.

## 3. Decisions

1. Prioritize BengaliSMS for an MFS-message *candidate* review, subject to provenance, original/translated relationship and permitted use verification.
2. Keep BTTC as a separate source with channel-specific analysis and distinguish spam from financial scam evidence. Prior research reports substantial channel confounding (most BTTC spam was Telegram).
3. Keep BanglaPhish as a synthetic controlled benchmark, never conflate with real observed messages.
4. Exclude Bangalabarta as an independent test source against BengaliSMS, and audit near-duplicates, translation siblings and all split overlaps before any benchmark.
5. Keep Dismislab investigations as a case-linked documentary evidence stream rather than a message corpus.
6. The Phase 27.13A URL audit found 4 phishing-labeled MFS hostname keyword incidences and a 90.56% whole-corpus protocol-only agreement with PhishBD source labels. PhishBD is not the primary MFS ground-truth corpus and lacks observation timestamps in the supplied schema.
7. Do not start training or imply pre-harm detection claims from these results. The data rights, label lineage, real-vs-synthetic distinction, source/temporal cutoffs, independent reviewer labels and dataset sampling scope remain to be confirmed.

## 4. Next milestone: Phase 27.13C — source provenance and independent MFS candidate review

Inspect each archive's documentation/licensing and source fields locally; determine whether original observations, translations, synthetic messages, or inherited labels are present. On the original datasets, compute exact any-brand per-label counts, deduplicate exact and near-duplicate text, link parallel translations/template families, and quantify train/validation/test overlap separately. Build a private, stratified review sample with independently reviewed scope, fraud mechanism and legitimate controls rather than using keyword hits as gold truth. Any label disagreements require documented resolution. Human review and permitted access remain unresolved; do not export raw messages or fingerprints to GitHub.

## 5. Storage

Original laptop data: C:\Users\saidu\Downloads\MFS Research\All dataset for financila reserach\All dataset  
Suggested new local phase output directory: C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13B_MFS_Cross_Dataset_Audit

This report and related CSV/JSON files contain aggregates of the pasted output only; their internal classification and release status remain unchanged. Do not replace the original corpus or publish unrestricted data.
