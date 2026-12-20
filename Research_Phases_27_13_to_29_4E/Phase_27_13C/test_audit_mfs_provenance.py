import csv,io,hashlib,tempfile,unittest,zipfile
from pathlib import Path
from audit_mfs_provenance import audit_archive, choose_review, inspect_member,normalize,family,private_output

def csvbytes(items):
    s=io.StringIO()
    w=csv.writer(s);w.writerow(["text","label","source"])
    w.writerows(items);return s.getvalue()

class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.p=self.root/"sample.zip"
        self.members={
          "full.csv":[["bKash test 123","smish","SMS"],["  BKASH TEST 123 ","smish","SMS"],
                      ["bKash test 456","normal","SMS"],["Rocket notice","normal","SMS"],
                      ["Shared","smish","SMS"],["Shared","normal","SMS"],["","promo","SMS"]],
          "train.csv":[["bKash test 123","smish","SMS"],["Shared","smish","SMS"]],
          "test.csv":[["BKASH TEST 123","smish","SMS"],["bKash test 456","normal","SMS"]],
          "validation.csv":[["Rocket notice","normal","SMS"]],
        }
        with zipfile.ZipFile(self.p,"w") as z:
            for n,r in self.members.items():z.writestr(n,csvbytes(r))
            z.writestr("LICENSE.txt","synthetic fixture")
        self.item=("sample.zip",hashlib.sha256(self.p.read_bytes()).hexdigest(),"full.csv")
    def tearDown(self):self.tmp.cleanup()
    def test_norm(self):self.assertEqual(normalize(" BKASH  test "),"bkash test")
    def test_template(self):self.assertEqual(family("test 123"),family("test 456"))
    def test_integrity_and_provenance(self):
        a,d=audit_archive(self.root,"fixture",self.item)
        self.assertEqual(a["status"],"HASH_AND_CRC_PASS")
        self.assertEqual(len(a["possible_documentation_members"]),1)
        self.assertEqual(a["views"]["canonical"]["metadata_nonempty_and_safe_category_counts"]["source"],{"sms":7})
    def test_no_raw_text(self):
        a,d=audit_archive(self.root,"fixture",self.item)
        self.assertNotIn("bKash test 123",str(a))
    def test_brand_union(self):
        a,d=audit_archive(self.root,"fixture",self.item)
        c=a["views"]["canonical"]
        self.assertEqual(c["any_brand_rows_by_label"],{"normal":2,"promo":0,"smish":2})
        self.assertEqual(c["any_brand_unique_exact_groups_by_label"]["smish"],1)
    def test_conflicts_and_blank(self):
        c=audit_archive(self.root,"fixture",self.item)[0]["views"]["canonical"]
        self.assertEqual(c["exact_groups_with_multiple_source_labels"],1)
        self.assertEqual(c["blank_normalized_text_rows"],1)
        self.assertEqual(c["nonempty_duplicate_rows"],2)
    def test_split_overlap(self):
        a,d=audit_archive(self.root,"fixture",self.item)
        v=next(x for x in a["split_overlap"] if x["split_a"]=="train" and x["split_b"]=="test")
        self.assertEqual(v["shared_exact_normalized_groups"],1)
    def test_sample_no_family_overlap_or_exact_conflict(self):
        a,d=audit_archive(self.root,"fixture",self.item)
        selected,s=choose_review(d,10,"seed")
        self.assertEqual(len(selected),len({x[-1] for x in selected}))
        self.assertFalse(any(len(d["canonical"]["exact"][x[-2]])>1 for x in selected))
        self.assertEqual(selected,choose_review(d,10,"seed")[0])
    def test_bad_hash_refused(self):
        a,d=audit_archive(self.root,"fixture",("sample.zip","0"*64,"full.csv"))
        self.assertEqual(a["status"],"HASH_MISMATCH_NOT_PARSED")
        self.assertIsNone(d)
    def test_existing_out_refused(self):
        with self.assertRaises(FileExistsError):private_output(self.root)
    def test_git_out_refused(self):
        (self.root/".git").mkdir()
        with self.assertRaises(ValueError):private_output(self.root/"private-new")
if __name__=="__main__":unittest.main(verbosity=2)
