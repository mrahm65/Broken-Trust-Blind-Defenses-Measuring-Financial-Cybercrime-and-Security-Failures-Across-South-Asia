import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from stage_mfs_candidates import normalize, family
from audit_template_group_sensitivity import (MODES, key_for, characterize, profile_dominant,
    dominant_group, partition_simulation, run, analyze)

def row(i,text,label="ham",dataset="BTTC",locked=False,expanded=False):
    s=normalize(text)
    return {"row":i,"dataset":dataset,"label":label,"exact":s,"coarse":family(s),
            "locked":locked,"expanded":expanded or locked,"meta":{"source":"sms"}}

def example():
    return [row(1,"notice 12 https://example.invalid/1"),row(2,"notice 13 https://example.invalid/2"),
            row(3,"notice 123 https://example.invalid/2"),row(4,"notice 12 https://example.invalid/1"),
            row(5,"notice 14 https://example.invalid/3","spam"),row(6,"notice 15 https://example.invalid/4","ham","FSD"),
            row(7,"other 22"),row(8,"ordinary")]

class Tests(unittest.TestCase):
    def test_reference_locked(self):
        rr=example()
        self.assertEqual(characterize(rr,"reference")["groups"],3)
        self.assertEqual(key_for(rr[0],"reference"),key_for(rr[2],"reference"))
    def test_typed_literal_placeholder_not_collapsed(self):
        # Literal uppercase cannot arise from normalized alphabetic input,
        # but direct typed representation must still avoid a collision.
        from audit_template_group_sensitivity import token_key
        self.assertNotEqual(token_key("NUMTOKEN","typed_both"),token_key("12","typed_both"))
    def test_mask_factor_sensitivity(self):
        rr=example()[:3]
        self.assertEqual(characterize(rr,"typed_both")["groups"],1)
        self.assertEqual(characterize(rr,"preserve_urls")["groups"],2)
        self.assertEqual(characterize(rr,"preserve_numbers")["groups"],3)
        self.assertEqual(characterize(rr,"preserve_digit_lengths")["groups"],2)
    def test_cross_source_group_profile(self):
        info,rr=dominant_group(example(),"BTTC","ham")
        self.assertEqual(info["maximum_reference_key_stratum_rows"],4)
        self.assertEqual(len(rr),6)
        d=profile_dominant(rr)
        self.assertEqual(d["exact_keys"],5)
        self.assertEqual(d["masking_token_presence"]["rows_with_both"],6)
        self.assertEqual(d["grouping_sensitivity"][0]["groups_shared_across_sources"],1)
        self.assertEqual(d["grouping_sensitivity"][0]["groups_with_within_source_label_mixing"],1)
    def test_pair_accounting(self):
        rr=example()[:6]
        old=characterize(rr,"reference")
        exact=characterize(rr,"exact")
        self.assertEqual(old["reference_within_group_row_pairs"],15)
        self.assertEqual(exact["exact_duplicate_row_pairs"],1)
        self.assertEqual(exact["reference_pairs_separated"],14)
        self.assertEqual(exact["variant_pairs_between_distinct_exact_keys"],0)
    def test_all_alternatives_refine_reference(self):
        rr=example()
        for mode in MODES:
            for a in rr:
                for b in rr:
                    if key_for(a,mode)==key_for(b,mode):
                        self.assertEqual(a["coarse"],b["coarse"])
            self.assertGreaterEqual(characterize(rr,mode)["groups"],3)
    def test_exact_never_crosses(self):
        for mode in MODES:
            a=partition_simulation(example(),mode)
            self.assertEqual(a["exact_groups_crossing"],0)
            self.assertEqual(a["variant_groups_crossing"],0)
            self.assertEqual(sum(a["partition_rows"].values()),8)
        self.assertEqual(partition_simulation(example(),"reference")["reference_groups_crossing"],0)
    def test_empty_view(self):
        self.assertEqual(characterize([],"exact")["groups"],0)
        self.assertIsNone(characterize([],"reference")["largest_group_pct"])
    def test_tied_maximum(self):
        i,rr=dominant_group([row(1,"one"),row(2,"two")],"BTTC","ham")
        self.assertEqual(i["tied_maxima"],2)
        self.assertEqual(rr,[])
    def test_no_content_output(self):
        rr=[row(1,"PRIVATE CANARY 11"),row(2,"PRIVATE CANARY 22")]
        j=json.dumps(analyze(rr,rr)).lower()
        self.assertNotIn("private canary",j)
        self.assertNotIn("numtoken",j)
    def test_deterministic_aggregate(self):
        rr=example()
        self.assertEqual(analyze(rr,rr[:6]),analyze(rr,rr[:6]))
    def fixture(self,p):
        raw=b"text,label\nnotice 12,ham\nnotice 13,ham\nnagad other,ham\n"
        zp=p/"sample.zip"
        with zipfile.ZipFile(zp,"w") as z:z.writestr("sample.csv",raw)
        spec={"archive":zp.name,"sha256":hashlib.sha256(zp.read_bytes()).hexdigest(),
              "member":"sample.csv","publisher":"https://example.invalid","labels":{"ham":3},
              "brands":{"ham":1},"exact_groups":3,"metadata":[]}
        return {"BTTC":spec},{"BTTC":hashlib.sha256(raw).hexdigest()}
    def test_pipeline_gates_and_single_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha=self.fixture(p)
            r=run(p,p/"out",cat,(3,3,2,1,1,1,1,1,1),sha,("BTTC","ham",2))
            self.assertEqual(r["status"],"AGGREGATE_TEMPLATE_SENSITIVITY_COMPLETE")
            self.assertEqual(len(r["analysis"]["full_and_candidate_sensitivity"]),18)
            self.assertEqual([x.name for x in (p/"out").iterdir()],["Phase_27_13J_Aggregate.json"])
    def test_canonical_digest_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha=self.fixture(p)
            r=run(p,p/"out",cat,(3,3,2,1,1,1,1,1,1),{"BTTC":"0"*64},("BTTC","ham",2))
            self.assertEqual(r["status"],"INPUT_GATE_BLOCKED")
            self.assertNotIn("analysis",r)
    def test_archive_digest_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha=self.fixture(p);cat["BTTC"]["sha256"]="0"*64
            self.assertEqual(run(p,p/"out",cat,expected_csv=sha)["status"],"INPUT_GATE_BLOCKED")
    def test_frame_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha=self.fixture(p)
            self.assertEqual(run(p,p/"out",cat,expected_csv=sha)["status"],"PRIOR_FRAME_MISMATCH")
    def test_dominant_count_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);cat,sha=self.fixture(p)
            r=run(p,p/"out",cat,(3,3,2,1,1,1,1,1,1),sha,("BTTC","ham",999))
            self.assertEqual(r["status"],"DOMINANT_GROUP_GATE_BLOCKED")
            self.assertNotIn("analysis",r)
    def test_output_protection(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);(p/".git").mkdir()
            with self.assertRaises(ValueError):run(p,p/"out")
            with self.assertRaises(ValueError):run(p,p)
if __name__=="__main__":unittest.main()
