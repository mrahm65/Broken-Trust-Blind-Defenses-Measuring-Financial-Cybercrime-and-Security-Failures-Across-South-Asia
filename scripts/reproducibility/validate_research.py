#!/usr/bin/env python3

"""
MFS Research Reproducibility Validator

Project:
Broken Trust, Blind Defenses:
Measuring Financial Cybercrime and Security Failures
Across South Asia

Validates:
- Case catalog
- Evidence corpus
- Mechanism codebook
- Preliminary AI annotations

Uses Python standard library only.
Does not publish or modify input data.
"""

import argparse
import csv
import hashlib
import json
import re
import sys

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


EXPECTED = {
    "cases": 20,
    "paragraphs": 282,
    "mechanisms": 13,
    "annotations": 260,
    "positive": 51,
    "uncertain": 209,
    "negative": 0,
}


def load_csv(path, required_columns):

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as handle:

        reader = csv.DictReader(handle)

        columns = reader.fieldnames or []

        missing = set(required_columns) - set(columns)

        if missing:
            raise ValueError(
                f"{path.name}: Missing columns {sorted(missing)}"
            )

        rows = list(reader)

    return rows


def sha256(path):

    digest = hashlib.sha256()

    with open(path, "rb") as handle:
        for chunk in iter(
            lambda: handle.read(1024 * 1024),
            b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def validate(args):

    errors = []
    warnings = []

    def check(condition, message):
        if not condition:
            errors.append(message)

    catalog = load_csv(
        args.catalog,
        ["candidate_id", "publisher", "source_report_url"]
    )

    evidence = load_csv(
        args.evidence,
        ["case_id", "paragraph_id", "publisher", "evidence_text"]
    )

    codebook = load_csv(
        args.codebook,
        ["code", "positive_criteria", "exclusion_rule"]
    )

    annotations = load_csv(
        args.annotations,
        ["case_id", "mechanism", "preliminary_decision"]
    )

    # ------------------------------------
    # D7D.1 — Catalog validation
    # ------------------------------------

    case_ids = [r["candidate_id"] for r in catalog]

    check(
        len(catalog) == EXPECTED["cases"],
        "Unexpected number of catalog cases"
    )

    check(
        len(set(case_ids)) == len(case_ids),
        "Duplicate case IDs in catalog"
    )

    for case_id in case_ids:
        check(
            bool(re.fullmatch(r"BD-P11-\d{3}", case_id)),
            f"Invalid case ID: {case_id}"
        )

    for row in catalog:
        url = row["source_report_url"].strip()

        check(
            url.startswith(("https://", "http://")),
            f"Invalid publisher URL for {row['candidate_id']}"
        )

    # ------------------------------------
    # D7D.2 — Evidence integrity
    # ------------------------------------

    paragraph_ids = [
        r["paragraph_id"] for r in evidence
    ]

    check(
        len(evidence) == EXPECTED["paragraphs"],
        "Unexpected number of evidence paragraphs"
    )

    check(
        len(set(paragraph_ids)) == len(paragraph_ids),
        "Duplicate paragraph IDs"
    )

    for row in evidence:

        case_id = row["case_id"]
        paragraph_id = row["paragraph_id"]

        check(
            case_id in case_ids,
            f"Unknown evidence case: {case_id}"
        )

        check(
            paragraph_id.startswith(case_id + "-P"),
            f"Paragraph/case mismatch: {paragraph_id}"
        )

        check(
            bool(row["evidence_text"].strip()),
            f"Empty evidence paragraph: {paragraph_id}"
        )

    # ------------------------------------
    # D7D.3 — Mechanism validation
    # ------------------------------------

    mechanism_codes = [
        r["code"] for r in codebook
    ]

    check(
        len(codebook) == EXPECTED["mechanisms"],
        "Unexpected number of mechanisms"
    )

    check(
        len(set(mechanism_codes)) == len(mechanism_codes),
        "Duplicate mechanism codes"
    )

    for row in codebook:

        check(
            bool(row["positive_criteria"].strip()),
            f"Missing positive criteria: {row['code']}"
        )

        check(
            bool(row["exclusion_rule"].strip()),
            f"Missing exclusion rule: {row['code']}"
        )

    # ------------------------------------
    # D7D.4 — Annotation consistency
    # ------------------------------------

    pairs = [
        (r["case_id"], r["mechanism"])
        for r in annotations
    ]

    decisions = Counter(
        r["preliminary_decision"].strip()
        for r in annotations
    )

    check(
        len(annotations) == EXPECTED["annotations"],
        "Unexpected number of annotations"
    )

    check(
        len(set(pairs)) == len(pairs),
        "Duplicate case-mechanism combinations"
    )

    expected_pairs = {
        (case_id, mechanism)
        for case_id in case_ids
        for mechanism in mechanism_codes
    }

    actual_pairs = set(pairs)

    missing_pairs = expected_pairs - actual_pairs
    extra_pairs = actual_pairs - expected_pairs

    check(
        not missing_pairs,
        f"Missing case-mechanism pairs: {len(missing_pairs)}"
    )

    check(
        not extra_pairs,
        f"Unexpected case-mechanism pairs: {len(extra_pairs)}"
    )

    for decision in decisions:
        check(
            decision in {"1", "0", "U"},
            f"Invalid annotation decision: {decision}"
        )

    check(
        decisions["1"] == EXPECTED["positive"],
        "Positive classification count differs from baseline"
    )

    check(
        decisions["U"] == EXPECTED["uncertain"],
        "Uncertain classification count differs from baseline"
    )

    check(
        decisions["0"] == EXPECTED["negative"],
        "Negative classification count differs from baseline"
    )

    if "annotator" in annotations[0]:
        for row in annotations:
            check(
                row["annotator"] == "AI_PRELIMINARY",
                "Unexpected annotator type in preliminary dataset"
            )
    else:
        warnings.append(
            "Annotator column missing; AI provenance not verified"
        )

    # ------------------------------------
    # Mechanism summary
    # ------------------------------------

    summary = {}

    for mechanism in mechanism_codes:

        subset = [
            r for r in annotations
            if r["mechanism"] == mechanism
        ]

        counts = Counter(
            r["preliminary_decision"]
            for r in subset
        )

        summary[mechanism] = {
            "positive": counts["1"],
            "negative": counts["0"],
            "uncertain": counts["U"]
        }

    # ------------------------------------
    # Report
    # ------------------------------------

    inputs = {
        "catalog": args.catalog,
        "evidence": args.evidence,
        "codebook": args.codebook,
        "annotations": args.annotations
    }

    report = {
        "project": (
            "Broken Trust, Blind Defenses: "
            "Measuring Financial Cybercrime and "
            "Security Failures Across South Asia"
        ),
        "phase": "E.6-D.7D",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "validation": {
            "passed": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        },
        "counts": {
            "cases": len(catalog),
            "paragraphs": len(evidence),
            "mechanisms": len(codebook),
            "annotations": len(annotations),
            "positive": decisions["1"],
            "negative": decisions["0"],
            "uncertain": decisions["U"]
        },
        "mechanism_summary": summary,
        "input_sha256": {
            name: sha256(path)
            for name, path in inputs.items()
        },
        "classification_status": "AI_PRELIMINARY",
        "human_validation": "NOT_PERFORMED"
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("=" * 55)
    print("MFS RESEARCH REPRODUCIBILITY REPORT")
    print("=" * 55)

    for key, value in report["counts"].items():
        print(f"{key}: {value}")

    print()
    print("Validation passed:", not errors)

    for error in errors:
        print("ERROR:", error)

    for warning in warnings:
        print("WARNING:", warning)

    print("Report:", output)

    return not errors


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--catalog", required=True)
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--codebook", required=True)
    parser.add_argument("--annotations", required=True)
    parser.add_argument("--output", required=True)

    args = parser.parse_args()

    try:
        success = validate(args)
    except (OSError, ValueError) as error:
        print(f"VALIDATION ERROR: {error}", file=sys.stderr)
        sys.exit(2)

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
