# Stage 3 – Bangladesh text/URL corpora (computed 29 Oct 2026; originals untouched)
| Corpus | Rows | Labels | Exact-dup texts | Normalised-dup texts | Main caution |
|---|---|---|---|---|---|
| Financial Scams Detection V2 | 523 | scam 310 / ham 213 | 3 | 7 | short templated English+Bangla lines (mean 70 vs 60 chars) |
| BTTC | 10,283 | HAM 3,904 / PROMO 3,695 / SPAM 2,684 | 0 | 3,480 | SPAM 2,404 of 2,684 (89.6%) from Telegram; SMS only 280 spam |
| Bengali SMS Smishing | 7,005 | smish 2,809 / normal 2,488 / promo 1,708 | 0 | 320 | `source` = 4 language variants (Banglish, Bengali, CodeMix, English; ~1,700-1,800 each): parallel translations, leakage risk across splits |
| Bangalabarta raw | 2,772 | 924 each (balanced) | 1,564 | 1,666 | 1,563 duplicate rows |
| Bangalabarta clean | 1,205 | smish 520 / normal 439 / promo 246 | 0 | 99 | 100% of its unique texts appear in Bengali SMS Smishing |
| BanglaPhish-2026 | 6,000 | scam 3,000 / legit 3,000 | 584 | 645 | synthetic; 2 exact texts shared train/test (test unique 815 of 900) |
| PhishBD-2026 | 131,167 | phishing 91,817 / benign 39,350 | 0 URL dups | – | http in 97.4% of phishing vs 25.4% of benign; benign mostly https -> protocol shortcut |
Cross-corpus overlap (normalised text): Bengali SMS ∩ Bangalabarta = 1,106; BTTC ∩ both = 40. FSD and BanglaPhish share nothing with the others.
Note: "Real" vs "synthetic/translated" labels per audit workbook; none of these corpora contain a payment, agent or recipient field.
