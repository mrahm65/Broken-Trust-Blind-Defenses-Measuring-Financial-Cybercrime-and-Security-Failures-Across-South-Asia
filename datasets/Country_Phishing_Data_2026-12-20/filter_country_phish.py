"""Filter public phishing-URL feeds into country-specific subsets for 9 South Asian countries.

Three separate signals are recorded and never merged:
  brand_match : URL names a country-specific bank, wallet, telco or government service (whole-token match)
  country_named_domain : host contains the country name (usually a compromised local site, not a local target)
  cctld_match : URL is hosted on the country's ccTLD (may be a compromised site phishing a foreign brand)

Usage: python3 -I filter_country_phish.py <raw_dir> <out_dir>
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# Local financial / payment / government brands only (country names are NOT brands).
SUBSTR = {
    "Bangladesh": ["bkash", "nagad", "dutchbangla", "dbblmobile", "bracbank", "sonalibank", "ivacbd"],
    "India": ["paytm", "phonepe", "onlinesbi", "yonosbi", "hdfcbank", "icicibank", "axisbank", "kotakbank",
              "indiapost", "aadhaar", "uidai", "canarabank", "bankofbaroda", "fastag", "parivahan",
              "incometaxindia", "npci", "sbi"],
    "Pakistan": ["jazzcash", "easypaisa", "meezanbank", "alliedbank", "ubldigital", "pakistanpost", "pakpost",
                 "sadapay", "nayapay", "nadra", "bisp", "hbl"],
    "Sri Lanka": ["sampathbank", "peoplesbank", "combank", "slpost", "hnb", "cbsl", "bocsl", "ceylinco"],
    "Nepal": ["esewa", "khalti", "connectips", "nabilbank", "imepay", "ncell"],
    "Bhutan": ["mbob", "bnbl", "dpnb", "bobl"],
    "Maldives": ["bankofmaldives", "bml", "dhiraagu", "mib"],
    "Myanmar": ["kbzpay", "kbzbank", "wavemoney", "wavepay", "ayabank", "kbz"],
    "Afghanistan": ["mpaisa", "hesabpay", "azizibank", "awcc"],
}
COUNTRY_WORDS = {"Bangladesh": ["bangladesh"], "India": ["india"], "Pakistan": ["pakistan"],
                 "Sri Lanka": ["srilanka", "lanka", "ceylon"], "Nepal": ["nepal"], "Bhutan": ["bhutan", "druk"],
                 "Maldives": ["maldives", "maldive"], "Myanmar": ["myanmar"], "Afghanistan": ["afghan", "afghanistan"]}
CCTLD = {"Bangladesh": "bd", "India": "in", "Pakistan": "pk", "Sri Lanka": "lk", "Nepal": "np",
         "Bhutan": "bt", "Maldives": "mv", "Myanmar": "mm", "Afghanistan": "af"}


def load():
    rows = {}
    with open(RAW / "phishtank_online-valid.csv", newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["url"], {"sources": set(), "target": "", "submitted": ""})
            rows[r["url"]]["sources"].add("phishtank")
            rows[r["url"]]["target"] = r.get("target", "")
            rows[r["url"]]["submitted"] = r.get("submission_time", "")
    for name, tag in [("openphish_feed.txt", "openphish"), ("phishingdb_links_ACTIVE.txt", "phishingdb")]:
        with open(RAW / name, encoding="utf-8", errors="replace") as f:
            for line in f:
                u = line.strip()
                if u and not u.startswith("#"):
                    rows.setdefault(u, {"sources": set(), "target": "", "submitted": ""})["sources"].add(tag)
    return rows


def brand_hit(k, tokens):
    # whole token, or a token that starts with the brand (e.g. bkashoffer); never a mid-word match
    return any(t == k or (len(k) >= 5 and t.startswith(k)) for t in tokens)


def classify(url):
    try:
        p = urlsplit(url if "://" in url else "http://" + url)
    except ValueError:
        return []
    host = (p.hostname or "").lower()
    text = (host + (p.path or "") + "?" + (p.query or "")).lower()
    tokens = [t for t in re.split(r"[^a-z0-9]+", text) if t]
    hits = []
    for c in CCTLD:
        brand = sorted({k for k in SUBSTR[c] if brand_hit(k, tokens)})
        named = sorted({k for k in COUNTRY_WORDS[c] if k in host})
        cc = host.endswith("." + CCTLD[c])
        if brand or named or cc:
            hits.append((c, brand, named, cc, host))
    return hits


rows = load()
out = defaultdict(list)
for url, meta in rows.items():
    for c, brand, named, cc, host in classify(url):
        out[c].append({"country": c, "url": url, "host": host,
                       "brand_keywords": ";".join(brand), "brand_match": int(bool(brand)),
                       "country_named_domain": int(bool(named)),
                       "cctld_match": int(cc), "feed_sources": ";".join(sorted(meta["sources"])),
                       "phishtank_target": meta["target"], "phishtank_submitted": meta["submitted"]})

fields = ["country", "url", "host", "brand_keywords", "brand_match", "country_named_domain", "cctld_match", "feed_sources",
          "phishtank_target", "phishtank_submitted"]
print(f"total unique URLs scanned: {len(rows)}")
print(f"{'country':12} {'any':>7} {'brand':>7} {'named':>7} {'ccTLD':>7} {'hosts':>7}")
for c in CCTLD:
    rs = out[c]
    with open(OUT / f"phish_{c.replace(' ', '')}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rs)
    print(f"{c:12} {len(rs):7} {sum(r['brand_match'] for r in rs):7} {sum(r['country_named_domain'] for r in rs):7} {sum(r['cctld_match'] for r in rs):7} "
          f"{len({r['host'] for r in rs}):7}")
