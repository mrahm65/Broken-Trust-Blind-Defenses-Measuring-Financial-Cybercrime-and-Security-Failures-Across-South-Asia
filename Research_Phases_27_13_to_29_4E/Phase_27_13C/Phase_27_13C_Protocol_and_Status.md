# Phase D8.2D.27.13C — Source Provenance, Leakage Prevention, and Independent MFS Candidate Review

**Research:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia  
**Date:** December 19, 2026  
**Classification:** RESTRICTED_INTERNAL — public release not authorized.

## Actual inherited evidence

The researcher executed Phase 27.13B locally and supplied aggregate output. Its 6 reported archive digests matched the previously retrieved dataset manifest, and 6 ZIP integrity checks passed. Five message corpora were audited; the sixth archive, Dismislab, is a documentary index. BengaliSMS had 7,005 rows and 517 any-brand keyword rows; BanglaPhish had 6,000 rows and 774 any-brand rows but is identified as synthetic in the earlier audit. A 1,205 shared normalized fingerprint overlap was reported between BengaliSMS and Bangalabarta; 38 shared fingerprints each were reported between BTTC and BengaliSMS/Bangalabarta. PhishBD-2026's earlier local audit is a separate URL benchmark with minimal lexical MFS brand coverage, a strong protocol shortcut, and no observation timestamp column.

## New work product

- Version-locked archive ingestion: the six expected digests are fixed from the actual preceding audit; changed or missing files cannot silently enter the analysis.
- Exact any-brand row counts and unique exact groups by the original source labels, not a sum of overlapping brand incidences.
- Exact normalized groups with mixed source labels, blank messages, and duplicate nonempty observations.
- Pairwise train/validation/test overlap and canonical-versus-split union membership.
- Cross-corpus exact normalized overlap for canonical/selected split views. Coarse masked-URL/number template families provide a sensitivity check, not verified campaign labels or translation relationships. The script does not include Bangalabarta's raw CSV as an additional corpus; previous Phase 27.13B evaluated raw separately.
- Available metadata fields and conservative predefined category counts, plus inventory of possible license/README/methodology documents. Arbitrary metadata values and raw messages are not emitted in the aggregate output.
- Optional rights-attested, private BengaliSMS candidate-locator queue, with maximum 10 per source-label × keyword-match stratum and separate blank review forms.

Eleven synthetic unit tests passed in the cloud development environment. **No new real archive data was read in that environment.** The researcher must run the audit locally. Source authenticity, provider licensing, actual translation families and human labeling remain unverified.

## Research validity and review

1. Inspect source documentation and acquisition provenance before claiming real data. The archive hash confirms identity against the previously reported bytes only. Record original source, publication/dataset version, access and retention rights, label procedure and transformation lineage.
2. Preserve the original label definitions (spam, smish, scam, ham, normal, promo, legitimate) without flattening them into one ground-truth category. Keyword matches suggest candidates, not verified MFS impersonation.
3. Document legitimate-message controls and non-keyword false negatives independently. Ordinary Bengali business terms (including common words for cash and development) and English brand-like terms can produce false matches.
4. Exact message grouping and coarse template masking do not substitute for multilingual translation sibling IDs, near-duplicate/semantic similarity or campaign linkage. Review the original dataset's metadata and freeze verified groups before any train/test partition; do not use BengaliSMS and its overlapping Bangalabarta derivative as independent evaluation sources.
5. Only if the rights and institutional requirements allow independent human access, sample a small blinded feasibility queue. Review scope first (MFS, non-MFS, uncertain); then fraud evidence, mechanism, source type and relevant trust boundary. Reviewers must distinguish actual evidence from synthetic examples and preserve uncertainty. The custodian holds the source-label and row-index mapping and releases minimized evidence to the reviewers separately. Human decisions remain blank.
6. A third, appropriately authorized adjudicator should resolve disagreements and preserve both decisions, rationale and provenance. Do not count AI as an independent human or treat agreement without evidence as a gold label.
7. The sample is for review feasibility, not deployment estimates. No detector accuracy, real-world prevalence, pre-harm timing or prevented-loss claim is supported.

## Status

| Milestone | Status |
|---|---|
| Inherited 27.13B observations reviewed | Complete |
| Offline audit script implemented | Complete |
| Development synthetic tests | 11/11 passed |
| New local real-data audit | Pending |
| Actual documentary source rights reviewed | Pending |
| Translation/campaign linkage validated | Pending |
| Review sample generated | 0 |
| Independent reviewer decisions | 0 |
| Gold labels | 0 |
| Public release authorized | No |

The immediate next action is the actual laptop-side audit and review of documentary source provenance. Do not move on to model training before these checks.
