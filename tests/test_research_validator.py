"""Synthetic regression tests for the MFS research validator."""

import csv
import json
import subprocess
import sys
import tempfile
import unittest

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "scripts" / "reproducibility" / "validate_research.py"


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


class ResearchValidatorTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.work = Path(self.temp.name)

        self.catalog_path = self.work / "catalog.csv"
        self.evidence_path = self.work / "evidence.csv"
        self.codebook_path = self.work / "codebook.csv"
        self.annotations_path = self.work / "annotations.csv"
        self.report_path = self.work / "report.json"

        self.cases = [
            f"BD-P11-{i:03d}"
            for i in range(1, 21)
        ]

        self.mechanisms = [
            "APM",
            "BPM",
            "SFI",
            "BRAND_IMPERSONATION",
            "MERCHANT_IMPERSONATION",
            "INSTITUTIONAL_IMPERSONATION",
            "BROKERAGE_IMPERSONATION",
            "ADVANCE_PAYMENT",
            "INVESTMENT_SOLICITATION",
            "OTP_CREDENTIAL_SOLICITATION",
            "AI_IMPERSONATION",
            "DECEPTIVE_REDIRECTION",
            "SIMULATED_UPLOAD_FEEDBACK",
        ]

        self.catalog = [
            {
                "candidate_id": case,
                "publisher": "Synthetic Publisher",
                "source_report_url": (
                    f"https://example.org/test/{case}"
                ),
            }
            for case in self.cases
        ]

        self.evidence = []

        for index, case in enumerate(self.cases):
            # 18 cases with 14 paragraphs
            # 2 cases with 15 paragraphs
            # Total: 282
            count = 15 if index < 2 else 14

            for number in range(1, count + 1):
                self.evidence.append({
                    "case_id": case,
                    "paragraph_id": (
                        f"{case}-P{number:04d}"
                    ),
                    "publisher": "Synthetic Publisher",
                    "evidence_text": (
                        "Synthetic test evidence only."
                    ),
                })

        self.codebook = [
            {
                "code": mechanism,
                "positive_criteria": "Synthetic positive rule",
                "exclusion_rule": "Synthetic exclusion rule",
            }
            for mechanism in self.mechanisms
        ]

        self.annotations = []

        index = 0

        for case in self.cases:
            for mechanism in self.mechanisms:

                decision = "1" if index < 51 else "U"

                self.annotations.append({
                    "annotator": "AI_PRELIMINARY",
                    "case_id": case,
                    "mechanism": mechanism,
                    "preliminary_decision": decision,
                })

                index += 1

    def save(self):

        write_csv(
            self.catalog_path,
            ["candidate_id", "publisher", "source_report_url"],
            self.catalog,
        )

        write_csv(
            self.evidence_path,
            ["case_id", "paragraph_id", "publisher", "evidence_text"],
            self.evidence,
        )

        write_csv(
            self.codebook_path,
            ["code", "positive_criteria", "exclusion_rule"],
            self.codebook,
        )

        write_csv(
            self.annotations_path,
            [
                "annotator",
                "case_id",
                "mechanism",
                "preliminary_decision",
            ],
            self.annotations,
        )

    def execute(self):

        self.save()

        command = [
            sys.executable,
            str(VALIDATOR),
            "--catalog", str(self.catalog_path),
            "--evidence", str(self.evidence_path),
            "--codebook", str(self.codebook_path),
            "--annotations", str(self.annotations_path),
            "--output", str(self.report_path),
        ]

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
        )

        return result

    def test_valid_dataset(self):

        result = self.execute()

        self.assertEqual(
            result.returncode, 0,
            result.stdout + result.stderr
        )

        report = json.loads(
            self.report_path.read_text(encoding="utf-8")
        )

        self.assertTrue(report["validation"]["passed"])
        self.assertEqual(report["counts"]["cases"], 20)
        self.assertEqual(report["counts"]["paragraphs"], 282)
        self.assertEqual(report["counts"]["annotations"], 260)
        self.assertEqual(report["counts"]["positive"], 51)
        self.assertEqual(report["counts"]["uncertain"], 209)

    def test_duplicate_evidence_id_rejected(self):

        self.evidence[1]["paragraph_id"] = (
            self.evidence[0]["paragraph_id"]
        )

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_missing_evidence_rejected(self):

        self.evidence.pop()

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_duplicate_annotation_pair_rejected(self):

        self.annotations[1]["case_id"] = (
            self.annotations[0]["case_id"]
        )

        self.annotations[1]["mechanism"] = (
            self.annotations[0]["mechanism"]
        )

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_missing_annotation_rejected(self):

        self.annotations.pop()

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_invalid_decision_rejected(self):

        self.annotations[0]["preliminary_decision"] = "INVALID"

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_missing_codebook_criteria_rejected(self):

        self.codebook[0]["positive_criteria"] = ""

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)

    def test_incorrect_positive_count_rejected(self):

        self.annotations[0]["preliminary_decision"] = "U"

        result = self.execute()
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
