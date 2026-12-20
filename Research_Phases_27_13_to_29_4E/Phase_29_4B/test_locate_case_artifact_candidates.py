"""Tests use artificial filenames only."""
import json
import tempfile
import unittest
import zipfile
import warnings
from pathlib import Path
from unittest.mock import patch
from locate_case_artifact_candidates import inventory,tag,kind,save,GateError

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.docs=self.root/"docs";self.docs.mkdir()
    def tearDown(self):self.tmp.cleanup()
    def file(self,rel):
        p=self.docs/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b"synthetic");return p
    def zip(self,items):
        p=self.root/"local.zip"
        with zipfile.ZipFile(p,"w") as z:
            for name in items:z.writestr(name,b"synthetic")
        return p
    def scan(self,roots=None,zips=None,**kw):
        return inventory([self.docs] if roots is None else roots,zips or [],**kw)
    def test_case_hint(self):
        self.assertEqual(tag("BD-P11-001/screenshot.png")[0],"001")
        self.assertEqual(tag("bd_p11_020_x.pdf")[0],"020")
    def test_no_false_case_id(self):
        self.assertIsNone(tag("BD-P11-021.png")[0])
        self.assertIsNone(tag("BD-P11-0019.png")[0])
    def test_multiple_case_hints(self):
        self.assertEqual(tag("BD-P11-001/BD-P11-002.pdf")[1],"AMBIGUOUS_MULTIPLE_CASE_HINTS")
    def test_format_not_authenticity(self):
        self.file("BD-P11-001/image.png");r,_=self.scan()
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["IMAGE_MEDIA"],1)
        self.assertEqual(r["verified_original_scam_artifacts_from_metadata_scan"],0)
    def test_publisher_excluded(self):
        self.file("BD-P11-001-Publisher.html");r,_=self.scan()
        self.assertEqual(r["scan_counts"]["registered_publisher_filename_occurrences_excluded"],1)
        self.assertEqual(r["case_count_with_at_least_one_nonpublisher_filename_hint"],0)
    def test_unlinked_no_case_assignment(self):
        self.file("screenshot.png");r,_=self.scan()
        self.assertEqual(r["unlinked_format_counts"]["IMAGE_MEDIA"],1)
        self.assertEqual(r["case_count_with_at_least_one_nonpublisher_filename_hint"],0)
    def test_nonexclusive_case_coverage(self):
        self.file("BD-P11-001/a.png");self.file("BD-P11-001/b.png");self.file("BD-P11-001/c.pdf")
        r,_=self.scan()
        self.assertEqual(r["case_count_with_format_hint_nonexclusive"]["IMAGE_MEDIA"],1)
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["IMAGE_MEDIA"],2)
    def test_no_file_content_open(self):
        self.file("BD-P11-001/image.png")
        with patch.object(Path,"open",side_effect=AssertionError("Content must not be opened")):
            r,_=self.scan()
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["IMAGE_MEDIA"],1)
    def test_zip_metadata_only(self):
        p=self.zip(["BD-P11-002/message.eml"])
        with patch.object(zipfile.ZipFile,"open",side_effect=AssertionError("Member must not be opened")):
            r,_=self.scan(roots=[],zips=[p])
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["MESSAGE_EXPORT_FORMAT"],1)
    def test_zip_duplicate_skipped(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            p=self.zip(["BD-P11-001/x.png","BD-P11-001/x.png"])
        r,_=self.scan(roots=[],zips=[p])
        self.assertEqual(r["scan_counts"]["unsafe_or_duplicate_zip_members_skipped"],2)
        self.assertFalse(r["scan_coverage_complete_within_supported_scope"])
    def test_zip_traversal_skipped(self):
        p=self.zip(["../BD-P11-001/x.png"]);r,_=self.scan(roots=[],zips=[p])
        self.assertEqual(r["scan_counts"]["unsafe_or_duplicate_zip_members_skipped"],1)
    def test_zip_not_nested(self):
        p=self.zip(["BD-P11-001/nested.zip"]);r,_=self.scan(roots=[],zips=[p])
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["ARCHIVE_FORMAT"],1)
        self.assertEqual(r["scan_counts"]["zips_examined"],1)
    def test_generated_phase_tree_excluded(self):
        self.file("D8_Human_Annotation/BD-P11-001/a.csv")
        r,_=self.scan();self.assertEqual(r["scan_counts"]["excluded_directories"],1)
        self.assertEqual(r["case_count_with_at_least_one_nonpublisher_filename_hint"],0)
    def test_overlapping_roots(self):
        self.file("BD-P11-001/a.png")
        r,_=self.scan(roots=[self.docs,self.docs/"BD-P11-001"])
        self.assertEqual(r["case_linked_nonpublisher_format_counts"]["IMAGE_MEDIA"],1)
    def test_entry_budget(self):
        self.file("BD-P11-001.png");self.file("BD-P11-002.png")
        r,_=self.scan(limit=1);self.assertFalse(r["scan_coverage_complete_within_supported_scope"])
    def test_depth_budget(self):
        self.file("BD-P11-001/a.png");r,_=self.scan(depth_limit=0)
        self.assertFalse(r["scan_coverage_complete_within_supported_scope"])
    def test_missing_scope(self):
        r,_=self.scan(roots=[self.root/"missing"])
        self.assertFalse(r["scan_coverage_complete_within_supported_scope"])
    def test_aggregate_privacy(self):
        self.file("BD-P11-001/private.png");r,rows=self.scan(private_index=True)
        self.assertEqual(len(rows),1)
        self.assertNotIn("private.png",json.dumps(r))
        self.assertNotIn(str(self.root),json.dumps(r))
        self.assertFalse(r["samples_drawn"])
    def test_output_private_optin(self):
        self.file("BD-P11-001/private.png");r,rows=self.scan(private_index=True)
        p=self.root/"out";save(r,rows,p)
        self.assertTrue((p/"PRIVATE_Case_Filename_Hints.csv").exists())
        self.assertEqual(json.loads((p/"Phase_29_4C_Local_Metadata_Aggregate.json").read_text()),r)
    def test_output_existing(self):
        r,rows=self.scan()
        with self.assertRaisesRegex(GateError,"OUTPUT_EXISTS"):save(r,rows,self.docs)
    def test_git_output_blocked(self):
        (self.root/".git").mkdir()
        with self.assertRaisesRegex(GateError,"OUTPUT_GIT_BLOCKED"):save({},[],self.root/"out")
    def test_no_private_index_default(self):
        self.file("BD-P11-001/a.png");r,rows=self.scan()
        self.assertEqual(rows,[])
        p=self.root/"out";save(r,rows,p)
        self.assertEqual(len(list(p.iterdir())),1)

if __name__=="__main__":unittest.main()
