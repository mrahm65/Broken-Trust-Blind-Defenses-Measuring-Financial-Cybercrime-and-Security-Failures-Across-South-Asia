"""Check delivered files against the package manifest (not a signature)."""
import csv,hashlib
from pathlib import Path
def main():
    p=Path(__file__).resolve().parent
    with (p/"SHA256_Manifest.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    seen=set()
    for r in rows:
        name=r["filename"]
        if Path(name).name!=name or name in seen or name=="SHA256_Manifest.csv":raise SystemExit("Invalid manifest")
        seen.add(name);b=(p/name).read_bytes()
        if len(b)!=int(r["bytes"]) or hashlib.sha256(b).hexdigest()!=r["sha256"]:raise SystemExit("Mismatch: "+name)
    print(f"PASS: {len(seen)} delivered files match SHA-256 manifest")
if __name__=="__main__":main()
