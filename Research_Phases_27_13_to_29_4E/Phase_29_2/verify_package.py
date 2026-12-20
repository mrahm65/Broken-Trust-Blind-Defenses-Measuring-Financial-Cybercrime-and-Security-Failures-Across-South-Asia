"""Verify the distributed Phase 29.2 package against its SHA-256 manifest."""
import csv
import hashlib
from pathlib import Path

root = Path(__file__).resolve().parent
with (root / "SHA256_Manifest.csv").open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))
seen = set()
for r in rows:
    name = r["file"]
    p = root / name
    if (name in seen or Path(name).name != name or p.is_symlink()
            or not p.is_file() or p.stat().st_size != int(r["bytes"])
            or hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]):
        raise SystemExit("FAIL: manifest verification: " + name)
    seen.add(name)
if seen != {p.name for p in root.iterdir() if p.is_file() and p.name != "SHA256_Manifest.csv"}:
    raise SystemExit("FAIL: file inventory differs from manifest")
print(f"PASS: {len(rows)} delivered files match SHA-256 manifest")
