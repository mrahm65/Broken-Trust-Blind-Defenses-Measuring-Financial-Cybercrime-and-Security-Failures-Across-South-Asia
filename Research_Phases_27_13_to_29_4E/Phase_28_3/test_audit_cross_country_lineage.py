import json, tempfile, unittest, zipfile
from pathlib import Path
from unittest.mock import patch
import audit_cross_country_lineage as a

class Tests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(a.norm('  Ａ\t B  '),'a b')
    def test_template_digit_url_mask(self):
        self.assertEqual(a.template('code 123 see https://example.invalid/a'),a.template('code 456 see https://example.invalid/b'))
    def test_literal_tokens_distinct(self):
        self.assertNotEqual(a.template('number 123'),a.template('number NUMBER'))
    def test_header_alias(self):
        s=a.schema(['Msg','Label','sender'])
        self.assertEqual(a.select_indices(s),(0,1))
    def test_ambiguous_header(self):
        s=a.schema(['Text','Message','Label'])
        with self.assertRaises(a.Blocked): a.select_indices(s)
    def test_unknown_header_not_echoed(self):
        self.assertNotIn('private_example',json.dumps(a.schema(['Msg','Label','private_example'])))
    def test_duplicate_header(self):
        with self.assertRaises(a.Blocked): a.schema(['Text','TEXT','label'])
    def test_override(self):
        s=a.schema(['unknowntext','Label'])
        self.assertEqual(a.select_indices(s,{'column_indices':{'text':0,'label':1}}),(0,1))
        with self.assertRaises(a.Blocked): a.select_indices(s,{'column_indices':{'text':0,'label':0}})
    def test_profile_conflicts(self):
        f,r=a.table(b'Msg,Label\nTEST 1,ham\ntest 1,spam\nTest 2,spam\n','.csv')
        v,g,k=a.profile_rows(f,r,a.schema(f),{'labels':{'ham':1,'spam':2}}, {})
        self.assertEqual(v['exact_groups_with_multiple_source_labels'],1)
        self.assertEqual(v['typed_coarse_groups'],1)
        self.assertEqual(v['largest_typed_coarse_group_rows'],3)
    def test_label_count_gate(self):
        f,r=a.table(b'Msg,Label\nx,ham\n','.csv')
        with self.assertRaises(a.Blocked): a.profile_rows(f,r,a.schema(f),{'labels':{'ham':2}}, {})
    def test_unexpected_label_redacted(self):
        f,r=a.table(b'Msg,Label\nx,SENSITIVE_EXAMPLE\n','.csv')
        with self.assertRaisesRegex(a.Blocked,'^UNEXPECTED_SOURCE_LABEL$'): a.profile_rows(f,r,a.schema(f),{'labels':{'ham':1}}, {})
    def test_json(self):
        f,r=a.table(b'[{"text":"fixture","label":0},{"label":1,"text":"another"}]','.json')
        v,_,_=a.profile_rows(f,r,a.schema(f),{'labels':{'0':1,'1':1}}, {})
        self.assertEqual(v['rows'],2)
    def test_json_duplicate_keys(self):
        with self.assertRaises(a.Blocked): a.table(b'[{"text":"x","text":"y","label":1}]','.json')
    def test_malformed_row(self):
        f,r=a.table(b'Msg,Label\nx,ham,extra\n','.csv')
        with self.assertRaises(a.Blocked): a.profile_rows(f,r,a.schema(f),{'labels':{'ham':1}}, {})
    def test_pair_intersection(self):
        data={'A':({'sample 1':{'spam'}},{a.template('sample 1'):{'sample 1'}}),'B':({'sample 2':{'fraud'}},{a.template('sample 2'):{'sample 2'}})}
        p=a.pairwise(data,{'A':{'country':'A'},'B':{'country':'B'}})[0]
        self.assertEqual(p['shared_exact_normalized_groups'],0)
        self.assertEqual(p['shared_typed_coarse_groups_without_shared_exact_key'],1)
    def test_output_protection(self):
        with tempfile.TemporaryDirectory() as d:
            r=Path(d);(r/'.git').mkdir()
            with self.assertRaises(a.Blocked): a.output_dir(r/'new')
            with self.assertRaises(a.Blocked): a.output_dir(r)
    def test_authorization_required(self):
        with self.assertRaises(a.Blocked): a.local_authorization(None)
    def test_incomplete_authorization(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.json';p.write_text(json.dumps({'purpose':'PHASE_28_3_OFFLINE_AGGREGATE_OVERLAP_ONLY','sources':{'PK01':{'authorized':True}}}))
            with self.assertRaises(a.Blocked): a.local_authorization(p)
    def test_prior_fingerprint_reject(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for n in ('Phase_28_1_Aggregate.json','Phase_28_1_Member_Inventory_PRIVATE.json'): (p/n).write_text('{}')
            with self.assertRaisesRegex(a.Blocked,'PRIOR_AUDIT_FINGERPRINT_MISMATCH'): a.load_specs(p)
    def fixture(self,p):
        raw=b'Msg,Label\nSYNTHETIC_CONTENT_SECRET,ham\n'
        z=p/'fixture.zip'
        with zipfile.ZipFile(z,'w') as f:f.writestr('fixture.csv',raw)
        return {'archive':z.name,'archive_sha':a.sha_file(z),'member':'fixture.csv','member_sha':a.sha_bytes(raw),'labels':{'ham':1},'country':'Synthetic'}
    def test_hash_gate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);s=self.fixture(p);s['member_sha']='0'*64
            with self.assertRaisesRegex(a.Blocked,'MEMBER_HASH_MISMATCH'): a.member_bytes(p,s,{})
    def test_pipeline_default_no_overlap(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);s=self.fixture(p)
            with patch.object(a,'load_specs',return_value={'PK01':s}):
                r=a.run(p,p,p/'out')
            self.assertEqual(r['sources_profiled_for_overlap'],0)
            self.assertEqual(r['sources_with_hash_match'],1)
            self.assertNotIn('SYNTHETIC_CONTENT_SECRET',(p/'out/Phase_28_3_Aggregate.json').read_text())
    def test_pipeline_approved(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);s=self.fixture(p)
            ap=p/'auth.json'
            ap.write_text(json.dumps({'purpose':'PHASE_28_3_OFFLINE_AGGREGATE_OVERLAP_ONLY','sources':{'PK01':dict(authorized=True,rights_evidence_ref='SYNTHETIC_TEST',institutional_scope_ref='SYNTHETIC_TEST',privacy_controls_ref='SYNTHETIC_TEST',approved_by='SYNTHETIC_TEST',date_utc='SYNTHETIC_TEST')}}))
            with patch.object(a,'load_specs',return_value={'PK01':s,'IN01':s}):
                r=a.run(p,p,p/'out','overlap',ap)
            self.assertEqual(r['sources_profiled_for_overlap'],1)
            self.assertEqual(r['source_results']['IN01']['status'],'NOT_AUTHORIZED_FOR_OVERLAP')
            self.assertFalse(r['all_seven_profiled'])
            self.assertNotIn('SYNTHETIC_CONTENT_SECRET',(p/'out/Phase_28_3_Aggregate.json').read_text())
    def test_reference_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);s=self.fixture(p);(p/'PK01.csv').write_text('different')
            with patch.object(a,'load_specs',return_value={'PK01':s}):
                r=a.run(p,p,p/'out',reference_root=p)
            self.assertEqual(r['source_results']['PK01']['publisher_byte_comparison'],'MISMATCH_TO_USER_SUPPLIED_COPY')
if __name__=='__main__': unittest.main()
