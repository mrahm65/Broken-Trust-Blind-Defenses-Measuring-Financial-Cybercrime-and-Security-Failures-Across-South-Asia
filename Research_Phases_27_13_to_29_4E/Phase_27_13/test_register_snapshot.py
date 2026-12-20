"""Synthetic tests only; reserved .invalid names; no network or genuine feed."""
import csv
import gzip
import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timezone
from register_snapshot import register

STAMP = "2026-01-01T12:00:00Z"
FIELDS = ["phish_id", "url", "submission_time", "verified", "verification_time", "online", "target"]

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.base = Path(self.t.name)
        self.root = self.base / "private"
        self.csv = self.base / "source.csv"
    def tearDown(self):
        self.t.cleanup()
    def phish(self, rows=None, compressed=False):
        rows = rows if rows is not None else [["1","https://example.invalid/fixture","2026-01-01T08:00:00Z","yes","2026-01-01T09:00:00Z","yes","TEST_FIXTURE"]]
        p = self.csv.with_suffix(".csv.gz") if compressed else self.csv
        with (gzip.open(p, "wt", newline="", encoding="utf-8") if compressed else p.open("w", newline="", encoding="utf-8")) as f:
            w=csv.writer(f);w.writerow(FIELDS);w.writerows(rows)
        return p
    def reg(self, file=None, **kwargs):
        opts=dict(source="phishtank",file=file or self.csv,root=self.root,captured_at=STAMP,rights_ref="SYNTHETIC-ONLY",authorized=True)
        opts.update(kwargs)
        return register(**opts)
    def test_valid_and_receipt(self):
        r=self.reg(self.phish())
        self.assertEqual(r["structural_qa"]["structurally_valid_rows"],1)
        self.assertEqual(r["intake_status"],"STRUCTURAL_PASS_PENDING_PROVENANCE_REVIEW")
        self.assertEqual(r["positive_gold_labels"],0)
        self.assertFalse(r["release_authorized"])
        saved=json.loads((self.root/"snapshots"/r["capture_id"]/"receipt.json").read_text())
        self.assertEqual(saved,r)
        self.assertNotIn("example.invalid",json.dumps(saved))
    def test_compressed(self):
        self.assertEqual(self.reg(self.phish(compressed=True))["structural_qa"]["rows"],1)
    def test_declined_rights(self):
        with self.assertRaises(ValueError): self.reg(self.phish(),authorized=False)
    def test_bad_schema(self):
        self.csv.write_text("not,provider,data\n1,2,3\n")
        with self.assertRaises(ValueError): self.reg()
    def test_empty_data(self):
        with self.assertRaises(ValueError): self.reg(self.phish([]))
    def test_future_verification_quarantine(self):
        r=self.reg(self.phish([["1","https://example.invalid/fixture","2026-01-01T08:00:00Z","yes","2026-01-01T13:00:00Z","yes","TEST_FIXTURE"]]))
        self.assertEqual(r["intake_status"],"QUARANTINE_PENDING_REVIEW")
        self.assertFalse(r["eligible_for_detection_metrics"])
    def test_duplicate_identifier(self):
        row=["1","https://example.invalid/fixture","2026-01-01T08:00:00Z","yes","2026-01-01T09:00:00Z","yes","TEST_FIXTURE"]
        r=self.reg(self.phish([row,row]))
        self.assertEqual(r["structural_qa"]["duplicate_identifiers"],1)
    def test_duplicate_capture_not_overwritten(self):
        p=self.phish()
        self.reg(p)
        with self.assertRaises(FileExistsError):self.reg(p)
    def test_git_checkout_rejected(self):
        self.root.mkdir(); (self.root/".git").mkdir()
        with self.assertRaises(ValueError): self.reg(self.phish())
    def test_naive_time_rejected(self):
        with self.assertRaises(ValueError): self.reg(self.phish(),captured_at="2026-01-01T12:00:00")
    def test_future_capture_rejected(self):
        with self.assertRaises(ValueError): self.reg(self.phish(),captured_at="2999-01-01T12:00:00Z")
    def test_tranco_requires_id(self):
        self.csv.write_text("1,example.invalid\n")
        with self.assertRaises(ValueError):self.reg(source="tranco",list_date="2026-01-01")
    def test_tranco_valid_is_not_benign(self):
        self.csv.write_text("1,example.invalid\n2,second.invalid\n")
        r=self.reg(source="tranco",list_id="SYNTHETIC",list_date="2026-01-01")
        self.assertEqual(r["structural_qa"]["structurally_valid_rows"],2)
        self.assertEqual(r["benign_gold_labels"],0)
    def test_tranco_duplicate_bad_rank_quarantined(self):
        self.csv.write_text("1,example.invalid\n5,example.invalid\n")
        r=self.reg(source="tranco",list_id="SYNTHETIC",list_date="2026-01-01")
        self.assertEqual(r["structural_qa"]["invalid_rows"],1)
        self.assertEqual(r["intake_status"],"QUARANTINE_PENDING_REVIEW")
    def test_list_date_future(self):
        self.csv.write_text("1,example.invalid\n")
        with self.assertRaises(ValueError):self.reg(source="tranco",list_id="SYNTHETIC",list_date="2026-01-02")

if __name__ == "__main__":unittest.main(verbosity=2)
