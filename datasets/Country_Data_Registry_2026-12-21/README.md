# Nine-country data registry (stage 1, 21 Dec 2026)

- `country_data_registry.csv`: 31 data items across Bangladesh, India, Nepal, Pakistan, Sri Lanka, Bhutan, Maldives, Myanmar and Afghanistan, with type, real/synthetic flag, status, licence, quality notes, research use and evidence tier.
- `findex2025_scam_rates_5countries.csv`: weighted scam-exposure and money-loss rates from Global Findex 2025 (con21, con22) for BGD, IND, NPL, PAK, LKA, with approximate 95% CIs (Kish effective n).
- `findex_scam_rates.py`: script that produces the table. Needs the Findex 2025 microdata, which is licensed by the World Bank and NOT included here. Download it from https://microdata.worldbank.org/catalog/7860.
- `nepal_new_reports_SHA256SUMS.txt`: checksums of the NRB oversight reports (2023/24, 2024/25) and the FIU-Nepal Annual Report 2024/25. The PDFs themselves are not redistributed; links are in the registry.

Tiers: Tier 1 = Bangladesh mechanism-level evidence; Tier 2 = countries in Findex 2025 with scam questions; Tier 3 = context from official reports only.
