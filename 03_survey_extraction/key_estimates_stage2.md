# Stage 2 – Bangladesh survey extraction (computed 29 Oct 2026; originals untouched)

## Shapes (rows x cols; exact duplicate rows; fully empty columns)
| Dataset | Rows | Cols | Dup rows | Empty cols | Fraud/agent/PIN keyword variables |
|---|---|---|---|---|---|
| IPA 2025 Bangladesh | 1,032 | 1,184 | 0 | 3 | 408 |
| IPA 2021 Bangladesh | 605 | 446 | 0 | 69 | 123 |
| Findex 2025 Bangladesh | 1,000 | 199 | 0 | 2 | (no labels in CSV) |
| Findex 2021 Bangladesh | 1,000 | 114 | 0 | 4 | (no labels in CSV) |
| TCI fieldwork 2022 | 4,428 | 191 | 1 | 31 | 20 |
| TCI fieldwork 2023 | 1,565 | 88 | 0 | 4 | 17 |

## IPA 2025 (purposive, UNWEIGHTED: descriptive only)
- Fraud attempt ever 395/1,032; in last 12 months 213. Successful fraud ever 128; last 12 months 60.
- Among 213 attempts (12 mo): phone call 173, SMS 22, social media 9, messenger 9.
- Claimed identity: financial-service-company rep 110; no identity 44; mobile money/banking AGENT 27; government/police 9; friend/family 6.
- Service involved: mobile money 133; not service-specific 43; other account 16; bank account 9.
- Ruses (multi-response): prize/money 99; account problem 75; reverse a fake payment 61; fake investment 26; family/friend help 22.
- Response: told an agent 55; told provider 27; told government 16; no action 17.
- Successful fraud (n=60 with amount): mobile money 45; median amount 16.7, mean 43.2, max 317.5 (CURRENCY UNIT UNVERIFIED – check codebook); 28 of 128 lost money to a fake app.

## Findex 2025 Bangladesh (weighted with `wgt`; reproduces the Phase 5.3 numbers)
- con21 (scam text/call): weighted 12.69% yes; 86 yes of 791 valid answers (208 not asked/missing -> denominator is valid answerers, not all 1,000).
- con22 (sent money, asked of con21 yes): weighted 16.39%; 14 yes of 86 -> very small base; needs CI.
- Labels are absent from the CSV; decode con21/con22 via the Pakistan DDI (same instrument) and confirm.

## IPA 2021 fraud block
- 174 of 605 received a scam SMS/call; 27 responded; 12 reported an amount lost. Variables: scam_request, scam_channel, scam_action, scam_lostmoney, chal_q1 (agent did not keep info private).
- Many agent variables (extra_fee, pin_inf, cash_withdraw) are completely empty (n=0): skip-logic/export problem to check.

## Files: survey_variable_crosswalk.csv (every variable, label, n, keyword flag), survey_summary.csv, profile_surveys.py
