import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from optimize_group_partitions import make_groups,objectives,counts_for,score,greedy,refine,simulate,run
from stage_mfs_candidates import normalize,family

def row(i,text,label="ham",dataset="A",locked=True,expanded=True):
    t=normalize(text)
    return {"row":i,"dataset":dataset,"label":label,"exact":t,"coarse":family(t),"locked":locked,
            "expanded":expanded,"expanded_only":expanded and not locked}
def data():
    rows=[]
    for i in range(120):
        rows.append(row(i+1,f"notice marker{chr(65+i%24)} {i}",["ham","spam"][i%2],["A","B"][i%2],i%4==0,i%3==0 or i%4==0))
    rows.extend([row(121,"special marker alpha","scam","A"),row(122,"special marker beta","scam","A")])
    return rows
class Tests(unittest.TestCase):
    def test_group_count_conserved(self):
        r=simulate(data())
        self.assertEqual(r["rows"],122)
        for s in r["results"]:
            self.assertEqual(sum(s["balance_summary"]["all"]["partition_rows"].values()),122)
    def test_zero_crossing_all_methods(self):
        r=simulate(data())
        for s in r["results"]:
            self.assertEqual(s["exact_group_crossings"],0);self.assertEqual(s["coarse_group_crossings"],0)
    def test_reproducibility(self):
        self.assertEqual(simulate(data()),simulate(data()))
    def test_refinement_non_regression(self):
        r=simulate(data())
        self.assertLessEqual(r["results"][-1]["objective"],min(x["objective"] for x in r["results"][:2])+1e-9)
    def test_sparse_group_support(self):
        r=simulate(data())
        s=next(x for x in r["sparse_support"] if x["mode"]=="locked" and x["source_label"]=="scam")
        self.assertEqual(s["distinct_coarse_keys"],2)
        self.assertFalse(s["three_nonempty_partitions_possible_necessary_condition"])
    def test_large_group_lower_bound(self):
        r=simulate([row(i,"notice "+str(i)) for i in range(1,11)])
        s=next(x for x in r["sparse_support"] if x["mode"]=="all")
        self.assertEqual(s["largest_key_pct"],100)
        self.assertEqual(s["largest_key_excess_over_largest_target_rows"],3)
    def test_no_keyword_stratum(self):
        r=simulate([row(i,"ordinary "+chr(65+i),locked=False,expanded=False) for i in range(1,15)])
        self.assertNotIn("locked",r["results"][-1]["balance_summary"])
    def test_expansion_not_in_objective(self):
        g,t,_=make_groups(data())
        w,_=objectives(t)
        self.assertTrue(all(k[0] in {"all","locked"} for k in w))
    def test_refine_does_not_move_group_partially(self):
        g,t,_=make_groups(data());w,tar=objectives(t)
        a=greedy(g,t,w,tar);b,_,_=refine(g,t,a,w,tar)
        self.assertEqual(set(a),set(b))
        self.assertLessEqual(score(counts_for(g,b),w,tar),score(counts_for(g,a),w,tar)+1e-10)
    def test_no_raw_message_export(self):
        r=simulate([row(1,"PRIVATEEXAMPLE"),row(2,"PRIVATEEXAMPLE")])
        self.assertNotIn("PRIVATEEXAMPLE",json.dumps(r))
        self.assertNotIn("privateexample",json.dumps(r))
    def fixture(self,p):
        zpath=p/"fixture.zip"
        with zipfile.ZipFile(zpath,"w") as z:z.writestr("data.csv","text,label\nnagad,ham\nordinary,ham\n")
        spec={"archive":zpath.name,"sha256":hashlib.sha256(zpath.read_bytes()).hexdigest(),"member":"data.csv","publisher":"https://example.invalid","labels":{"ham":2},"brands":{"ham":1},"exact_groups":2,"metadata":[]}
        return {"A":spec}
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat=self.fixture(p)
            r=run(p,p/"out",cat,(2,2,2,1,1,1,1,1,1))
            self.assertEqual(r["status"],"AGGREGATE_BALANCE_SIMULATION_COMPLETE")
            self.assertEqual(list((p/"out").iterdir()),[p/"out"/"Phase_27_13H_Aggregate.json"])
    def test_prior_count_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat=self.fixture(p)
            r=run(p,p/"out",cat)
            self.assertEqual(r["status"],"PRIOR_FRAME_MISMATCH")
            self.assertNotIn("simulation",r)
    def test_integrity_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat=self.fixture(p);cat["A"]["sha256"]="0"*64
            r=run(p,p/"out",cat)
            self.assertEqual(r["status"],"INPUT_GATE_BLOCKED")
if __name__=="__main__":unittest.main()
