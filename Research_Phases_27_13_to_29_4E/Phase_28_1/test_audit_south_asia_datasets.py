import io,json,csv,stat,struct,tempfile,unittest,zipfile
from pathlib import Path
from unittest.mock import patch
import audit_south_asia_datasets as a

def zipped(entries,compression=zipfile.ZIP_DEFLATED):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",compression=compression) as z:
        for name,data in entries:z.writestr(name,data)
    return b.getvalue()

class Tests(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.base=Path(self.t.name)
        self.root=self.base/"source";self.root.mkdir()
    def tearDown(self):self.t.cleanup()
    def rootzip(self,name,entries):
        p=self.root/name;p.write_bytes(zipped(entries));return p
    def inspect(self,name="x.zip"):
        return a.audit_country(self.root,"India",name)
    def test_catalog(self):
        self.assertEqual(len(a.CATALOG),8)
        self.assertIn("Myanmar",a.CATALOG)
        self.assertEqual(a.CATALOG["Sri Lanka"],"SriLanka_Fraud_Datasets.zip")
    def test_missing_archive(self):
        r,_=self.inspect();self.assertEqual(r["status"],"ARCHIVE_MISSING");self.assertFalse(r["archive_found"])
    def test_invalid_zip(self):
        (self.root/"x.zip").write_bytes(b"not zip")
        r,_=self.inspect();self.assertEqual(r["status"],"ARCHIVE_PARTIAL_OR_INVALID")
    def test_empty_zip(self):
        self.rootzip("x.zip",[])
        r,_=self.inspect();self.assertEqual(r["status"],"EMPTY_ARCHIVE")
    def test_csv_message(self):
        self.rootzip("x.zip",[("messages.csv",b"text,label,time\nx,scam,2020\ny,ham,2021\n")])
        r,p=self.inspect();m=r["members"][0]
        self.assertEqual(r["status"],"ARCHIVE_INSPECTED")
        self.assertEqual(m["profile"]["data_rows"],2)
        self.assertEqual(m["profile"]["candidate_schema"],"MESSAGE_WITH_LABEL_FIELD")
        self.assertEqual(m["profile"]["label_counts_allowlisted"],{"ham":1,"scam":1})
        self.assertFalse(m["profile"]["collection_period_verified"])
        self.assertIn("sha256",p[0]);self.assertNotIn("sha256",m)
    def test_numeric_labels_not_mapped(self):
        p=a.profile(b"url,label\nx,1\ny,0\n",".csv")
        self.assertEqual(p["label_counts_allowlisted"],{"0":1,"1":1})
        self.assertFalse(p["label_meaning_verified"])
    def test_unknown_label_not_echoed(self):
        p=a.profile(b"text,label\nx,private-person-name\ny,\n",".csv")
        self.assertEqual(p["label_counts_allowlisted"],{"MISSING":1,"OTHER_NOT_EXPORTED":1})
        self.assertNotIn("private-person-name",str(p))
    def test_multiple_labels_ambiguous(self):
        p=a.profile(b"text,label,status\nx,spam,yes\n",".csv")
        self.assertEqual(p["recognized_label_field_count"],2)
        self.assertIsNone(p["label_counts_allowlisted"])
    def test_multiline_csv(self):
        p=a.profile(b'text,label\n"line1\nline2",ham\n',".csv")
        self.assertEqual(p["data_rows"],1)
    def test_malformed_rows(self):
        p=a.profile(b"text,label\nonly_one_field\nvalid,ham\n",".csv")
        self.assertEqual(p["malformed_rows"],1)
        self.assertEqual(p["status"],"PROFILE_WITH_MALFORMED_ROWS")
    def test_duplicate_header(self):
        p=a.profile(b"text,Label,label\na,1,0\n",".csv")
        self.assertEqual(p["status"],"PROFILE_ERROR_OR_LIMIT")
    def test_tsv_utf16(self):
        p=a.profile("url\tlabel\nx\tphish\n".encode("utf-16"),".tsv")
        self.assertEqual(p["candidate_schema"],"URL_WITH_LABEL_FIELD")
        self.assertEqual(p["encoding"],"UTF16_BOM")
    def test_encoding_rejected(self):
        self.assertEqual(a.profile(b"label,text\n\xff,x",".csv")["status"],"PROFILE_ERROR_OR_LIMIT")
    def test_json_and_jsonl(self):
        for b,e in [(b'[{"text":"x","label":"spam"},{"text":"y","label":"ham"}]',".json"),
                    (b'{"text":"x","label":"spam"}\n{"text":"y","label":"ham"}\n',".jsonl")]:
            p=a.profile(b,e);self.assertEqual(p["data_rows"],2)
            self.assertEqual(p["label_counts_allowlisted"],{"spam":1,"ham":1})
    def test_duplicate_json_key(self):
        self.assertEqual(a.profile(b'[{"text":"x","label":"spam","label":"ham"}]',".json")["status"],"PROFILE_ERROR_OR_LIMIT")
    def test_inconsistent_json(self):
        p=a.profile(b'[{"text":"x","label":"spam"},{"x":1}]',".json")
        self.assertEqual(p["malformed_rows"],1)
    def test_survey_not_scam(self):
        p=a.profile(b"respondent_id,age,survey_weight\n1,20,1\n",".csv")
        self.assertEqual(p["candidate_schema"],"SURVEY_LIKE_FIELDS")
        self.assertFalse(p["eligible_for_experiment"])
    def test_nested_zip(self):
        self.rootzip("x.zip",[("nested.zip",zipped([("survey.csv",b"age,gender,weight\n1,2,3")]))])
        r,pr=self.inspect()
        self.assertEqual(len(r["members"]),2)
        self.assertEqual(r["members"][1]["parent_id"],r["members"][0]["member_id"])
        self.assertEqual(r["members"][1]["depth"],1)
        self.assertEqual(r["status"],"ARCHIVE_INSPECTED")
    def test_nested_depth_limit(self):
        self.rootzip("x.zip",[("outer.zip",zipped([("inner.zip",zipped([("data.csv",b"x,y")]))]))])
        r,_=self.inspect();self.assertEqual(r["status"],"ARCHIVE_PARTIAL_OR_INVALID")
        self.assertEqual(r["members"][1]["profile"]["status"],"NESTED_DEPTH_LIMIT")
    def test_path_traversal(self):
        self.rootzip("x.zip",[("../secret.csv",b"text,label\na,ham")])
        r,_=self.inspect()
        self.assertEqual(r["members"][0]["integrity"],"UNSAFE_OR_AMBIGUOUS_MEMBER_SKIPPED")
        self.assertFalse((self.base/"secret.csv").exists())
    def test_duplicate_member_name_case(self):
        self.rootzip("x.zip",[("a.csv",b"x"),("A.CSV",b"y")])
        r,_=self.inspect();self.assertTrue(all(m["integrity"]=="UNSAFE_OR_AMBIGUOUS_MEMBER_SKIPPED" for m in r["members"]))
    def test_symlink(self):
        info=zipfile.ZipInfo("link.csv");info.create_system=3;info.external_attr=(stat.S_IFLNK|0o777)<<16
        (self.root/"x.zip").write_bytes(zipped([(info,b"target")]))
        r,_=self.inspect();self.assertEqual(r["members"][0]["integrity"],"UNSAFE_OR_AMBIGUOUS_MEMBER_SKIPPED")
    def test_corrupt_member_crc(self):
        raw=bytearray(zipped([("x.csv",b"unique_payload_1234")],compression=zipfile.ZIP_STORED))
        i=raw.index(b"unique_payload_1234");raw[i]^=1
        (self.root/"x.zip").write_bytes(raw)
        r,_=self.inspect();self.assertEqual(r["members"][0]["integrity"],"CRC_OR_READ_FAILURE")
    def test_profile_limit(self):
        self.rootzip("x.zip",[("x.csv",b"text,label\nx,ham")])
        with patch.object(a,"PROFILE_LIMIT",1):
            r,_=self.inspect()
        self.assertEqual(r["members"][0]["integrity"],"CRC_AND_SHA256_PASS")
        self.assertEqual(r["members"][0]["profile"]["status"],"PROFILE_SIZE_LIMIT")
    def test_byte_budget(self):
        self.rootzip("x.zip",[("x.csv",b"text,label\nx,ham")])
        with patch.object(a,"TOTAL_LIMIT",2):
            r,_=self.inspect()
        self.assertEqual(r["members"][0]["integrity"],"RESOURCE_LIMIT_SKIPPED")
    def test_unparsed_formats(self):
        self.rootzip("x.zip",[("findex.dta",b"not parsed"),("report.pdf",b"not opened"),("README.md",b"doc"),("file.xlsx",b"not parsed"),("model.pkl",b"not executable")])
        r,_=self.inspect()
        self.assertEqual(r["documentation_name_hints"],1)
        self.assertEqual(r["member_kinds"]["OTHER_TABULAR"],2)
        self.assertEqual(r["member_kinds"]["CODE_MODEL_EXECUTABLE"],1)
    def test_file_duplicate_counts(self):
        data=b"text,label\nx,ham"
        self.rootzip("a.zip",[("one.csv",data),("two.csv",data)])
        self.rootzip("b.zip",[("diff_name.csv",data)])
        p=a.run(self.root,self.base/"out",{"India":"a.zip","Pakistan":"b.zip"})
        self.assertEqual(p["cross_country_exact_file_overlap"][0]["shared_exact_member_byte_digests"],1)
    def test_no_sensitive_public_content(self):
        self.rootzip("x.zip",[("SENSITIVE_FILENAME.csv",b"text,label,SECRET_HEADER\nSECRET_PAYLOAD,SECRET_LABEL,x\n")])
        a.run(self.root,self.base/"out",{"India":"x.zip"})
        p=self.base/"out"
        for name in ("Phase_28_1_Aggregate.json","Phase_28_1_Schema_Profiles.csv","Phase_28_1_Archive_Status.csv"):
            s=(p/name).read_text(encoding="utf-8-sig")
            for token in ("SENSITIVE_FILENAME","SECRET_HEADER","SECRET_PAYLOAD","SECRET_LABEL"):self.assertNotIn(token,s)
        local=(p/"Phase_28_1_Member_Inventory_PRIVATE.json").read_text()
        self.assertIn("SENSITIVE_FILENAME",local);self.assertNotIn("SECRET_PAYLOAD",local)
    def test_output_protected(self):
        with self.assertRaises(ValueError):a.out_path(self.root/"out",self.root)
        with self.assertRaises(ValueError):a.out_path(self.root,self.root)
        (self.base/".git").mkdir()
        with self.assertRaises(ValueError):a.out_path(self.base/"out",self.root)
    def test_missing_partial_pipeline(self):
        self.rootzip("a.zip",[("data.csv",b"text,label\nx,ham")])
        s=a.run(self.root,self.base/"out",{"India":"a.zip","Nepal":"b.zip"})
        self.assertEqual(s["status"],"LOCAL_INVENTORY_WITH_BLOCKERS")
        self.assertEqual(s["archives_found"],1);self.assertEqual(s["experiment_ready_countries"],0)
        self.assertIsNone(s["cross_country_exact_file_overlap"][0]["shared_exact_member_byte_digests"])
        self.assertEqual(s["cross_country_exact_file_overlap"][0]["coverage"],"NOT_COMPARABLE_NO_VERIFIED_MEMBERS")
        self.assertFalse(s["release_authorized"])
    def test_no_overwrite(self):
        out=self.base/"out";out.mkdir()
        with self.assertRaises(ValueError):a.run(self.root,out,{"India":"missing.zip"})
if __name__=="__main__":unittest.main()
