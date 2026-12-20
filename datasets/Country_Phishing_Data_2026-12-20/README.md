# Country phishing data (snapshot 2026-12-20 08:13 UTC)

Built from PhishTank online-valid, OpenPhish free feed and Phishing.Database ACTIVE (830,252 unique URLs).
Raw feeds are not included; re-download them and compare against raw_provenance/SHA256SUMS.txt.

Rebuild:
  python3 -I filter_country_phish.py raw out
  python3 -I adjudicate.py out

WARNING: the CSV files contain live malicious URLs. Do not open them in a browser.
Treat brand_candidates_adjudicated.csv verdicts as single-annotator labels until a second reviewer checks them.
