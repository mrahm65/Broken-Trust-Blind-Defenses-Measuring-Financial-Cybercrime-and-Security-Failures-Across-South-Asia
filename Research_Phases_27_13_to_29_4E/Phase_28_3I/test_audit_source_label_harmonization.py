import unittest
from audit_source_label_harmonization import (NORMAL, PROMO, SPAM, FRAUD, MIXED, mapped_sets,
     bucket_relation, normal_vs_explicit_candidate, compare_groups, global_role_summary)

class Tests(unittest.TestCase):
    def test_numeric_not_gold(self):
        self.assertEqual(mapped_sets("IN01", {"dummy": {"1"}})["dummy"], {MIXED})
    def test_spam_not_fraud(self):
        self.assertEqual(mapped_sets("IN02", {"dummy":{"spam"}})["dummy"], {SPAM})
    def test_unknown_fails(self):
        with self.assertRaises(KeyError):
            mapped_sets("IN03", {"dummy":{"unknown"}})
    def test_role_relation(self):
        self.assertEqual(bucket_relation({NORMAL}, {NORMAL}), "equal_role_sets")
        self.assertEqual(bucket_relation({NORMAL}, {SPAM}), "disjoint_role_sets")
        self.assertEqual(bucket_relation({NORMAL, PROMO}, {NORMAL}), "intersecting_unequal_role_sets")
    def test_direct_contrast(self):
        self.assertTrue(normal_vs_explicit_candidate({NORMAL}, {FRAUD}))
        self.assertFalse(normal_vs_explicit_candidate({NORMAL}, {SPAM}))
        self.assertFalse(normal_vs_explicit_candidate({NORMAL}, {MIXED}))
    def test_native_mismatch_equal_role(self):
        n={"BD_FSD":{"dummy":{"ham"}}, "PK01":{"dummy":{"normal"}}}
        r={s:mapped_sets(s,v) for s,v in n.items()}
        a=compare_groups(n,r)[0]
        self.assertEqual(a["literal_label_set_mismatch"], 1)
        self.assertEqual(a["literal_mismatch_equal_role_sets"], 1)
        self.assertNotIn("dummy", str(a))
    def test_global_multirole(self):
        r={"A":{"dummy1":{NORMAL},"dummy2":{SPAM}},"B":{"dummy1":{FRAUD},"dummy3":{PROMO}}}
        a=global_role_summary(r)
        self.assertEqual(a["exact_groups"],3)
        self.assertEqual(a["multiple_reported_role_groups"],1)
        self.assertEqual(a["groups_containing_reported_normal_and_explicit_candidate"],1)
        self.assertNotIn("dummy",str(a))
    def test_within_source(self):
        a=global_role_summary({"A":{"dummy":{NORMAL,FRAUD}}})
        self.assertEqual(a["multiple_reported_role_groups_with_within_source_multiplicity"],1)
        self.assertEqual(a["multiple_reported_role_groups_seen_in_multiple_sources"],0)

if __name__ == "__main__":
    unittest.main()
