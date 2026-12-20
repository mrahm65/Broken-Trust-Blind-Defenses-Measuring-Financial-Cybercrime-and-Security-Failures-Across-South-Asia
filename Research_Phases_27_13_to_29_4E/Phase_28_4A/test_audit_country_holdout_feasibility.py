import unittest
from audit_country_holdout_feasibility import feasibility

class Tests(unittest.TestCase):
    def test_cross_country_coarse_exclusion(self):
        roles={"A":{"x":{"normal"}},"B":{"y":{"fraud"}}}
        fam={"A":{"t":{"x"}},"B":{"t":{"y"}}}
        a=feasibility(roles,fam,{"A":"X","B":"Y"},["normal","fraud"])
        self.assertEqual(a["cross_country_coarse_groups"],1)
        self.assertEqual(a["exclusive_attrition_exact_groups"]["single_role_cross_country_coarse_group"],2)
        self.assertEqual(sum(v["eligible_exact_groups"] for v in a["country_exclusive_pool_by_archive_country"].values()),0)
    def test_mixed_exclusion_precedes_cross_country(self):
        roles={"A":{"x":{"normal","fraud"}},"B":{"y":{"normal"}}}
        fam={"A":{"t":{"x"}},"B":{"t":{"y"}}}
        a=feasibility(roles,fam,{"A":"X","B":"Y"},["normal","fraud"])
        self.assertEqual(a["exclusive_attrition_exact_groups"]["multiple_reported_roles"],1)
        self.assertEqual(a["exclusive_attrition_exact_groups"]["single_role_cross_country_coarse_group"],1)
    def test_country_exclusive_coarse_mixed_roles(self):
        roles={"A":{"x":{"normal"},"y":{"fraud"}},"B":{"z":{"normal"}}}
        fam={"A":{"t":{"x","y"}},"B":{"u":{"z"}}}
        a=feasibility(roles,fam,{"A":"X","B":"Y"},["normal","fraud"])
        x=a["country_exclusive_pool_by_archive_country"]["X"]
        self.assertEqual(x["eligible_exact_groups"],2)
        self.assertEqual(x["eligible_coarse_groups"],1)
        self.assertEqual(x["mixed_reported_role_coarse_groups"],1)
        self.assertEqual(x["coarse_group_support_by_reported_role_nonexclusive"],{"normal":1,"fraud":1})
        self.assertTrue(all(f["coarse_key_crossings"]==0 for f in a["hypothetical_country_holdouts"]))
    def test_same_country_exact_dedup(self):
        roles={"A":{"x":{"normal"}},"B":{"x":{"normal"}}}
        fam={"A":{"t":{"x"}},"B":{"t":{"x"}}}
        a=feasibility(roles,fam,{"A":"X","B":"X"},["normal"])
        self.assertEqual(a["all_exact_groups"],1)
        self.assertEqual(a["country_exclusive_pool_by_archive_country"]["X"]["eligible_exact_groups"],1)
    def test_cross_country_exact_dedup(self):
        roles={"A":{"x":{"normal"}},"B":{"x":{"normal"}}}
        fam={"A":{"t":{"x"}},"B":{"t":{"x"}}}
        a=feasibility(roles,fam,{"A":"X","B":"Y"},["normal"])
        self.assertEqual(a["all_exact_groups"],1)
        self.assertEqual(a["exclusive_attrition_exact_groups"]["single_role_cross_country_coarse_group"],1)
    def test_inconsistent_coarse_fails(self):
        with self.assertRaises(ValueError):
            feasibility({"A":{"x":{"normal"}},"B":{"x":{"normal"}}},{"A":{"t":{"x"}},"B":{"u":{"x"}}},{"A":"X","B":"Y"},["normal"])
    def test_missing_coarse_fails(self):
        with self.assertRaises(ValueError):
            feasibility({"A":{"x":{"normal"}}},{"A":{}},{"A":"X"},["normal"])
    def test_no_raw_key_export(self):
        a=feasibility({"A":{"PRIVATE_FIXTURE_KEY":{"normal"}}},{"A":{"PRIVATE_COARSE":{"PRIVATE_FIXTURE_KEY"}}},{"A":"X"},["normal"])
        self.assertNotIn("PRIVATE_",str(a))
if __name__=="__main__":
    unittest.main()
