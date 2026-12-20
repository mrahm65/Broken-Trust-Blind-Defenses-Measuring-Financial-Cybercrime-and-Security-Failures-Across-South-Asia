"""Manual adjudication of strict brand-match candidates (all countries, sbi.mx cluster excluded as foreign).

Verdicts
  LOCAL_TARGET        lookalike host or brand-named kit impersonating the local institution
  LOCAL_TARGET_LIKELY brand appears as a kit folder on a compromised host, or a reward/KYC lure, but not certain
  EMPLOYEE_TARGET     URL carries a staff e-mail of the local bank (spear-phishing of employees, not customers)
  FALSE_POSITIVE      legitimate brand domain, unrelated meaning of the token, or foreign brand
  UNCERTAIN           cannot decide from the URL text alone

Rules were applied by reviewing each URL string only. No URL was visited.
Usage: python3 -I adjudicate.py <out_dir>
"""
import csv
import glob
import re
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

RULES = [  # (regex on url, verdict, reason) - first match wins
    (r"//(www\.)?sbi\.mx", "FALSE_POSITIVE", "sbi.mx cluster imitates a Canadian EasyWeb login, not State Bank of India"),
    (r"clctab\.axisbank\.co\.in", "FALSE_POSITIVE", "genuine axisbank.co.in domain listed in feed"),
    (r"hdfcsky\.com", "FALSE_POSITIVE", "genuine HDFC Securities product domain"),
    (r"axisbanksplash\.in", "FALSE_POSITIVE", "Axis Bank art-contest site"),
    (r"pubg-uc-buy-paytm", "FALSE_POSITIVE", "game-cheat lure that only mentions Paytm"),
    (r"swisspass|nadrastyle", "FALSE_POSITIVE", "Swiss rail phishing; 'nadra' is part of a random string"),
    (r"securipass-agricole/bnp_kbz", "FALSE_POSITIVE", "French bank kit; kbz not Myanmar KBZ"),
    (r"numbersbyroux\.com/mib|cloud-object-storage\.app.*mib", "FALSE_POSITIVE", "'mib' token unrelated to Maldives Islamic Bank"),
    (r"boztepeiyilikyuvasi", "FALSE_POSITIVE", "'hbl' inside an encoded eBay-style path"),
    (r"@(hdfcbank|icicibank|hbl)\.com", "EMPLOYEE_TARGET", "bank staff e-mail embedded in phishing URL"),
    (r"indiapost[^/]*\.(cfd|top|cyou|news)|indiapost\.addcl|indiapost\.govina", "LOCAL_TARGET", "India Post lookalike domain (parcel smishing)"),
    (r"sbi-[a-z]+\.cfd|sbi-kyc\.pages\.dev", "LOCAL_TARGET", "SBI lookalike host (KYC/review lure)"),
    (r"short\.gy/(on-)?sbi", "LOCAL_TARGET_LIKELY", "short link named for SBI reward lure"),
    (r"sbi-us\.com", "UNCERTAIN", "SBI-named host, purpose unclear"),
    (r"icicibank[a-z]?\.(top|sbs)|check-acc6\.tk/.*icicibank|onlinecardcontrolservices\.com/icicibank", "LOCAL_TARGET", "ICICI lookalike or ICICI netbanking kit"),
    (r"netbanking-hdfcbank\.com", "LOCAL_TARGET", "HDFC netbanking lookalike domain"),
    (r"axisbankybp|axisbankbenefits|axisbankplc", "LOCAL_TARGET_LIKELY", "Axis Bank-named non-Axis domain"),
    (r"paytm-wallet-user-app|paytmsupport", "LOCAL_TARGET", "Paytm lookalike login"),
    (r"bisp\.website", "LOCAL_TARGET", "BISP (Pakistan cash-transfer programme) lookalike domain"),
    (r"kenshiro\.org/hbl/signin", "LOCAL_TARGET_LIKELY", "HBL-named signin kit on compromised host"),
    (r"combank\.top|combanknow\.com|combanknetlogon", "LOCAL_TARGET", "Commercial Bank of Ceylon lookalike host"),
    (r"/combank/signin|fast-post\.online/.*/combank", "LOCAL_TARGET_LIKELY", "ComBank-named kit path"),
    (r"/hnb/(slogin|step1)", "LOCAL_TARGET_LIKELY", "HNB-named kit path"),
    (r"cloud-object-storage.*peoplesbank", "LOCAL_TARGET_LIKELY", "People's Bank-named document lure on cloud storage"),
    (r"slpost\.shop", "LOCAL_TARGET", "Sri Lanka Post lookalike domain (parcel smishing)"),
    (r"constecfreight\.com/investor/bml", "UNCERTAIN", "'bml' kit folder; could be Bank of Maldives or other"),
    (r"telegagc-bml\.top", "UNCERTAIN", "'bml' in host; target unclear"),
]

rows = []
for f in sorted(glob.glob(str(OUT / "phish_*.csv"))):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        if r["brand_match"] != "1":
            continue
        verdict, reason = "UNCERTAIN", "no rule matched; needs manual look"
        for pat, v, why in RULES:
            if re.search(pat, r["url"], re.I):
                verdict, reason = v, why
                break
        r["verdict"], r["verdict_reason"] = verdict, reason
        rows.append(r)

fields = list(rows[0].keys())
with open(OUT / "brand_candidates_adjudicated.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

from collections import Counter
tab = Counter((r["country"], r["verdict"]) for r in rows)
verdicts = ["LOCAL_TARGET", "LOCAL_TARGET_LIKELY", "EMPLOYEE_TARGET", "UNCERTAIN", "FALSE_POSITIVE"]
print(f"{'country':12}" + "".join(f"{v[:14]:>16}" for v in verdicts))
for c in sorted({r["country"] for r in rows}):
    print(f"{c:12}" + "".join(f"{tab[(c, v)]:16}" for v in verdicts))
unmatched = [r for r in rows if r["verdict_reason"].startswith("no rule")]
print("unmatched:", len(unmatched))
for r in unmatched:
    print("  ", r["country"], r["url"][:100])
