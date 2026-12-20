"""Verify distributed flat-package files and frozen inputs (not a digital signature)."""
import csv
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def verify(quiet=False):
    with (ROOT/"SHA256_Manifest.csv").open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    seen=set()
    for r in rows:
        name=r["file"]
        p=ROOT/name
        if (name in seen or Path(name).name!=name or p.is_symlink() or not p.is_file()
                or p.stat().st_size!=int(r["bytes"])
                or hashlib.sha256(p.read_bytes()).hexdigest()!=r["sha256"]):
            raise RuntimeError("FAIL: manifest verification: "+name)
        seen.add(name)
    if seen!={p.name for p in ROOT.iterdir() if p.is_file() and p.name!="SHA256_Manifest.csv"}:
        raise RuntimeError("FAIL: manifest/file inventory mismatch")
    if not quiet:
        print(f"PASS: {len(rows)} delivered files match SHA-256 manifest")
    return len(rows)

if __name__=="__main__":
    verify()
