# Dataset inventory by country (checked 2026-12-21)

Sources checked:
- the GitHub repo's `datasets/` folder (local clone)
- `Downloads\MFS Research\All dataset for financila reserach` (read-only, 5.9 GB, 339 files)

## Result in one line
Nothing in the Downloads folder is new data. All 39 zip, xlsx and PDF files there match, by SHA-256, files already audited in this project. The remaining folders hold earlier October analysis outputs (`grab_01`–`grab_10`, `MFS-upload`, `audit_outputs`), BERT models, papers and Phase 11 evidence. Those earlier outputs independently reproduce the current Findex and IPA numbers. They also surfaced 9 Bangladesh sources that were missing from the registry; those rows are now added, and the registry has 57 rows.

## Cross-checks with the October outputs
| Check | October output | Current | Verdict |
|---|---|---|---|
| Findex 2025 con22, all 5 countries | BD 16.4, IN 21.0, NP 8.7, PK 10.6, LK 10.9 | same | match |
| Findex 2025 con21 | PK 19.1, BD 12.7, IN 9.4, NP 6.3, LK 4.1 | PK 18.8, others same | small PK gap: Oct dropped don't-know answers from the denominator |
| IPA FCPS 2025 BD | 213 attempts, 60 lost money, 173 phone, 110 posed as financial company, 27 posed as agent, 133 involved mobile money | same counts | confirmed |
| IPA loss unit | median 16.7 = USD (matches the IPA report's USD 17) | – | resolved |

## Per country: what we hold
| Country | Survey (prevalence) | Official counts / reports | Text / URL | Gaps |
|---|---|---|---|---|
| Bangladesh | Findex 2025 + 2021; IPA FCPS 2025 + 2021; PRI 2021; TIB 2025; IPA TCI 2022-23 (agent mystery shopping) | BB Payment Systems Report 2025 (primary source); BFIU AR 2024-25; BB agent statistics; CID totals | 4 smishing corpora (heavy overlap); PhishBD / BanglaPhish / QR; Dismislab index | BB fraud split by channel; agent-side case evidence |
| India | Findex 2025; GSMA 2025; GASA 2025 | I4C / NCRP totals; RBI Ombudsman (manual download); NCRB (manual download) | SMS sets 1-6 (contaminated); 30 phishing URLs | NCRB and RBI files |
| Pakistan | Findex 2025; GASA 2025 | Banking Mohtasib AR 2025 (3 rulings coded); Open Data PK 2018-21; SBP FY26; PTA (manual download) | rafiyz sms.csv (excluded); Karandaaz report | Karandaaz corpus; Roman Urdu corpus |
| Nepal | Findex 2025 | Police CSVs 2019-25; FIU strategic analysis + AR; NRB payment-system reports | – | – |
| Sri Lanka | Findex 2025 | CERT 2022-25; FIU STRs; police 2024-25 | 10 phishing URLs | Police / CBSL tables |
| Bhutan | – | RBP yearbook 2025 | – | RMA reports (manual download) |
| Maldives | – | Police Q1-Q3 2024; NBS yearbook ch.8; FIU / MMA AR 2024 | – | Q4 2024 police file; FIU/MMA AR not yet mined |
| Myanmar | Findex 2021 (no scam items); Digital Swindles (self-selected) | UNODC 2026; Scam Haven; Myanmar Witness | – | no representative survey |
| Afghanistan | Findex 2021 (no scam items) | FinTRACA / DAB reports | – | no survey; post-2021 quality |

## Key Bangladesh figures added this round (checked against the source PDFs)
- **Bangladesh Bank Payment Systems Report 2025:**
  - 81,423 fraud cases, BDT 926.01 m
  - MFS fraud BDT 813.26 m, of which 742.56 m (91.3%) was not recovered
  - 699,605 MFS disputes worth BDT 1,539.83 m
- **TIB 2025:** share who were fraud victims: agents 17.0%, personal account holders 6.3%, merchants 1.6%.
- **PRI 2021 survey:** 9.3% of MFS users and about 13% of agents report fraud.
- Agents are hit 1.4–2.7 times as often as users, in two independent studies. This supports the agent trust-boundary thesis from the victim side.

## Housekeeping (Downloads folder)
- `21.../agent_timeseries.xlsx` is byte-identical to source 19 (agent banking statistics).
- The two CGAP 2016 zips differ (1.0 MB and 19.7 MB). Keep the larger one.
- `Phase11_1.../Verification_20` gives an I/O error. It is probably cloud-only or damaged; check it in Explorer.
- `models.zip` (1.6 GB) holds BanglaBERT, BanglishBERT and XLM-R weights. They are not data, so don't commit them.
- The repo's `datasets/<Country>/` folders are empty locally. That is expected: raw data stays out of git, and empty folders aren't tracked anyway.
