"""Weighted scam-exposure and money-loss rates from Global Findex 2025 microdata.

Variables (Findex 2025 codebook):
  con1  owns a mobile phone (1 yes, 2 no)
  con21 "In the past 12 months, did you receive a phone call or SMS ... from someone you didn't know
        asking you to send money?" Asked of mobile-phone owners. 1 yes, 2 no, 8 DK, 9 refused.
  con22 "Did you send the money to this person?" Asked if con21 == 1.
  wgt   survey weight

Estimates (all weighted with wgt):
  received_among_owners  = P(con21 = 1 | phone owner who answered con21)
  received_all_adults    = P(con21 = 1) over all adults (non-owners counted as not received on own phone)
  sent_among_receivers   = P(con22 = 1 | con21 = 1, answered con22)
  sent_all_adults        = P(con22 = 1) over all adults

95% CIs use a normal approximation with Kish effective sample size, because the public file has no
strata or PSU identifiers. They are approximate and likely somewhat too narrow.

Usage: python3 -I findex_scam_rates.py <findex_dir> <out_csv>
"""
import glob
import math
import sys

import pandas as pd

DIR, OUT = sys.argv[1], sys.argv[2]
FILES = {"Bangladesh": f"{DIR}/BGD.csv"}
for code, name in [("IND", "India"), ("NPL", "Nepal"), ("PAK", "Pakistan"), ("LKA", "Sri Lanka")]:
    FILES[name] = glob.glob(f"{DIR}/{code}_2024_FINDEX_v02_M_CSV/**/*.csv", recursive=True)[0]


def wprop(flag, w):
    """Weighted proportion, Kish effective n and 95% CI (percent)."""
    w = w.astype(float)
    p = (flag * w).sum() / w.sum()
    neff = w.sum() ** 2 / (w ** 2).sum()
    se = math.sqrt(p * (1 - p) / neff) if neff > 0 else float("nan")
    return 100 * p, 100 * max(0.0, p - 1.96 * se), 100 * min(1.0, p + 1.96 * se), len(w), neff


rows = []
for country, path in FILES.items():
    d = pd.read_csv(path, low_memory=False)
    w = d["wgt"]
    owners = d["con1"] == 1
    answered21 = d["con21"].isin([1, 2, 8, 9])
    recv = d["con21"] == 1
    answered22 = recv & d["con22"].isin([1, 2, 8, 9])
    sent = d["con22"] == 1

    checks = {
        "con21_asked_only_of_owners": bool((answered21 & ~owners).sum() == 0),
        "con22_asked_only_of_receivers": bool((d["con22"].notna() & ~recv).sum() == 0),
    }
    est = {
        "phone_owners": wprop(owners.astype(int), w),
        "received_among_owners": wprop(recv[answered21].astype(int), w[answered21]),
        "received_all_adults": wprop(recv.astype(int), w),
        "sent_among_receivers": wprop(sent[answered22].astype(int), w[answered22]),
        "sent_all_adults": wprop(sent.astype(int), w),
    }
    for k, (p, lo, hi, n, neff) in est.items():
        rows.append({"country": country, "measure": k, "pct": round(p, 1), "ci95_low": round(lo, 1),
                     "ci95_high": round(hi, 1), "n_unweighted": n, "n_effective": round(neff),
                     **checks, "source_file": path.split("/")[-1]})

out = pd.DataFrame(rows)
out.to_csv(OUT, index=False)
wide = out.pivot(index="country", columns="measure", values="pct")[
    ["phone_owners", "received_among_owners", "received_all_adults", "sent_among_receivers", "sent_all_adults"]]
print(wide.to_string())
print()
print(out[["country", "measure", "pct", "ci95_low", "ci95_high", "n_unweighted"]]
      [out.measure.isin(["received_among_owners", "sent_among_receivers"])].to_string(index=False))
print("design checks:", out.groupby("country")[["con21_asked_only_of_owners", "con22_asked_only_of_receivers"]].first().to_dict("index"))
