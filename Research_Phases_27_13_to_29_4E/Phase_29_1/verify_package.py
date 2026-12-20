import csv, hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'SHA256_Manifest.csv').open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
seen=set()
for r in rows:
    name=r['file']
    p=root/name
    if name in seen or not p.resolve().is_relative_to(root) or not p.is_file() or p.stat().st_size!=int(r['bytes']) or hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
        raise SystemExit('FAIL: manifest verification')
    seen.add(name)
print(f'PASS: {len(rows)} delivered files match SHA-256 manifest')
