import unittest
from reconcile_global_overlap import reconcile_key_sets, validate_expected


class Tests(unittest.TestCase):
    def test_empty(self):
        a = reconcile_key_sets({"A": set(), "B": set()})
        self.assertEqual(a["distinct_keys"], 0)
        self.assertEqual(a["nonzero_triple_intersections"], [])

    def test_triple(self):
        a = reconcile_key_sets({"A": {"dummy1", "dummy2"}, "B": {"dummy1", "dummy3"}, "C": {"dummy1", "dummy4"}})
        self.assertEqual(a["distinct_keys"], 4)
        self.assertEqual(a["sum_per_source_keys"], 6)
        self.assertEqual(a["source_multiplicity_counts"], {"1": 3, "2": 0, "3": 1})
        self.assertEqual(a["nonzero_triple_intersections"], [{"sources": ["A", "B", "C"], "shared_groups": 1}])
        self.assertNotIn("dummy", str(a))

    def test_disjoint(self):
        a = reconcile_key_sets({"A": {"dummy1"}, "B": {"dummy2"}, "C": {"dummy3"}})
        self.assertEqual(a["distinct_keys"], 3)
        self.assertEqual(a["nonzero_triple_intersections"], [])

    def test_pair(self):
        a = reconcile_key_sets({"A": {"dummy1"}, "B": {"dummy1"}, "C": {"dummy2"}})
        self.assertEqual(a["source_multiplicity_counts"], {"1": 1, "2": 1, "3": 0})

    def test_profile_gate(self):
        with self.assertRaises(ValueError):
            validate_expected({"A": {"rows": 2}}, [], {"source_profiles": [{"source": "A", "rows": 1}], "pairwise_overlap": []})

    def test_matching_profile(self):
        validate_expected({"A": {"rows": 2}}, [], {"source_profiles": [{"source": "A", "rows": 2}], "pairwise_overlap": []})

    def test_pair_gate(self):
        with self.assertRaises(ValueError):
            validate_expected({"A": {"rows": 2}}, [], {"source_profiles": [{"source": "A", "rows": 2}], "pairwise_overlap": [{}]})


if __name__ == "__main__":
    unittest.main()
