import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

RULES = {
    "EMAIL_ADDRESS": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "BANGLADESH_PHONE_NUMBER": re.compile(
        r"(?<!\d)(?:\+?880[-\s]?)?01[3-9](?:[-\s]?\d){8}(?!\d)"
    ),
    "POSSIBLE_CARD_NUMBER": re.compile(
        r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"
    ),
    "VICTIM_REFERENCE": re.compile(
        r"\bVICTIM-[A-Z0-9-]+\b", re.IGNORECASE
    ),
    "PERSONAL_CONTEXT": re.compile(
        r"\b(?:sister|brother|daughter|mother|father|relative|"
        r"residential address|home address|family member)\b",
        re.IGNORECASE
    ),
    "SENSITIVE_DOCUMENT_CONTEXT": re.compile(
        r"\b(?:passport|national identity card|NID|"
        r"birth registration|identity document)\b",
        re.IGNORECASE
    ),
    "FINANCIAL_CONTEXT": re.compile(
        r"\b(?:account number|transaction ID|SWIFT code|"
        r"merchant ID|bank account|payment reference)\b",
        re.IGNORECASE
    ),
    "BANGLA_SENSITIVE_CONTEXT": re.compile(
        r"মোবাইল নম্বর|ফোন নম্বর|জাতীয় পরিচয়পত্র|"
        r"পাসপোর্ট|ব্যাংক হিসাব|অ্যাকাউন্ট নম্বর"
    ),
}

HIGH_PRIORITY_IDS = {
    "BD-P11-002-P0015",
    "BD-P11-002-P0016",
    "BD-P11-012-P0006",
    "BD-P11-012-P0055",
}

FIELDS = [
    "case_id",
    "paragraph_id",
    "risk_priority",
    "risk_flags",
    "flag_count",
    "screening_status",
    "recommended_action",
]

def screen(row):
    text = row.get("evidence_text", "") or ""
    paragraph_id = row.get("paragraph_id", "")
    flags = [name for name, pattern in RULES.items()
             if pattern.search(text)]

    if paragraph_id in HIGH_PRIORITY_IDS:
        flags.append("PRIOR_IDENTIFIED_REVIEW")

    high = {
        "EMAIL_ADDRESS",
        "BANGLADESH_PHONE_NUMBER",
        "POSSIBLE_CARD_NUMBER",
        "PRIOR_IDENTIFIED_REVIEW",
    }

    priority = (
        "HIGH" if high.intersection(flags)
        else "MEDIUM" if flags
        else "STANDARD"
    )

    return {
        "case_id": row["case_id"],
        "paragraph_id": paragraph_id,
        "risk_priority": priority,
        "risk_flags": ";".join(flags),
        "flag_count": len(flags),
        "screening_status": "AUTOMATED_PRE_SCREEN_ONLY",
        "recommended_action": "MANUAL_PRIVACY_AND_REUSE_REVIEW",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if output_path.exists():
        print("ERROR: Output already exists.", file=sys.stderr)
        return 2

    with input_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as handle:
        reader = csv.DictReader(handle)
        required = {"case_id", "paragraph_id", "evidence_text"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Required columns are missing.")
        source_rows = list(reader)

    if len(source_rows) != 282:
        raise ValueError(
            f"Expected 282 records; found {len(source_rows)}."
        )

    keys = [(r["case_id"], r["paragraph_id"])
            for r in source_rows]
    if len(set(keys)) != 282:
        raise ValueError("Duplicate evidence identifiers detected.")

    results = [screen(row) for row in source_rows]
    counts = Counter(r["risk_priority"] for r in results)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(results)

    print("========================================")
    print("D8.2D.4 PRIVACY PRE-SCREENING")
    print("========================================")
    print("Records screened:", len(results))
    print("HIGH priority:", counts["HIGH"])
    print("MEDIUM priority:", counts["MEDIUM"])
    print("STANDARD priority:", counts["STANDARD"])
    print("Privacy decisions assigned: 0")
    print("Reviewer release authorized: NO")
    print("Output:", output_path)
    return 0

if __name__ == "__main__":
    sys.exit(main())
