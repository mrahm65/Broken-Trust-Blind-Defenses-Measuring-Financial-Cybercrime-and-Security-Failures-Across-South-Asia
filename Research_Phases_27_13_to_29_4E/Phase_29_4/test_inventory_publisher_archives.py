"""Synthetic metadata/archive fixtures only. No real publisher content."""
import csv
import hashlib
import json
import os
import tempfile
import unittest
import zipfile
import warnings
from pathlib import Path
from inventory_publisher_archives import (GateError, references, scan, write_report,
    inspect_file, safe_member, STATUSES, REFERENCE)

A="BD-P11-001-Publisher.html"
B="BD-P11-002-Publisher.html"
BYTES=b"SYNTHETIC DOCUMENT ONLY"
R={A.casefold():(len(BYTES),hashlib.sha256(BYTES).hexdigest()),
   B.casefold():(len(BYTES),hashlib.sha256(BYTES).hexdigest())}

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.docs=self.root/"docs";self.docs.mkdir()
    def tearDown(self):
        self.tmp.cleanup()
    def file(self,name=A,data=BYTES,sub=None):
        d=self.docs if sub is None else self.docs/sub
        d.mkdir(exist_ok=True,parents=True)
        p=d/name; p.write_bytes(data); return p
    def zip(self,items):
        p=self.root/"test.zip"
        with zipfile.ZipFile(p,"w",zipfile.ZIP_DEFLATED) as z:
            for name,data in items:
                z.writestr(name,data)
        return p
    def runscan(self,roots=None,zips=None,**kw):
        return scan(R,[self.docs] if roots is None else roots,zips or [],**kw)
    def test_frozen_reference(self):
        r=references()
        self.assertEqual(len(r),20)
        self.assertEqual(sum(x[0] for x in r.values()),6306754)
    def test_exact(self):
        self.file()
        r=self.runscan()
        self.assertEqual(r["publisher_article_documents_with_at_least_one_exact_copy"],1)
        self.assertEqual(r["document_status_counts"][STATUSES[0]],1)
        self.assertEqual(r["document_status_counts"][STATUSES[4]],1)
        self.assertEqual(r["unique_expected_publisher_article_bytes_confirmed"],len(BYTES))
    def test_case_insensitive_name(self):
        self.file(A.lower())
        self.assertEqual(self.runscan()["matching_copy_count"],1)
    def test_same_length_mismatch(self):
        self.file(data=b"x"*len(BYTES))
        self.assertEqual(self.runscan()["document_status_counts"][STATUSES[2]],1)
    def test_size_mismatch(self):
        self.file(data=b"x")
        self.assertEqual(self.runscan()["nonmatching_copy_count"],1)
    def test_conflicting_copies(self):
        self.file(sub="a")
        self.file(data=b"x",sub="b")
        r=self.runscan()
        self.assertEqual(r["document_status_counts"][STATUSES[1]],1)
        self.assertEqual(r["publisher_article_documents_with_at_least_one_exact_copy"],1)
    def test_duplicate_matching_copies_count_unique_docs(self):
        self.file(sub="a");self.file(sub="b")
        r=self.runscan()
        self.assertEqual(r["publisher_article_documents_with_at_least_one_exact_copy"],1)
        self.assertEqual(r["matching_copy_count"],2)
    def test_overlapping_roots(self):
        p=self.file(sub="nested")
        r=self.runscan(roots=[self.docs,p.parent])
        self.assertEqual(r["matching_copy_count"],1)
    def test_wrong_basename_not_opened(self):
        self.file("unrelated.html")
        self.assertEqual(self.runscan()["scan_counts"]["candidate_copies_checked"],0)
    def test_zip_only(self):
        p=self.zip([("inside/"+A,BYTES)])
        r=self.runscan(roots=[],zips=[p])
        self.assertEqual(r["matching_copy_count"],1)
        self.assertEqual(r["scan_counts"]["zip_files_opened"],1)
    def test_zip_deduplicated(self):
        p=self.zip([("inside/"+A,BYTES)])
        r=self.runscan(roots=[],zips=[p,p])
        self.assertEqual(r["matching_copy_count"],1)
    def test_nested_zip_not_read(self):
        p=self.zip([("inside/archive.zip",BYTES)])
        self.assertEqual(self.runscan(roots=[],zips=[p])["matching_copy_count"],0)
    def test_zip_traversal_member_blocked(self):
        p=self.zip([("../"+A,BYTES)])
        r=self.runscan(roots=[],zips=[p])
        self.assertEqual(r["unreadable_copy_count"],1)
        self.assertFalse(r["scan_coverage_complete_within_declared_supported_scope"])
    def test_duplicate_zip_member_paths(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            p=self.zip([(A,BYTES),(A,BYTES)])
        r=self.runscan(roots=[],zips=[p])
        self.assertEqual(r["unreadable_copy_count"],2)
        self.assertEqual(r["matching_copy_count"],0)
    def test_corrupt_zip(self):
        p=self.root/"bad.zip";p.write_bytes(b"not a zip")
        r=self.runscan(roots=[],zips=[p])
        self.assertEqual(r["scan_counts"]["zip_read_errors"],1)
        self.assertEqual(r["document_status_counts"][STATUSES[5]],2)
    def test_missing_root(self):
        r=self.runscan(roots=[self.root/"missing"])
        self.assertEqual(r["scan_counts"]["root_unavailable_or_blocked"],1)
        self.assertEqual(r["document_status_counts"][STATUSES[5]],2)
    def test_empty_scope_rejected(self):
        with self.assertRaisesRegex(GateError,"NO_INPUT_SCOPE"):
            self.runscan(roots=[],zips=[])
    def test_depth_cap(self):
        self.file(sub="nested")
        r=self.runscan(max_depth=0)
        self.assertFalse(r["scan_coverage_complete_within_declared_supported_scope"])
        self.assertEqual(r["document_status_counts"][STATUSES[5]],2)
    def test_entry_cap(self):
        self.file();self.file(B)
        r=self.runscan(max_entries=1)
        self.assertEqual(r["scan_counts"]["entry_budget_reached"],1)
        self.assertFalse(r["scan_coverage_complete_within_declared_supported_scope"])
    def test_candidate_cap(self):
        self.file();self.file(B)
        r=self.runscan(max_candidates=1)
        self.assertEqual(r["scan_counts"]["candidate_budget_reached"],1)
        self.assertFalse(r["scan_coverage_complete_within_declared_supported_scope"])
    def test_git_skipped(self):
        d=self.docs/"repo";d.mkdir();(d/".git").mkdir()
        (d/A).write_bytes(BYTES)
        self.assertEqual(self.runscan()["matching_copy_count"],0)
    def test_root_git_blocked(self):
        (self.docs/".git").mkdir();self.file()
        r=self.runscan()
        self.assertEqual(r["scan_counts"]["root_unavailable_or_blocked"],1)
    def test_symlink_candidate_blocked(self):
        p=self.root/"somefile";p.write_bytes(BYTES)
        try:
            (self.docs/A).symlink_to(p)
        except (OSError,NotImplementedError):
            self.skipTest("Host does not permit symlink creation")
        r=self.runscan()
        self.assertEqual(r["matching_copy_count"],0)
        self.assertEqual(r["unreadable_copy_count"],1)
    def test_reference_reject_duplicate(self):
        p=self.root/"reference.csv"
        with p.open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["filename","expected_bytes","expected_sha256","document_type"])
            row=[A,len(BYTES),hashlib.sha256(BYTES).hexdigest(),"PUBLISHER_ARTICLE_HTML"]
            w.writerow(row);w.writerow(row)
        with self.assertRaisesRegex(GateError,"REFERENCE_DUPLICATE"):
            references(p,expected_count=2)
    def test_reference_reject_hash(self):
        p=self.root/"reference.csv"
        p.write_text("filename,expected_bytes,expected_sha256,document_type\n"+A+",10,wrong,PUBLISHER_ARTICLE_HTML\n")
        with self.assertRaisesRegex(GateError,"REFERENCE_HASH"):
            references(p,expected_count=1)
    def test_aggregate_no_paths_ids_or_content(self):
        self.file();r=self.runscan()
        s=json.dumps(r)
        self.assertNotIn(A,s);self.assertNotIn(str(self.root),s);self.assertNotIn(BYTES.decode(),s)
        self.assertEqual(sum(r["document_status_counts"].values()),2)
        self.assertEqual(r["verified_original_scam_artifacts_from_this_scan"],0)
        self.assertFalse(r["samples_drawn"])
        self.assertFalse(r["release_authorized"])
    def test_non_overwrite(self):
        with self.assertRaisesRegex(GateError,"OUTPUT_ALREADY_EXISTS"):
            write_report(self.runscan(),self.docs)
    def test_git_output_blocked(self):
        (self.root/".git").mkdir()
        with self.assertRaisesRegex(GateError,"OUTPUT_GIT_BLOCKED"):
            write_report(self.runscan(),self.root/"out")
    def test_new_output(self):
        p=self.root/"out"
        r=self.runscan()
        write_report(r,p)
        self.assertEqual(json.loads((p/"Phase_29_4B_Local_Publisher_Archive_Aggregate.json").read_text()),r)
        self.assertEqual(len(list(p.iterdir())),2)

if __name__=="__main__":
    unittest.main()
