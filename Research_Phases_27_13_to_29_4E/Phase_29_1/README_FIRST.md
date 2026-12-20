# Phase 29.1 — Manuscript methods and empirical corpus audit

Offline aggregate-only package. Start with the manuscript draft and Table 1–10. The two figures are included in PNG, SVG and PDF (vector for manuscripts). Statistical analysis plan is prospective and NOT APPROVED. No real records or reviewer packets are included.

## Verify and reproduce

Run `python verify_package.py` to validate the SHA-256 manifest. Optional: `python -m pip install matplotlib` if unavailable in your existing research environment; then `python build_manuscript_tables.py --out Rebuilt_Aggregates`. Choose a new output directory. The script reconciles the eight preserved summary files and regenerates CSVs, the summary and figures. It does not access raw datasets. Figures may differ bytewise across rendering libraries or versions; numeric tables should match. The inputs are researcher-reported aggregate console summaries, not independent raw-data verification.

## Local destination

C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_29_1_Manuscript_Methods_and_Empirical_Corpus_Audit

Internal use only. No release authorized; do not copy to the public GitHub repository. No sample draw, review, training, or metrics.
