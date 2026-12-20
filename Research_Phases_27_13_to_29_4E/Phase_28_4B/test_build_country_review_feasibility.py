import copy
import unittest
from build_country_review_feasibility import (
    COUNTRIES, ROLES, NORMAL, FRAUD, add_support, make_plan, validate_support)

def fixture():
    def support(mixed=0):
        return {"eligible_exact_groups": 60, "eligible_coarse_groups": 60-mixed,
                "reported_role_exact_group_counts": dict(zip(ROLES,[30,0,0,30,0])),
                "coarse_group_support_by_reported_role_nonexclusive": dict(zip(ROLES,[30,0,0,30,0])),
                "mixed_reported_role_coarse_groups":mixed}
    pools={c:support(i) for i,c in enumerate(COUNTRIES)}
    total=add_support(list(pools.values()))
    return dict(phase="D8.2D.28.4B",status="COUNTRY_HOLDOUT_SUPPORT_FEASIBILITY_COMPLETE",
                previous_aggregates_reconciled=True,all_exact_groups=185,
                all_coarse_groups=total["eligible_coarse_groups"]+4,
                cross_country_coarse_groups=2,all_exact_groups_in_cross_country_coarse_groups=3,
                exclusive_attrition_exact_groups=dict(multiple_reported_roles=3,
                  single_role_cross_country_coarse_group=2,single_role_country_exclusive_coarse_group=180),
                country_exclusive_pool_by_archive_country=pools,
                hypothetical_country_holdouts=[dict(held_out_archive_country=c,hypothetical_test=pools[c],
                    hypothetical_development=add_support([pools[x] for x in COUNTRIES if x!=c]),
                    exact_key_crossings=0,coarse_key_crossings=0) for c in COUNTRIES],
                samples_drawn=False,split_assignments_exported=False,model_training=False,
                release_authorized=False,independent_gold_labels=0,metrics=0)


class Tests(unittest.TestCase):
    def test_quota_and_lower_bound(self):
        result=make_plan(fixture())
        self.assertEqual(result["common_reported_roles"],[NORMAL,FRAUD])
        self.assertEqual(result["proposed_primary_group_budget"],120)
        self.assertEqual(result["proposed_independent_rating_workload"],240)
        self.assertEqual([s["pure_retained_coarse_support_lower_bound"] for s in result["pilot_strata"]],[30,30,29,29,28,28])
        self.assertTrue(result["all_quotas_supported_by_lower_bounds"])
    def test_no_activity(self):
        result=make_plan(fixture())
        self.assertFalse(result["pilot_approved"])
        self.assertFalse(result["samples_drawn"])
        self.assertFalse(result["reviewer_packets_created"])
    def test_invalid_role_total(self):
        p=fixture()["country_exclusive_pool_by_archive_country"]["Bangladesh"]
        p["reported_role_exact_group_counts"][NORMAL]+=1
        with self.assertRaises(ValueError): validate_support(p)
    def test_invalid_coarse_support(self):
        p=fixture()["country_exclusive_pool_by_archive_country"]["Bangladesh"]
        p["coarse_group_support_by_reported_role_nonexclusive"][FRAUD]=31
        with self.assertRaises(ValueError): validate_support(p)
    def test_invalid_mixed_support(self):
        p=fixture()["country_exclusive_pool_by_archive_country"]["Bangladesh"]
        p["mixed_reported_role_coarse_groups"]=2
        with self.assertRaises(ValueError): validate_support(p)
    def test_corrupted_fold(self):
        report=fixture()
        report["hypothetical_country_holdouts"][0]["hypothetical_development"]["eligible_exact_groups"]+=1
        with self.assertRaises(ValueError): make_plan(report)
    def test_crossing(self):
        report=fixture()
        report["hypothetical_country_holdouts"][0]["exact_key_crossings"]=1
        with self.assertRaises(ValueError): make_plan(report)
    def test_attrition(self):
        report=fixture()
        report["all_exact_groups"]+=1
        with self.assertRaises(ValueError): make_plan(report)
    def test_activity_gate(self):
        report=fixture()
        report["samples_drawn"]=True
        with self.assertRaises(ValueError): make_plan(report)
    def test_insufficient_bound_does_not_claim_feasible(self):
        report=fixture()
        pool=report["country_exclusive_pool_by_archive_country"]["Bangladesh"]
        pool["mixed_reported_role_coarse_groups"]=15
        pool["eligible_coarse_groups"]=45
        for f in report["hypothetical_country_holdouts"]:
            f["hypothetical_development"]=add_support([report["country_exclusive_pool_by_archive_country"][c]
                 for c in COUNTRIES if c!=f["held_out_archive_country"]])
        result=make_plan(report)
        self.assertFalse(result["all_quotas_supported_by_lower_bounds"])
    def test_count_bool_rejected(self):
        p=fixture()["country_exclusive_pool_by_archive_country"]["Bangladesh"]
        p["mixed_reported_role_coarse_groups"]=False
        with self.assertRaises(ValueError): validate_support(p)

if __name__ == "__main__":
    unittest.main()
