# Stage 2 additions (2026-12-21)

- `country_data_registry.csv`: 47 rows (stage 1 had 31). 16 new rows covering BFIU 2024-25, CID totals, CCAF, IPA FCPS 2021/2025, Bangladesh Bank 2025 fraud totals, I4C NCRP, RBI Ombudsman, GSMA India 2025, GASA/Feedzai 2025 (India + Pakistan), SBP FY26, Sri Lanka CERT 2025, UNODC 2026, Lloyd's World Risk Poll (to verify), IPA comparison countries.
- `ipa_fcps_fraud_indicators.csv`: derived aggregates only (unweighted, Wilson 95% CI) from IPA Financial Consumer Protection Survey 2025 microdata. Microdata is NOT in this repo; get it from Harvard Dataverse doi:10.7910/DVN/VKOGM1.
- `stage2_new_reports_SHA256SUMS.txt`: checksums of 5 downloaded agency/industry PDFs. PDFs are not committed; links are in the registry.

Caveats: IPA sample = DFS users reached by phone, not all adults. GASA is an online panel and disagrees sharply with Findex (e.g. Pakistan 39% lost money vs 1.3% sent money in Findex) — treat as a definitions/sampling contrast, not a contradiction to resolve by picking one.
