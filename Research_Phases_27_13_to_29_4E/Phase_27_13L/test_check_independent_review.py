import tempfile,unittest
from pathlib import Path
from check_independent_review import run,agreement
class Test(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.p=Path(self.tmp.name)
        self.i,self.j="a"*32,"b"*32
        self.ids=self.p/"ids.csv";self.ids.write_text("candidate_id\n"+self.i+"\n"+self.j+"\n")
        self.a=self.p/"a.csv";self.b=self.p/"b.csv"
        self.header="candidate_id,mfs_relevance,message_intent\n"
        self.good=self.header+self.i+",MFS_RELEVANT,SCAM_INDICATED\n"+self.j+",NOT_MFS,OUT_OF_SCOPE\n"
        self.a.write_text(self.good);self.b.write_text(self.good)
    def tearDown(self):self.tmp.cleanup()
    def test_identical_decisions(self):
        r=run(self.ids,self.a,self.b);self.assertEqual(r["mfs_relevance_agreement"]["cohens_kappa"],1.0)
        self.assertEqual(r["pairs_needing_adjudication"],0)
        self.assertEqual(r["candidate_gold_labels_created"],0)
    def test_disagree(self):
        self.b.write_text(self.good.replace("SCAM_INDICATED","UNRESOLVED"))
        r=run(self.ids,self.a,self.b);self.assertEqual(r["pairs_needing_adjudication"],1)
        self.assertEqual(r["intent_agreement_both_MFS_relevant"]["disagreements"],1)
    def test_incomplete(self):
        self.b.write_text(self.header+self.i+",MFS_RELEVANT,SCAM_INDICATED\n")
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_same_file(self):
        with self.assertRaises(ValueError):run(self.ids,self.a,self.a)
    def test_bad_category(self):
        self.b.write_text(self.good.replace("SCAM_INDICATED","UNKNOWN_LABEL"))
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_inconsistent(self):
        self.b.write_text(self.good.replace("NOT_MFS,OUT_OF_SCOPE","NOT_MFS,SCAM_INDICATED"))
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_duplicate(self):
        self.b.write_text(self.good+self.i+",MFS_RELEVANT,SCAM_INDICATED\n")
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_unexpected_column(self):
        self.b.write_text(self.good.replace("message_intent","message_intent,source_label"))
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_empty_ids(self):
        self.ids.write_text("candidate_id\n")
        with self.assertRaises(ValueError):run(self.ids,self.a,self.b)
    def test_undefined_kappa(self):
        self.assertIsNone(agreement(["x"],["x"])["cohens_kappa"])
if __name__=="__main__":unittest.main()
