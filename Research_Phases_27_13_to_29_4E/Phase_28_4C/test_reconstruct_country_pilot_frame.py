import copy
import unittest
from reconstruct_country_pilot_frame import frame_counts, COUNTRIES, PILOT_ROLES, NORMAL, FRAUD

PROMO="REPORTED_PROMOTION"
ROLES=(NORMAL,FRAUD,PROMO)

def fixture():
    roles={}; families={}; countries={}; bounds=[]
    for c in COUNTRIES:
        sid="source_"+c
        countries[sid]=c; roles[sid]={}; families[sid]={}
        for r in PILOT_ROLES:
            for i in range(25):
                key=f"private_key_{c}_{r}_{i}"
                fam=(("LITERAL",f"private_family_{c}_{r}_{i}"),)
                roles[sid][key]={r};families[sid][fam]={key}
            bounds.append({"archive_country":c,"reported_role":r,
                           "pure_retained_coarse_support_lower_bound":20,
                           "pure_retained_coarse_support_upper_bound":25,
                           "proposed_group_quota":20})
    return roles,families,countries,bounds,ROLES

def add(roles,fams,sid,key,fam,labs):
    roles[sid][key]=set(labs); fams[sid].setdefault(fam,set()).add(key)

class Tests(unittest.TestCase):
    def test_six_strata(self):
        r=frame_counts(*fixture())
        self.assertEqual(len(r["primary_strata"]),6)
        self.assertEqual(sum(s["proposed_quota"] for s in r["primary_strata"]),120)
        self.assertTrue(all(s["pure_retained_coarse_groups"]==25 for s in r["primary_strata"]))
        self.assertTrue(all(s["group_selection_probability_if_approved"]=="20/25" for s in r["primary_strata"]))
    def test_order_invariant(self):
        a=fixture()
        rev=tuple(dict(reversed(list(x.items()))) if isinstance(x,dict) else x for x in a)
        self.assertEqual(frame_counts(*a),frame_counts(*rev))
    def test_cross_before_role_exclusion(self):
        a=fixture();roles,fams,*_=a
        fam=next(iter(fams["source_Bangladesh"]))
        add(roles,fams,"source_India","ambiguous_other_country",fam,{NORMAL,FRAUD})
        r=frame_counts(*a)
        self.assertEqual(r["cross_country_coarse_groups"],1)
        self.assertEqual(r["exclusive_attrition_exact_groups"]["multiple_reported_roles"],1)
        self.assertEqual(r["exclusive_attrition_exact_groups"]["single_role_cross_country_coarse_group"],1)
        self.assertEqual(r["primary_strata"][0]["pure_retained_coarse_groups"],24)
    def test_retained_mixed_family_excluded(self):
        a=fixture();roles,fams,*_=a
        fam=next(iter(fams["source_Bangladesh"]))
        add(roles,fams,"source_Bangladesh","other_role",fam,{FRAUD})
        r=frame_counts(*a)
        self.assertEqual(r["mixed_retained_coarse_groups_by_country"]["Bangladesh"],1)
        self.assertEqual(r["primary_strata"][0]["pure_retained_coarse_groups"],24)
        self.assertEqual(r["primary_strata"][1]["pure_retained_coarse_groups"],25)
    def test_excluded_multirole_member_not_retained(self):
        a=fixture();roles,fams,*_=a
        fam=next(iter(fams["source_Bangladesh"]))
        add(roles,fams,"source_Bangladesh","ambiguous_same_country",fam,{NORMAL,FRAUD})
        r=frame_counts(*a)
        self.assertEqual(r["primary_strata"][0]["pure_retained_coarse_groups"],25)
        self.assertEqual(r["primary_strata"][0]["retained_exact_members_in_pure_groups"],25)
    def test_missing_membership(self):
        a=fixture()
        a[1]["source_Bangladesh"].pop(next(iter(a[1]["source_Bangladesh"])))
        with self.assertRaises(ValueError):frame_counts(*a)
    def test_duplicated_membership(self):
        a=fixture();key=next(iter(a[0]["source_Bangladesh"]))
        a[1]["source_Bangladesh"][(("LITERAL","new"),)]={key}
        with self.assertRaises(ValueError):frame_counts(*a)
    def test_bounds_mismatch(self):
        a=fixture();a[3][0]["pure_retained_coarse_support_upper_bound"]=24
        with self.assertRaises(ValueError):frame_counts(*a)
    def test_unknown_role(self):
        a=fixture();key=next(iter(a[0]["source_Bangladesh"]))
        a[0]["source_Bangladesh"][key]={"unknown"}
        with self.assertRaises(ValueError):frame_counts(*a)
    def test_digest_changes_with_frame_content(self):
        a=fixture();result=frame_counts(*a);b=copy.deepcopy(a)
        fam=next(iter(b[1]["source_Bangladesh"]))
        key=next(iter(b[1]["source_Bangladesh"][fam]))
        b[0]["source_Bangladesh"]["new_exact"]=b[0]["source_Bangladesh"].pop(key)
        b[1]["source_Bangladesh"][fam]={"new_exact"}
        self.assertNotEqual(result["primary_frame_sha256"],frame_counts(*b)["primary_frame_sha256"])
    def test_no_raw_keys(self):
        self.assertNotIn("private_key_",str(frame_counts(*fixture())))
        self.assertNotIn("private_family_",str(frame_counts(*fixture())))
    def test_same_country_exact_deduplicated(self):
        a=fixture();r,f,c,*_=a
        sid="source_Bangladesh";key=next(iter(r[sid]))
        fam=next(iter(f[sid]))
        r["same_country"]={key:{NORMAL}};f["same_country"]={fam:{key}};c["same_country"]="Bangladesh"
        report=frame_counts(*a)
        self.assertEqual(report["primary_strata"][0]["retained_exact_members_in_pure_groups"],25)

if __name__=="__main__":
    unittest.main()
