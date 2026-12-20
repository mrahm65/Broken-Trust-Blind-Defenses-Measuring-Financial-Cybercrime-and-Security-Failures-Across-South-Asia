import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from audit_candidate_sensitivity import selection,summarize,partition_audit,run,token_character
from stage_mfs_candidates import normalize,family,PATTERNS

def record(row,s,label="ham",dataset="A"):
    s=normalize(s)
    return {"dataset":dataset,"row":row,"label":label,"exact":s,"coarse":family(s),
            "match":any(p.search(s) for p in PATTERNS.values()),"meta":{"source":"sms","annotation_process":"manual"}}

class Tests(unittest.TestCase):
    def test_locked_preservation(self):
        for s in ("bKash notice","Nagad","rocket","upay","DBBL","ordinary"):
            a,b=selection(normalize(s))
            self.assertTrue(a<=b)
    def test_exploratory_bengali_alias(self):
        a,b=selection(normalize("ডিবিবিএল"))
        self.assertEqual(a,set());self.assertEqual(b,{"DBBL"})
    def test_boundary_combining_marks(self):
        self.assertTrue(token_character("\u09bc"))
        self.assertIn("Upay",selection(normalize("উপায়"))[1])
    def test_no_substring_rocket(self):
        self.assertNotIn("Rocket",selection(normalize("rocketry"))[1])
    def test_dedup_and_expansion_counts(self):
        rows=[record(1,"bKash notice 10"),record(2,"bKash notice 10"),record(3,"bKash notice 11"),record(4,"ডিবিবিএল"),record(5,"ordinary")]
        items,s,strata,b=summarize(rows)
        self.assertEqual(s["locked"]["rows"],3)
        self.assertEqual(s["locked"]["exact_groups"],2)
        self.assertEqual(s["locked"]["coarse_groups"],1)
        self.assertEqual(s["expanded"]["rows"],4)
        self.assertEqual(s["expanded_only"]["rows"],1)
        self.assertEqual(s["expanded_only_exact_overlap_with_locked"],0)
        self.assertNotIn("bKash notice",json.dumps(s))
    def test_cross_source_conflict(self):
        items,s,_,_=summarize([record(1,"bKash notice","ham","A"),record(2,"bKash notice","scam","A"),record(1,"bKash notice","spam","B")])
        self.assertEqual(s["locked"]["cross_source_exact_groups"],1)
        self.assertEqual(s["locked"]["within_source_conflicting_exact_groups"],1)
    def test_unique_row_partition_vs_grouping(self):
        items,*_=summarize([record(i,"bKash notice 10") for i in range(1,101)])
        self.assertEqual(partition_audit(items,"row_random")["full_exact_groups_crossing_partitions"],1)
        self.assertEqual(partition_audit(items,"exact_group")["full_exact_groups_crossing_partitions"],0)
        self.assertEqual(partition_audit(items,"coarse_group")["full_coarse_groups_crossing_partitions"],0)
    def test_coarse_group_partition_eliminates_coarse_crossings(self):
        items,*_=summarize([record(i,f"bKash notice {i}") for i in range(1,101)])
        a=partition_audit(items,"exact_group");b=partition_audit(items,"coarse_group")
        self.assertGreater(a["full_coarse_groups_crossing_partitions"],0)
        self.assertEqual(b["full_coarse_groups_crossing_partitions"],0)
        self.assertEqual(b["full_exact_groups_crossing_partitions"],0)
    def test_partition_accounting(self):
        items,*_=summarize([record(i,f"nagad notice {i}") for i in range(1,41)])
        a=partition_audit(items,"coarse_group")
        self.assertEqual(sum(x["rows"] for x in a["source_label_partition_counts"]),40)
        self.assertEqual(sum(x["locked_candidate_rows"] for x in a["source_label_partition_counts"]),40)
    def test_locked_mismatch(self):
        with self.assertRaises(ValueError):summarize([{**record(1,"nagad"),"match":False}])
    def fixture(self,root):
        p=root/"A.zip"
        with zipfile.ZipFile(p,"w") as z:z.writestr("data.csv","text,label,source\nnagad,ham,sms\nother,ham,sms\n")
        spec={"archive":p.name,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"member":"data.csv",
              "publisher":"https://example.invalid","labels":{"ham":2},"brands":{"ham":1},"exact_groups":2,"metadata":["source"]}
        return {"A":spec}
    def test_real_pipeline_synthetic_fixture(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);catalog=self.fixture(p)
            r=run(p,p/"out",catalog=catalog,expected_locked=(1,1,1))
            self.assertEqual(r["status"],"AGGREGATE_AUDIT_COMPLETE")
            self.assertEqual(r["gold_labels"],0)
            self.assertEqual(len(r["partition_simulations"]),3)
            self.assertEqual(list((p/"out").iterdir()),[p/"out"/"Phase_27_13G_Aggregate.json"])
    def test_wrong_expected_frame_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);catalog=self.fixture(p)
            r=run(p,p/"out",catalog=catalog,expected_locked=(99,99,99))
            self.assertEqual(r["status"],"LOCKED_FRAME_MISMATCH")
            self.assertNotIn("partition_simulations",r)
    def test_hash_gate_blocks(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);catalog=self.fixture(p);catalog["A"]["sha256"]="0"*64
            r=run(p,p/"out",catalog=catalog)
            self.assertEqual(r["status"],"INPUT_GATE_BLOCKED")
            self.assertNotIn("selection_sensitivity",r)
if __name__=="__main__":unittest.main()
