import hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from stage_mfs_candidates import normalize,family,audit
from audit_candidate_sensitivity import summarize
from audit_template_group_sensitivity import dominant_group,profile_dominant
from plan_group_aware_annotation import allocation,construct,group_stratum,eligible_rows,run

def row(i,text,label="ham",dataset="BTTC",locked=False,expanded=False,channel="sms"):
    s=normalize(text)
    return {"row":i,"dataset":dataset,"label":label,"exact":s,"coarse":family(s),
            "locked":locked,"expanded":expanded or locked,"meta":{"source":channel}}

def rows():
    return [row(1,"diagnostic 11"),row(2,"diagnostic 22"),row(3,"diagnostic 33"),
            row(4,"brand 12","spam",locked=True),row(5,"brand 13","spam",locked=True),
            row(6,"brand 14","ham",expanded=True),row(7,"unlocked 12","promo",expanded=True),
            row(8,"other text","ham"),row(9,"another document","ham"),
            row(10,"rare candidate","scam","FSD",locked=True),row(11,"rare second","scam","FSD",locked=True)]

def fixture(p):
    raw=b"text,label\nnotice 12,ham\nnotice 13,ham\nnagad other,ham\nordinary,ham\n"
    zp=p/"sample.zip"
    with zipfile.ZipFile(zp,"w") as z:z.writestr("sample.csv",raw)
    spec={"archive":zp.name,"sha256":hashlib.sha256(zp.read_bytes()).hexdigest(),
          "member":"sample.csv","publisher":"https://example.invalid","labels":{"ham":4},
          "brands":{"ham":1},"exact_groups":4,"metadata":[]}
    cat={"BTTC":spec};sha={"BTTC":hashlib.sha256(raw).hexdigest()}
    _,rec=audit(p,"BTTC",spec);it,s,_,_=summarize(rec)
    dg,rr=dominant_group(it,"BTTC","ham")
    frame=(4,4,3,1,1,1,1,1,1)
    j={"observed_frame_counts":frame,"dominant_reference_gate":dg,
       "analysis":{"dominant_group":profile_dominant(rr)}}
    prior=p/"j.json";prior.write_text(json.dumps(j))
    return cat,sha,frame,prior,hashlib.sha256(prior.read_bytes()).hexdigest()

class Tests(unittest.TestCase):
    def test_conservation(self):
        rr=rows();r=construct(rr,rr[0]["coarse"])
        self.assertEqual(r["full_frame_rows"],11)
        self.assertEqual(r["probability_pilot_frame"]["all_rows"],8)
        self.assertEqual(r["probability_pilot_frame"]["groups"]+1,r["full_frame_reference_groups"])
    def test_diagnostic_separate(self):
        rr=rows();r=construct(rr,rr[0]["coarse"])
        self.assertEqual(r["dominant_diagnostic"]["planned_exact_keys"],3)
        self.assertTrue(r["dominant_diagnostic"]["excluded_from_probability_pilot"])
    def test_census_rare(self):
        rr=rows();r=construct(rr,rr[0]["coarse"])
        rare=[x for x in r["stratum_allocation"] if x["fsd_scam_candidate_certainty"]]
        self.assertEqual(sum(x["planned_groups"] for x in rare),2)
        self.assertTrue(all(x["future_group_inclusion_probability"]==1 for x in rare))
    def test_mixed_stratum(self):
        rr=rows()[3:6];k=group_stratum(rr)
        self.assertEqual(k,("locked","BTTC","MIXED","sms",False))
        self.assertEqual(len(eligible_rows(rr,k)),2)
    def test_co_residence(self):
        rr=rows();r=construct(rr,rr[0]["coarse"])
        self.assertEqual(r["co_residence_counts"]["expanded_only_rows_in_locked_groups"],1)
    def test_allocation_is_capped(self):
        a=("locked","A","ham","sms",False);b=("locked","A","spam","sms",True)
        self.assertEqual(allocation({a:3,b:2},50),{a:3,b:2})
    def test_allocation_coverage_blocked(self):
        a=("locked","A","ham","sms",False);b=("locked","A","spam","sms",True)
        self.assertIsNone(allocation({a:3,b:2},2))
    def test_allocation_nonempty_and_deterministic(self):
        a=("locked","A","ham","sms",False);b=("locked","A","spam","sms",False)
        x=allocation({a:100,b:4},10)
        self.assertEqual(x,allocation({b:4,a:100},10))
        self.assertEqual(sum(x.values()),10)
        self.assertGreaterEqual(x[b],1)
    def test_unused_budget_not_transferred(self):
        rr=rows();r=construct(rr,rr[0]["coarse"])
        self.assertEqual(sum(x["unused_budget"] for x in r["pool_summary"]),120-r["planned_primary_groups"])
    def test_no_message_export(self):
        rr=rows();s=json.dumps(construct(rr,rr[0]["coarse"]))
        self.assertNotIn("diagnostic 11",s);self.assertNotIn("rare candidate",s)
        self.assertNotIn("brand 12",s)
        self.assertFalse(json.loads(s)["sample_drawn"])
    def test_dominant_must_not_be_candidate(self):
        rr=rows()
        with self.assertRaises(ValueError):construct(rr,rr[3]["coarse"])
    def test_duplicate_integrity(self):
        rr=rows();r=dict(rr[3]);r["coarse"]="DIFFERENT";rr.append(r)
        with self.assertRaises(ValueError):construct(rr,rr[0]["coarse"])
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha,frame,prior,psha=fixture(p)
            r=run(p,p/"out",prior,cat,sha,frame,("BTTC","ham",2),psha)
            self.assertEqual(r["status"],"AGGREGATE_SAMPLING_PLAN_COMPLETE")
            self.assertEqual([x.name for x in (p/"out").iterdir()],["Phase_27_13K_Aggregate.json"])
    def test_prior_hash_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha,frame,prior,psha=fixture(p)
            r=run(p,p/"out",prior,cat,sha,frame,("BTTC","ham",2),"0"*64)
            self.assertEqual(r["status"],"INPUT_GATE_BLOCKED")
    def test_canonical_hash_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha,frame,prior,psha=fixture(p)
            r=run(p,p/"out",prior,cat,{"BTTC":"0"*64},frame,("BTTC","ham",2),psha)
            self.assertEqual(r["status"],"INPUT_GATE_BLOCKED")
    def test_frame_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha,frame,prior,psha=fixture(p)
            r=run(p,p/"out",prior,cat,sha,(0,)*9,("BTTC","ham",2),psha)
            self.assertEqual(r["status"],"FRAME_GATE_BLOCKED")
    def test_output_protected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/".git").mkdir()
            with self.assertRaises(ValueError):run(p,p/"out",p/"j.json")
if __name__=="__main__":unittest.main()
