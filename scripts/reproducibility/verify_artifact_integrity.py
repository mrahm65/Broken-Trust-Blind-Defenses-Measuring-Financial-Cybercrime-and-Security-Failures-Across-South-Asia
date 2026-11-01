import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

EXPECTED = {
    "cases": 20,
    "paragraphs": 282,
    "mechanisms": 13,
    "annotations": 260,
    "positive": 51,
    "negative": 0,
    "uncertain": 209,
}

EXPECTED_FILES = {
    "catalog": "Phase11_5_20B_Validation_Manifest.csv",
    "evidence": "E6D5D_Sanitized_Evidence_Candidate.csv",
    "codebook": "E6D5B_Complete_Mechanism_Codebook.csv",
    "annotations": "E6D3F_Final_AI_Preliminary_260.csv",
}

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()

def validate(root, manifest_path, d7d_path):
    errors = []
    results = []

    with manifest_path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"relative_path", "size_bytes", "sha256"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Missing manifest columns")
        manifest = list(reader)

    with d7d_path.open(encoding="utf-8-sig") as handle:
        d7d = json.load(handle)

    if len(manifest) != 4:
        errors.append("Expected four manifest entries")

    if d7d.get("validation", {}).get("passed") is not True:
        errors.append("D7D validation did not pass")

    for metric, expected in EXPECTED.items():
        if d7d.get("counts", {}).get(metric) != expected:
            errors.append("D7D count mismatch: " + metric)

    old_hashes = d7d.get("input_sha256", {})
    seen = set()

    for entry in manifest:
        relative = entry["relative_path"].replace("\\", "/")
        path = (root / relative).resolve()
        basename = path.name

        keys = [key for key, filename in EXPECTED_FILES.items()
                if filename == basename]

        if len(keys) != 1:
            errors.append("Unknown input filename: " + basename)
            continue

        key = keys[0]

        if key in seen:
            errors.append("Duplicate input: " + key)
            continue

        seen.add(key)

        if not path.is_relative_to(root.resolve()):
            errors.append("Input path outside research root: " + key)
            continue

        if not path.is_file():
            errors.append("Missing input: " + key)
            continue

        actual_hash = sha256(path)
        actual_size = path.stat().st_size

        try:
            expected_size = int(entry["size_bytes"])
        except ValueError:
            errors.append("Invalid size: " + key)
            continue

        expected_hash = entry["sha256"].upper()

        if actual_hash != expected_hash:
            errors.append("SHA-256 mismatch: " + key)

        if actual_size != expected_size:
            errors.append("File size mismatch: " + key)

        if str(old_hashes.get(key, "")).upper() != expected_hash:
            errors.append("D7D versus D7F hash mismatch: " + key)

        results.append({
            "input": key,
            "hash_match": actual_hash == expected_hash,
            "size_match": actual_size == expected_size,
            "d7d_match": str(old_hashes.get(key, "")).upper() == expected_hash,
        })

    if seen != set(EXPECTED_FILES):
        errors.append("Missing expected input roles")

    return {
        "phase": "E.6-D.7F.4",
        "passed": len(errors) == 0,
        "checked_inputs": results,
        "errors": errors,
        "human_validation": "NOT_PERFORMED",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--d7d-report", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    try:
        report = validate(
            Path(args.root).resolve(),
            Path(args.manifest),
            Path(args.d7d_report),
        )
    except (OSError, ValueError, KeyError) as exc:
        print("VALIDATION ERROR:", exc, file=sys.stderr)
        return 2

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("D7F INTEGRITY:", "PASS" if report["passed"] else "FAIL")
    print("Inputs checked:", len(report["checked_inputs"]))
    print("Errors:", len(report["errors"]))
    for error in report["errors"]:
        print("ERROR:", error)
    print("Report:", output)

    return 0 if report["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
