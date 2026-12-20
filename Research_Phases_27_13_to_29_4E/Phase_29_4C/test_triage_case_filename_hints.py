import csv
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from triage_case_filename_hints import KEYS, GateError, CODES, read_index, make_result, save, prompt

def fixture():
    rows=[]
    for i in range(6):
        rows.append(dict(case_hint="001" if i<3 else "002",linkage_basis="SINGLE_CASE_FILENAME_HINT",
            format_hint="STRUCTURED_RECORD_FORMAT" if i<5 else "DOCUMENT_FORMAT",
            size_bytes=str(i+20),local_path_PRIVATE=f"C:/synthetic/missing_{i}.csv",zip_member_PRIVATE="",
            verification_status="UNVERIFIED_FILENAME_OR_FORMAT_HINT_ONLY"))
    return rows

class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.path=self.root/"PRIVATE_Case_Filename_Hints.csv"
    def tearDown(self):self.tmp.cleanup()
    def write(self,rows):
        with self.path.open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=KEYS);w.writeheader();w.writerows(rows)
    def test_valid(self):
        self.write(fixture());self.assertEqual(read_index(self.path),fixture())
    def test_exact_six_required(self):
        self.write(fixture()[:5])
        with self.assertRaisesRegex(GateError,"INDEX_EXPECTED_SIX_ROWS"):read_index(self.path)
    def test_format_counts(self):
        r=fixture();r[0]["format_hint"]="DOCUMENT_FORMAT";self.write(r)
        with self.assertRaisesRegex(GateError,"FORMAT_COUNTS"):read_index(self.path)
    def test_case_count(self):
        r=fixture()
        for row in r:row["case_hint"]="001"
        self.write(r)
        with self.assertRaisesRegex(GateError,"CASE_COUNT"):read_index(self.path)
    def test_duplicate_locator(self):
        r=fixture();r[1]["local_path_PRIVATE"]=r[0]["local_path_PRIVATE"];self.write(r)
        with self.assertRaisesRegex(GateError,"DUPLICATE_LOCATOR"):read_index(self.path)
    def test_case_unverified_gate(self):
        r=fixture();r[0]["verification_status"]="VERIFIED";self.write(r)
        with self.assertRaisesRegex(GateError,"VERIFICATION_STATUS"):read_index(self.path)
    def test_no_artifact_path_read(self):
        self.write(fixture());rows=read_index(self.path)
        r,_=make_result(rows,["3"]*6)
        self.assertEqual(r["potential_original_occurrences_operator_reported"],6)
        self.assertEqual(r["verified_original_scam_artifacts_from_triage"],0)
    def test_unresolved_default(self):
        with patch("builtins.input",return_value=""),patch("builtins.print"):
            self.assertEqual(prompt(fixture()),["5"]*6)
    def test_counts(self):
        r,_=make_result(fixture(),["1","2","3","3","4","5"])
        self.assertEqual(sum(r["operator_category_counts"].values()),6)
        self.assertEqual(r["potential_original_case_filename_hints_nonexclusive"],2)
        self.assertEqual(r["unresolved_occurrences"],1)
        self.assertFalse(r["actual_samples_drawn"])
    def test_fails_missing_decision(self):
        with self.assertRaisesRegex(GateError,"DECISION_COUNT"):make_result(fixture(),["1"])
    def test_fails_invalid_decision(self):
        with self.assertRaisesRegex(GateError,"DECISION_CODE"):make_result(fixture(),["1","2","9","3","4","5"])
    def test_aggregate_no_private_paths(self):
        r,d=make_result(fixture(),["5"]*6)
        self.assertNotIn("missing_",json.dumps(r));self.assertNotIn("case_hint_PRIVATE",json.dumps(r))
        save(self.root/"out",r,d)
        out=json.loads((self.root/"out"/"Phase_29_4D_Triage_Aggregate.json").read_text());self.assertEqual(r,out)
    def test_no_overwrite(self):
        r,d=make_result(fixture(),["5"]*6)
        with self.assertRaisesRegex(GateError,"OUTPUT_EXISTS"):save(self.root,r,d)
    def test_git_output_blocked(self):
        (self.root/".git").mkdir()
        r,d=make_result(fixture(),["5"]*6)
        with self.assertRaisesRegex(GateError,"GIT_BLOCKED"):save(self.root/"out",r,d)

if __name__=="__main__":unittest.main()
