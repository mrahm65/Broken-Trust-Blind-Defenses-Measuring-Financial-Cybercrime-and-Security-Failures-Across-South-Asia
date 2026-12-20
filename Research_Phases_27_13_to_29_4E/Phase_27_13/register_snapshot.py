"""Offline, private snapshot provenance and structural QA for Phase 27.13.
Does not fetch URLs, infer gold labels, or release data.
Python 3.10+ standard library only.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import shutil
import tempfile
from urllib.parse import urlsplit

UTC = timezone.utc
PROVIDER_DOCS = {
    "phishtank": "https://www.phishtank.org/developer_info.php",
    "tranco": "https://tranco-list.eu/",
}
PT_REQUIRED = {"phish_id", "url", "submission_time", "verified", "verification_time", "online", "target"}


def parse_utc(value):
    value = str(value).strip()
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as e:
        raise ValueError("Expected ISO-8601 UTC timestamp with timezone") from e
    if dt.tzinfo is None or dt.utcoffset().total_seconds() != 0:
        raise ValueError("Timestamp must be explicitly UTC (Z or +00:00)")
    return dt.astimezone(UTC)


def iso(dt):
    return dt.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def is_hostname(host):
    if not host or len(host) > 253 or "." not in host:
        return False
    try:
        name = host.rstrip(".").encode("idna").decode("ascii")
    except UnicodeError:
        return False
    return all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
               for label in name.split("."))


def digest(path):
    h = hashlib.sha256()
    n = 0
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            n += len(b)
            h.update(b)
    return h.hexdigest(), n


def is_gzip(path):
    with path.open("rb") as f:
        return f.read(2) == b"\x1f\x8b"


def open_text(path):
    if is_gzip(path):
        return gzip.open(path, "rt", encoding="utf-8-sig", newline="")
    return path.open("r", encoding="utf-8-sig", newline="")


def inspect_phishtank(path, captured):
    counts = dict(rows=0, structurally_valid_rows=0, invalid_rows=0,
                  duplicate_identifiers=0, target_field_populated_rows=0)
    ids = set()
    with open_text(path) as f:
        reader = csv.DictReader(f, strict=True)
        if not reader.fieldnames or not PT_REQUIRED.issubset(reader.fieldnames):
            raise ValueError("Unknown PhishTank CSV schema; no data admitted")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Duplicate CSV column names")
        for row in reader:
            counts["rows"] += 1
            valid = True
            identifier = (row.get("phish_id") or "").strip()
            if identifier in ids:
                counts["duplicate_identifiers"] += 1
                valid = False
            ids.add(identifier)
            try:
                # Syntax-only inspection. Never resolve, connect to or emit the URL.
                u = urlsplit(row.get("url") or "")
                valid &= (u.scheme.lower() in ("http", "https") and bool(u.hostname))
                submitted = parse_utc(row.get("submission_time"))
                verified = parse_utc(row.get("verification_time"))
                valid &= submitted <= verified <= captured
                valid &= bool(re.fullmatch(r"[1-9][0-9]*", identifier))
                valid &= (row.get("verified") or "").strip().lower() == "yes"
                valid &= (row.get("online") or "").strip().lower() == "yes"
                valid &= None not in row and all(row.get(k) is not None for k in PT_REQUIRED)
            except (ValueError, TypeError, AttributeError):
                valid = False
            counts["target_field_populated_rows"] += bool((row.get("target") or "").strip())
            counts["structurally_valid_rows" if valid else "invalid_rows"] += 1
    return counts


def inspect_tranco(path):
    counts = dict(rows=0, structurally_valid_rows=0, invalid_rows=0,
                  duplicate_domains=0)
    domains = set()
    with open_text(path) as f:
        for row in csv.reader(f, strict=True):
            counts["rows"] += 1
            if len(row) != 2:
                counts["invalid_rows"] += 1
                continue
            rank, raw = row
            host = raw.strip().lower().rstrip(".")
            duplicate = host in domains
            counts["duplicate_domains"] += duplicate
            domains.add(host)
            valid = bool(re.fullmatch(r"[1-9][0-9]*", rank.strip()))
            valid &= rank.strip() == str(counts["rows"])
            valid &= is_hostname(host) and not duplicate
            counts["structurally_valid_rows" if valid else "invalid_rows"] += 1
    return counts


def safe_root(root):
    root = Path(root).expanduser().resolve()
    if any((p / ".git").exists() for p in (root, *root.parents)):
        raise ValueError("Private archive must not be inside any Git checkout")
    return root


def register(*, source, file, root, captured_at, rights_ref, authorized, list_id=None, list_date=None):
    if source not in PROVIDER_DOCS:
        raise ValueError("Unsupported provider")
    if not authorized or not rights_ref.strip():
        raise ValueError("Explicit authorization and a local rights reference required")
    if any(c in rights_ref for c in "\r\n") or len(rights_ref) > 200:
        raise ValueError("Rights reference must be a short, non-secret local identifier")
    captured = parse_utc(captured_at)
    now = datetime.now(UTC)
    if captured > now:
        raise ValueError("Capture completion timestamp cannot be in the future")
    if source == "tranco":
        if not list_id or not re.fullmatch(r"[A-Za-z0-9_-]{3,32}", list_id):
            raise ValueError("Tranco permanent list ID is required")
        try:
            ld = datetime.strptime(list_date or "", "%Y-%m-%d").date()
        except ValueError as e:
            raise ValueError("Tranco list date YYYY-MM-DD required") from e
        if ld > captured.date():
            raise ValueError("List date cannot be later than capture date")
    elif list_id or list_date:
        raise ValueError("Tranco list ID/date fields do not apply to PhishTank")
    root = safe_root(root)
    original = Path(file).expanduser().resolve(strict=True)
    if not original.is_file():
        raise ValueError("Source must be a local file")
    original_hash, original_size = digest(original)
    if original_size == 0:
        raise ValueError("Empty files are not evidence")
    root.mkdir(parents=True, exist_ok=True)
    snapshots = root / "snapshots"
    snapshots.mkdir(exist_ok=True)
    stamp = captured.strftime("%Y%m%dT%H%M%SZ")
    capture_id = f"{source}_{stamp}_{original_hash[:12]}"
    final = snapshots / capture_id
    if final.exists():
        raise FileExistsError("Snapshot already registered; existing archive unchanged")
    temp = Path(tempfile.mkdtemp(prefix=".intake-", dir=snapshots))
    try:
        payload = temp / ("snapshot.csv.gz" if is_gzip(original) else "snapshot.csv")
        shutil.copyfile(original, payload)
        copied_hash, copied_size = digest(payload)
        if (copied_hash, copied_size) != (original_hash, original_size):
            raise ValueError("Source changed or copy failed integrity verification")
        counts = inspect_phishtank(payload, captured) if source == "phishtank" else inspect_tranco(payload)
        if counts["rows"] == 0:
            raise ValueError("Provider file has no data rows")
        record = {
            "phase": "D8.2D.27.13", "capture_id": capture_id, "source": source,
            "provider_documentation": PROVIDER_DOCS[source],
            "capture_completed_utc_operator_attested": iso(captured),
            "registered_utc": iso(now), "capture_time_independently_verified": False,
            "provider_identity_independently_verified": False,
            "rights_reference_operator_attested": rights_ref,
            "authorization_operator_attested": True,
            "tranco_list_id_operator_attested": list_id,
            "tranco_list_date_operator_attested": list_date,
            "payload_file": payload.name, "sha256": copied_hash, "bytes": copied_size,
            "structural_qa": counts,
            "intake_status": "STRUCTURAL_PASS_PENDING_PROVENANCE_REVIEW" if counts["invalid_rows"] == 0 else "QUARANTINE_PENDING_REVIEW",
            "positive_gold_labels": 0, "benign_gold_labels": 0,
            "eligible_for_detection_metrics": False,
            "release_authorized": False,
            "classification": "RESTRICTED_INTERNAL",
        }
        (temp / "receipt.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        # Atomic directory rename; never overwrite an existing capture.
        if final.exists():
            raise FileExistsError("Snapshot already registered")
        temp.rename(final)
        return record
    finally:
        if temp.exists():
            shutil.rmtree(temp)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", required=True, choices=sorted(PROVIDER_DOCS))
    p.add_argument("--file", required=True)
    p.add_argument("--private-root", required=True)
    p.add_argument("--captured-at", required=True, help="Actual completed transfer UTC, not today's guessed date")
    p.add_argument("--rights-ref", required=True, help="Non-secret identifier pointing to local approval/terms record")
    p.add_argument("--attest-authorized", action="store_true", help="Use only if actual authorization has been checked")
    p.add_argument("--list-id")
    p.add_argument("--list-date")
    a = p.parse_args()
    try:
        r = register(source=a.source, file=a.file, root=a.private_root, captured_at=a.captured_at,
                     rights_ref=a.rights_ref, authorized=a.attest_authorized,
                     list_id=a.list_id, list_date=a.list_date)
    except (ValueError, OSError, csv.Error, UnicodeError, EOFError) as exc:
        # Do not reproduce provider data or potentially secret paths in errors.
        print(f"INTAKE REFUSED ({type(exc).__name__}); review local file, schema, timestamps, and authorization.")
        return 2
    # Only aggregate QA and local metadata; no provider URLs or credentials.
    print(json.dumps(r, indent=2))
    return 0 if r["intake_status"].startswith("STRUCTURAL_PASS") else 3


if __name__ == "__main__":
    raise SystemExit(main())
