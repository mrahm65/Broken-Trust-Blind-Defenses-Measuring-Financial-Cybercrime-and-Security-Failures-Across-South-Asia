import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.reproducibility.verify_artifact_integrity import validate

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = self.root / "manifest.csv"
        self.d7d = self.root / "d7d.json"
        self.names = {
            "catalog": "Phase11_5_20B_Validation_Manifest.csv",
            "evidence": "E6D5D_Sanitized_Evidence_Candidate.csv",
            "codebook": "E6D5B_Complete_Mechanism_Codebook.csv",
            "annotations": "E6D3F_Final_AI_Preliminary_260.csv",
        }
        rows = []
        hashes = {}
        for key, filename in self.names.items():
            content = ("synthetic-" + key).encode()
            (self.root / filename).write_bytes(content)
            fingerprint = hashlib.sha256(content).hexdigest().upper()
            hashes[key] = fingerprint
            rows.append({
                "relative_path": filename,
                "size_bytes": len(content),
                "sha256": fingerprint,
            })
        with self.manifest.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["relative_path", "size_bytes", "sha256"]
            )
            writer.writeheader()
            writer.writerows(rows)
        self.report = {
            "validation": {"passed": True},
            "counts": {
                "cases": 20,
                "paragraphs": 282,
                "mechanisms": 13,
                "annotations": 260,
                "positive": 51,
                "negative": 0,
                "uncertain": 209,
            },
            "input_sha256": hashes,
        }
        self.save_report()

    def save_report(self):
        self.d7d.write_text(json.dumps(self.report), encoding="utf-8")

    def check(self):
        return validate(self.root, self.manifest, self.d7d)

    def test_valid_inputs(self):
        self.assertTrue(self.check()["passed"])

    def test_modified_input_rejected(self):
        path = self.root / self.names["catalog"]
        path.write_bytes(b"changed synthetic content")
        self.assertFalse(self.check()["passed"])

    def test_missing_input_rejected(self):
        (self.root / self.names["evidence"]).unlink()
        self.assertFalse(self.check()["passed"])

    def test_old_report_hash_mismatch_rejected(self):
        self.report["input_sha256"]["codebook"] = "0" * 64
        self.save_report()
        self.assertFalse(self.check()["passed"])

    def test_incorrect_report_count_rejected(self):
        self.report["counts"]["cases"] = 19
        self.save_report()
        self.assertFalse(self.check()["passed"])

if __name__ == "__main__":
    unittest.main()
