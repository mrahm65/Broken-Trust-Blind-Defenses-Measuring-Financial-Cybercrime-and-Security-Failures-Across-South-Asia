import copy
import tempfile
import unittest
import zipfile
from pathlib import Path
from inventory_unlinked_web import inventory, GateError
from triage_unlinked_web import load_prior, check_scan, result_for, save, CODES

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)
        self.a=self.p/"a";self.a.mkdir()
        self.b=self.p/"b";self.b.mkdir()
        for i in range(13):
            (self.a/f"capture{i}.html").write_bytes(b"synthetic not parsed")
        for i in range(1,21):
            (self.a/f"BD-P11-{i:03d}-Publisher.html").write_bytes(b"synthetic")
        for i in range(5):
            (self.b/f"BD_P11_012_{i}.csv").write_bytes(b"synthetic")
        (self.b/"BD_P11_011_notes.txt").write_text("synthetic")
        self.z=self.p/"z.zip"
        with zipfile.ZipFile(self.z,"w") as z:
            z.writestr("unlinked.mhtml","synthetic")
            z.writestr("other.csv","synthetic")
    def scan(self):
        return inventory([self.a,self.b],[self.z],private_index=True)
    def test_frozen_inputs(self):
        c,d=load_prior()
        self.assertEqual(c["unlinked_format_counts"]["WEB_CAPTURE_FORMAT"],14)
        self.assertEqual(d["operator_category_counts"][CODES["1"]],5)
    def test_target_only(self):
        r,rows=self.scan()
        self.assertEqual(len(rows),14)
        self.assertTrue(all(x["case_hint"]=="UNLINKED" for x in rows))
        self.assertEqual(sum(bool(x["zip_member_PRIVATE"]) for x in rows),1)
        self.assertEqual(r["scan_counts"]["registered_publisher_filename_occurrences_excluded"],20)
    def test_gate(self):
        r,rows=self.scan();c,_=load_prior()
        self.assertEqual(len(check_scan(r,rows,c)),14)
    def test_changed_count(self):
        (self.a/"additional.har").write_text("fixture")
        r,rows=self.scan();c,_=load_prior()
        with self.assertRaises(GateError):check_scan(r,rows,c)
    def test_partial(self):
        r,rows=self.scan();c,_=load_prior()
        r["scan_coverage_complete_within_supported_scope"]=False
        with self.assertRaises(GateError):check_scan(r,rows,c)
    def test_scope_change(self):
        r,rows=self.scan();c,_=load_prior()
        r["directory_roots_supplied"]=1
        with self.assertRaises(GateError):check_scan(r,rows,c)
    def test_duplicate(self):
        r,rows=self.scan();c,_=load_prior();rows[-1]=rows[0]
        with self.assertRaises(GateError):check_scan(r,rows,c)
    def test_case_linked_web_block(self):
        (self.a/"BD_P11_001_added.html").write_text("fixture")
        r,rows=self.scan();c,_=load_prior()
        with self.assertRaises(GateError):check_scan(r,rows,c)
    def test_no_content_parsing(self):
        (self.a/"capture0.html").write_bytes(b"\x00\xff")
        r,rows=self.scan();self.assertEqual(len(rows),14)
    def test_aggregate_no_locators(self):
        r,rows=self.scan()
        result=result_for(r,rows,["1"]*10+["3"]+["5"]*3)
        self.assertEqual(result["potential_original_occurrences_operator_reported"],1)
        self.assertEqual(result["verified_original_scam_artifacts_from_triage"],0)
        self.assertFalse(result["prior_occurrence_identity_reconciled"])
        self.assertNotIn("capture0",str(result))
        self.assertNotIn(str(self.p),str(result))
    def test_bad_decisions(self):
        r,rows=self.scan()
        with self.assertRaises(GateError):result_for(r,rows,["1"]*13+["6"])
    def test_output_no_overwrite(self):
        r,rows=self.scan();p=self.p/"output"
        save(p,r,rows,["5"]*14)
        self.assertTrue((p/"Phase_29_4E_Triage_Aggregate.json").exists())
        with self.assertRaises(GateError):save(p,r,rows,["5"]*14)
if __name__=="__main__":unittest.main()
