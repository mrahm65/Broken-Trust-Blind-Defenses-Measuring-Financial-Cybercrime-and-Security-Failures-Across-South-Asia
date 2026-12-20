"""Verify delivered package hashes without executing any other file."""
import csv,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
with (root/'SHA256_Manifest.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==len({r['file'] for r in rows})
for row in rows:
    name=row['file']
    if Path(name).name!=name or name=='SHA256_Manifest.csv': raise SystemExit('Invalid manifest entry')
    p=root/name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
        raise SystemExit('FAIL: '+name)
print(f'PASS: {len(rows)} delivered files match SHA-256 manifest')
