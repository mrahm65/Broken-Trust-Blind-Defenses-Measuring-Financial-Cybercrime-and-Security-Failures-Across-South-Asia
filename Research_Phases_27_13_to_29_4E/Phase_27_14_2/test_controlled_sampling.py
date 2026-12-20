import copy, unittest
from collections import Counter
from fractions import Fraction
from unittest.mock import patch
import tempfile
from pathlib import Path
import controlled_sampling as c
import reviewer_workflow as q
import source_frame_adapter as adapter

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=c.plan();cls.rows,cls.d=c.synthetic_fixture(cls.a)
        cls.s,cls.dex=c.prepare(cls.rows,cls.d,cls.a)
        cls.sample,cls.summary=c.synthetic_run()
    def test_frozen_plan(self):
        self.assertEqual(len(self.a),19)
        self.assertEqual(sum(int(v["groups"]) for v in self.a.values()),7325)
    def test_fixture(self):
        self.assertEqual(len(self.rows),10806)
        self.assertEqual(len({r["exact"] for r in self.rows}),10781)
        self.assertEqual(len({r["coarse"] for r in self.rows}),7326)
    def test_quota(self):
        self.assertEqual(Counter(r["stratum"] for r in self.sample if r["role"]=="PRIMARY"),
                         {k:int(v["planned_groups"]) for k,v in self.a.items()})
    def test_rare_census(self):
        got=[r for r in self.sample if r["role"]=="PRIMARY" and r["stratum"][-1]]
        self.assertEqual(len(got),2);self.assertTrue(all(r["group_probability"]=="1" for r in got))
    def test_pool_counts(self):
        self.assertEqual(self.summary["synthetic_primary_pool_counts"],{"locked":50,"expanded_only":9,"nonkeyword":60})
    def test_diagnostic_separate(self):
        d=[r for r in self.sample if r["role"]=="DIAGNOSTIC"]
        self.assertEqual(len(d),5);self.assertTrue(all(r["key_weight"] is None and r["exact"] in self.dex for r in d))
    def test_unique_keys(self):
        self.assertEqual(len({r["exact"] for r in self.sample}),124)
        self.assertEqual(len({r["group"] for r in self.sample if r["role"]=="PRIMARY"}),119)
    def test_weights(self):
        total=0
        for r in self.sample:
            if r["role"]=="PRIMARY":
                self.assertEqual(Fraction(r["key_probability"]),Fraction(r["n"],r["N"]*r["M"]))
                self.assertEqual(Fraction(r["key_weight"])*Fraction(r["key_probability"]),1)
                total+=Fraction(r["group_weight"])
        self.assertEqual(total,7325)
    def test_reproducible(self):
        self.assertEqual(self.sample,c.select(self.s,self.dex,self.a,c.SYNTH_SEED,c.SYNTH_ID_KEY))
    def test_order_invariant(self):
        s,d=c.prepare(list(reversed(self.rows)),self.d,self.a)
        self.assertEqual(self.sample,c.select(s,d,self.a,c.SYNTH_SEED,c.SYNTH_ID_KEY))
    def test_distinct_seed(self):
        other=c.select(self.s,self.dex,self.a,b"x"*32,c.SYNTH_ID_KEY)
        self.assertNotEqual([r["exact"] for r in self.sample],[r["exact"] for r in other])
    def test_separate_id_key(self):
        with self.assertRaises(ValueError):c.select(self.s,self.dex,self.a,c.SYNTH_SEED,c.SYNTH_SEED)
    def test_reject_invalid_n(self):
        with self.assertRaises(ValueError):c.choose(["a"],2,c.SYNTH_SEED,b"context")
    def test_reject_duplicate_universe(self):
        with self.assertRaises(ValueError):c.choose(["a","a"],1,c.SYNTH_SEED,b"context")
    def test_certainty(self):
        self.assertEqual(c.choose(["b","a"],2,c.SYNTH_SEED,b"context"),["a","b"])
    def test_rejection_sampler_bounds(self):
        s=c.Stream(c.SYNTH_SEED,b"test");self.assertTrue(all(0<=s.below(7)<7 for _ in range(100)))
    def test_prior_count_gate(self):
        with self.assertRaises(ValueError):c.prepare(self.rows[:-1],self.d,self.a)
    def test_duplicate_locator_gate(self):
        with self.assertRaises(ValueError):c.prepare(self.rows+[self.rows[0]],self.d,self.a)
    def test_cross_group_exact_gate(self):
        bad=copy.copy(self.rows);bad[0]={**bad[0],"coarse":"new_group"};bad.append({**self.rows[0],"row":99999999})
        with self.assertRaises(ValueError):c.prepare(bad,self.d,self.a)
    def test_wrong_stratum_gate(self):
        bad=copy.copy(self.rows);bad[0]={**bad[0],"label":"impossible"}
        with self.assertRaises(ValueError):c.prepare(bad,self.d,self.a)
    def test_blinding(self):
        w=q.worksheets(self.sample)
        self.assertEqual(len(w),124);self.assertEqual(set(w[0]),set(q.FIELDS))
        self.assertTrue(all(all(not r[k] for k in q.FIELDS[1:]) for r in w))
        self.assertTrue(all(len(r["candidate_id"])==32 for r in w))
    def test_no_real_files(self):
        with patch.object(adapter,"audit",side_effect=AssertionError("Do not open real sources")):
            _,s=c.synthetic_run()
        self.assertEqual(s["real_source_files_read"],0);self.assertFalse(s["actual_sample_drawn"])
    def test_adapter_missing_root(self):
        with tempfile.TemporaryDirectory() as p:
            with self.assertRaises(ValueError):adapter.reconstitute(p)
    def test_adjudication_queue(self):
        a,b=q.synthetic_reviews(self.sample);metrics,queue=q.review_qa(self.sample,a,b)
        reasons={r["candidate_id"]:r["reason_codes"] for r in queue}
        for x,y in zip(a,b):
            i=x["candidate_id"]
            if x!=y or any(r["message_intent"]=="UNRESOLVED" or r["evidence_sufficiency"]=="INSUFFICIENT" for r in (x,y)):
                self.assertIn(i,reasons)
        self.assertEqual(sum(m["items_needing_adjudication"] for m in metrics.values()),len(queue))
        self.assertEqual(metrics["PRIMARY"]["relevance"]["paired_reviews"],119)
        self.assertEqual(metrics["DIAGNOSTIC"]["relevance"]["paired_reviews"],5)
    def test_invalid_insufficiency(self):
        a,b=q.synthetic_reviews(self.sample)
        a[0].update(mfs_relevance="MFS_RELEVANT",message_intent="SCAM_INDICATED",evidence_sufficiency="INSUFFICIENT")
        with self.assertRaises(ValueError):q.review_qa(self.sample,a,b)
    def test_missing_review(self):
        a,b=q.synthetic_reviews(self.sample)
        with self.assertRaises(ValueError):q.review_qa(self.sample,a[:-1],b)
    def test_duplicate_review(self):
        a,b=q.synthetic_reviews(self.sample)
        with self.assertRaises(ValueError):q.review_qa(self.sample,a+[a[0]],b)
    def test_unknown_review(self):
        a,b=q.synthetic_reviews(self.sample);a[0]["candidate_id"]="unknown"
        with self.assertRaises(ValueError):q.review_qa(self.sample,a,b)
    def test_same_review_object(self):
        a,b=q.synthetic_reviews(self.sample)
        with self.assertRaises(ValueError):q.review_qa(self.sample,a,a)
    def test_output_protection(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/".git").mkdir()
            with self.assertRaises(ValueError):c.checked_output(p/"out")
    def test_synthetic_summary_no_locators(self):
        r=q.run();self.assertEqual(r["human_decisions"],0);self.assertEqual(r["gold_labels"],0)
        self.assertNotIn("candidate_id",str(r))
if __name__=="__main__":unittest.main()
