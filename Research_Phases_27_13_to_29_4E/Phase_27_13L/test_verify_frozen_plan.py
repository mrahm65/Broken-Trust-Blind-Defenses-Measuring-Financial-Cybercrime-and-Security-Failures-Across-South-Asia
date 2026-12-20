import copy,csv,json,tempfile,unittest
from pathlib import Path
from verify_frozen_plan import verify,verify_files,FIELDS

HERE=Path(__file__).resolve().parent
PRIOR=HERE/"Phase_27_13K_Input_Aggregate.json"
TABLE=HERE/"Phase_27_13L_Frozen_Stratum_Allocation.csv"
class FreezeTests(unittest.TestCase):
    def setUp(self):self.r=json.loads(PRIOR.read_bytes())
    def fail_if_changed(self,fn):
        fn(self.r)
        with self.assertRaises(ValueError):verify(self.r)
    def test_actual_aggregate_and_table(self):
        r=verify_files(PRIOR,TABLE);self.assertEqual(r["strata"],19)
        self.assertEqual(r["primary_planned_groups"],119)
        self.assertEqual(r["overall_weight_diagnostics"]["sum_planned_group_weights"],7325)
    def test_inclusion_tamper(self):
        self.fail_if_changed(lambda r:r["plan"]["stratum_allocation"][0].update(future_group_inclusion_probability=.99))
    def test_weight_tamper(self):
        self.fail_if_changed(lambda r:r["plan"]["stratum_allocation"][0].update(future_group_design_weight=5))
    def test_duplicate_stratum(self):
        self.fail_if_changed(lambda r:r["plan"]["stratum_allocation"].__setitem__(1,copy.deepcopy(r["plan"]["stratum_allocation"][0])))
    def test_rare_census(self):
        self.fail_if_changed(lambda r:r["plan"]["stratum_allocation"][6].update(planned_groups=1,
            future_group_inclusion_probability=.5,future_group_design_weight=2))
    def test_category_mixing(self):
        self.fail_if_changed(lambda r:r["plan"]["stratum_allocation"][0].update(locked_rows=14,nonkeyword_rows=1))
    def test_group_budget_redistribution(self):
        def alter(r):
            x=r["plan"]["stratum_allocation"][0];x.update(planned_groups=4,future_group_inclusion_probability=4/15,future_group_design_weight=15/4)
            x=r["plan"]["stratum_allocation"][2];x.update(planned_groups=21,future_group_inclusion_probability=21/219,future_group_design_weight=219/21)
        self.fail_if_changed(alter)
    def test_pool_summary_tamper(self):
        self.fail_if_changed(lambda r:r["plan"]["pool_summary"][0].update(all_rows=442))
    def test_sample_draw_rejected(self):
        self.fail_if_changed(lambda r:r["plan"].update(sample_drawn=True))
    def test_release_rejected(self):
        self.fail_if_changed(lambda r:r.update(release_authorized=True))
    def test_diagnostic_rejected(self):
        self.fail_if_changed(lambda r:r["plan"]["dominant_diagnostic"].update(excluded_from_probability_pilot=False))
    def test_hash_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            q=Path(tmp)/"prior.json";q.write_bytes(PRIOR.read_bytes()+b" ")
            with self.assertRaises(ValueError):verify_files(q,TABLE)
    def test_table_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            q=Path(tmp)/"table.csv";q.write_text(TABLE.read_text().replace("10.95","10.96"))
            with self.assertRaises(ValueError):verify_files(PRIOR,q)
    def test_singleton_warning_and_workload(self):
        _,s=verify(self.r);self.assertEqual(s["overall_weight_diagnostics"]["singleton_noncertainty_strata"],2)
        self.assertEqual(s["overall_weight_diagnostics"]["certainty_groups"],14)
        self.assertEqual(s["planned_initial_reviews_at_two_reviewers"],248)
if __name__=="__main__":unittest.main()
