import csv, hashlib, json, tempfile, unittest, zipfile
from pathlib import Path
from stage_mfs_candidates import audit, group_candidates, run, normalize, family

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.catalog={}
    def tearDown(self): self.tmp.cleanup()
    def make(self,name="A",data="text,label,source,annotation_process\nbKash notice 12,ham,SMS,MANUAL\nbKash notice 12,ham,SMS,MANUAL\nother,scam,Telegram,ANNOTATOR-REVIEWED\n",labels=None,brands=None,groups=2):
        raw=data.encode()
        archive=self.root/(name+".zip")
        with zipfile.ZipFile(archive,"w") as z: z.writestr("data.csv",raw)
        spec={"archive":archive.name,"sha256":hashlib.sha256(archive.read_bytes()).hexdigest(),
              "member":"data.csv","publisher":"https://example.invalid","labels":labels or {"ham":2,"scam":1},
              "brands":brands or {"ham":2,"scam":0},"exact_groups":groups,"metadata":["source","annotation_process","date"]}
        self.catalog[name]=spec
        return spec,raw
    def test_expected_counts_and_default_no_locators(self):
        self.make()
        dest=self.root/"out"
        r=run(self.root,dest,catalog=self.catalog)
        self.assertTrue(r["local_counts_reconciled"])
        self.assertEqual(r["candidate_groups"]["candidate_rows"],2)
        self.assertEqual(r["candidate_groups"]["candidate_exact_groups"],1)
        self.assertEqual(r["candidate_groups"]["candidate_metadata_counts"]["A.source"],{"sms":2})
        self.assertEqual(list(dest.iterdir()),[dest/"Phase_27_13E_Aggregate.json"])
        self.assertNotIn("bKash notice", (dest/"Phase_27_13E_Aggregate.json").read_text())
    def test_hash_mismatch(self):
        spec,_=self.make()
        spec["sha256"]="0"*64
        r,rr=audit(self.root,"A",spec)
        self.assertEqual(r["status"],"ARCHIVE_HASH_MISMATCH_NOT_PARSED")
        self.assertFalse(rr)
    def test_missing_archive(self):
        spec,_=self.make()
        (self.root/spec["archive"]).unlink()
        self.assertEqual(audit(self.root,"A",spec)[0]["status"],"ARCHIVE_MISSING")
    def test_counts_mismatch(self):
        spec,_=self.make()
        spec["exact_groups"]=99
        r=run(self.root,self.root/"out",catalog=self.catalog,stage=True,rights_ref="test only",attested=True)
        self.assertFalse(r["local_counts_reconciled"])
        self.assertIsNone(r["candidate_groups"])
        self.assertEqual(r["private_staging"],"BLOCKED_LOCAL_COUNT_OR_INTEGRITY_FAILURE")
    def test_ref_comparison(self):
        spec,raw=self.make()
        p=self.root/"reference.csv";p.write_bytes(raw)
        self.assertTrue(audit(self.root,"A",spec,p)[0]["publisher_byte_comparison"].startswith("BYTE_MATCH"))
        p.write_bytes(raw+b"\n")
        self.assertTrue(audit(self.root,"A",spec,p)[0]["publisher_byte_comparison"].startswith("BYTE_MISMATCH"))
    def test_unknown_reference(self):
        spec,_=self.make()
        self.assertEqual(audit(self.root,"A",spec,self.root/"missing.csv")[0]["publisher_byte_comparison"],"REFERENCE_FILE_NOT_FOUND")
    def test_conflict_quarantine(self):
        self.make(data="text,label\nNagad notice,ham\nNagad notice,scam\n",labels={"ham":1,"scam":1},brands={"ham":1,"scam":1},groups=1)
        r=run(self.root,self.root/"out",catalog=self.catalog)
        self.assertEqual(r["candidate_groups"]["dispositions_by_exact_group"],{"QUARANTINE_LABEL_CONFLICT":1})
    def test_cross_source_and_coarse_group(self):
        self.make("A")
        self.make("B",data="text,label\nbKash notice 12,ham\nbKash notice 99,ham\n",
                  labels={"ham":2},brands={"ham":2},groups=2)
        r=run(self.root,self.root/"out",catalog=self.catalog)
        self.assertEqual(r["candidate_groups"]["full_corpus_cross_source_exact_groups"],1)
        self.assertEqual(r["candidate_groups"]["candidate_coarse_groups"],1)
        self.assertEqual(r["candidate_groups"]["dispositions_by_exact_group"]["QUARANTINE_CROSS_SOURCE"],1)
    def test_stage_gate_and_private_output(self):
        self.make()
        with self.assertRaises(ValueError): run(self.root,self.root/"out",stage=True,catalog=self.catalog)
        dest=self.root/"out"
        r=run(self.root,dest,stage=True,rights_ref="test authorization",attested=True,catalog=self.catalog)
        self.assertFalse(r["human_review_packets_created"])
        lines=(dest/"PRIVATE_Custodian_Candidate_Locators.csv").read_text(encoding="utf-8-sig")
        self.assertNotIn("bKash notice",lines)
        self.assertNotIn("test authorization",(dest/"Phase_27_13E_Aggregate.json").read_text())
        with (dest/"PRIVATE_Custodian_Candidate_Locators.csv").open(encoding="utf-8-sig",newline="") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]["candidate_group_id"],rows[1]["candidate_group_id"])
    def test_metadata_other_not_exposed(self):
        spec,_=self.make(data="text,label,source\nNagad notice,ham,PRIVATE_UNKNOWN\n",labels={"ham":1},brands={"ham":1},groups=1)
        r,_=audit(self.root,"A",spec)
        self.assertEqual(r["metadata_counts"]["source"],{"PRESENT_OTHER_NOT_EXPORTED":1})
        self.assertNotIn("PRIVATE_UNKNOWN",json.dumps(r))
    def test_git_and_existing_output_rejected(self):
        self.make()
        (self.root/".git").mkdir()
        with self.assertRaises(ValueError): run(self.root,self.root/"out",catalog=self.catalog)
        (self.root/".git").rmdir()
        with self.assertRaises(ValueError): run(self.root,self.root,catalog=self.catalog)
    def test_missing_key_column(self):
        spec,_=self.make(data="not_text,label\nNagad,ham\n",labels={"ham":1},brands={"ham":1},groups=1)
        self.assertEqual(audit(self.root,"A",spec)[0]["status"],"REQUIRED_COLUMN_MISSING")
    def test_normalization_consistency(self):
        self.assertEqual(normalize("  ＢＫＡＳＨ  Notice "),"bkash notice")
        self.assertEqual(family("notice 12"),family("notice 34"))

if __name__=="__main__": unittest.main()
