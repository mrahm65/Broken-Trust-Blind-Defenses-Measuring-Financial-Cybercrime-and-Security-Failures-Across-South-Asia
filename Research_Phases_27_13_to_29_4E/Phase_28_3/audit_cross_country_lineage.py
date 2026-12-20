"""Phase 28.3. Offline schema screening and explicitly authorized aggregate overlap.
No raw records, group keys, record hashes, paths, or unknown cell values in output.
Python 3.10+. No external packages, network, archive extraction or model execution.
"""
import argparse, csv, hashlib, io, itertools, json, re, unicodedata, zipfile
from collections import Counter, defaultdict
from pathlib import Path

class Blocked(Exception):
    pass
def need(x, reason):
    if not x: raise Blocked(reason)
def sha_bytes(raw): return hashlib.sha256(raw).hexdigest()
def sha_file(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def norm(s): return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def alias(s): return re.sub(r'[^a-z0-9]+','',norm(s))
TEXT_ALIASES={'text','textbn','message','sms','messagetext','smstext','content','body','description','messagebody','smsmessage','messagecontent','msg','smscontent','smsbody','messages','smses'}
LABEL_ALIASES={'label','labels','class','category','type','target','classification','spam','v1'}
META_ALIASES={'source','sourcetype','annotationprocess','date','timestamp','collectedat','collectiondate','country','language','sender','senderid','url','link','id','phone','channel','isphishingoriginal','predictedisotp','predictedotpintent'}
MAX_BYTES=32*1024*1024
INVENTORY_SHA='db77577650f2e1a6a4cb7ab2af2d82968941baa2ed9e7e5921e19cff32e175e0'
AGGREGATE_SHA='5a1204a2b53567cbd71403c7b8a820f980bf21f90e48ead7dc3b541f1a1fa077'
# Country member names are resolved only from the user's hash-pinned private inventory.
COMPARISON={
 'IN01':('India','M00009',{'0':3040,'1':747}),
 'IN02':('India','M00010',{'ham':1377,'spam':895}),
 'IN03':('India','M00018',{'ham':4844,'smishing':638,'spam':489}),
 'IN04':('India','M00026',{'ham':1522,'spam':745}),
 'PK01':('Pakistan','M00007',{'fraud':1119,'normal':2999,'promotional':1499}),
}
BD={
 'BD_FSD':{'archive':'4. Financial Scams Detection Dataset V2.zip','archive_sha':'dbe43d04af4170c4c48ba5a0f998020db323da8f9caf3c1247ecdb5b78d9b4b8','member':'Financial scams detection dataset/Financial scams detection dataset.csv','member_sha':'58ec802e4de8768643e3be0badbaedb3ae5017a273e8f3898e72f6a29cbc96ad','labels':{'ham':213,'scam':310},'country':'Bangladesh'},
 'BD_BTTC':{'archive':'6. BTTC - A Bangla Tri-class Text Corpus for Spam, Ha.zip','archive_sha':'9b9a2d1413e039900f8586bf5f9076e1b1749f06e7cfa8fbe4bef72625ec13fa','member':'BTTC - A Bangla Tri-class Text Corpus for Spam, Ha/BTTC.csv','member_sha':'87367f60706f3179ab49a10eb4904b53bcbd7ecf9695e5549862fe307a43ab79','labels':{'ham':3904,'promo':3695,'spam':2684},'country':'Bangladesh'}
}
SOURCE_IDS=tuple(sorted((*COMPARISON,*BD)))
def read_json_unique(raw):
    def pairs(items):
        result={}
        for k,v in items:
            need(k not in result,'DUPLICATE_JSON_KEY')
            result[k]=v
        return result
    return json.loads(raw,object_pairs_hook=pairs)
def load_specs(prior):
    ap=prior/'Phase_28_1_Aggregate.json'; ip=prior/'Phase_28_1_Member_Inventory_PRIVATE.json'
    need(ap.is_file() and ip.is_file(),'PRIOR_AUDIT_FILES_MISSING')
    need(sha_file(ap)==AGGREGATE_SHA and sha_file(ip)==INVENTORY_SHA,'PRIOR_AUDIT_FINGERPRINT_MISMATCH')
    a=read_json_unique(ap.read_text(encoding='utf-8-sig'))
    pi=read_json_unique(ip.read_text(encoding='utf-8-sig'))
    countries={c['country_archive_label']:c for c in a['country_results']}
    specs={k:dict(v) for k,v in BD.items()}
    for sid,(country,mid,labels) in COMPARISON.items():
        c=countries[country]
        m=[m for m in pi['countries'][country] if m['member_id']==mid]
        need(len(m)==1,'PRIVATE_MEMBER_NOT_UNIQUE')
        m=m[0]
        need(m['parent_id'] is None and m['integrity']=='CRC_AND_SHA256_PASS','MEMBER_NOT_DIRECT_VERIFIED')
        need(m['profile']['label_counts_allowlisted']==labels,'PRIOR_LABEL_COUNT_MISMATCH')
        specs[sid]={'archive':c['archive'],'archive_sha':c['archive_sha256'],'member':m['member_name'],'member_sha':m['sha256'],'labels':labels,'country':country}
    return specs
def member_bytes(root,spec,cache):
    p=root/spec['archive']
    need(p.is_file(),'ARCHIVE_MISSING')
    k=(str(p),spec['archive_sha'])
    if k not in cache:
        cache[k]=sha_file(p)==spec['archive_sha']
    need(cache[k],'ARCHIVE_HASH_MISMATCH')
    with zipfile.ZipFile(p) as z:
        members=[x for x in z.infolist() if x.filename==spec['member']]
        need(len(members)==1,'MEMBER_MISSING_OR_AMBIGUOUS')
        m=members[0]
        need(0<m.file_size<=MAX_BYTES and not m.is_dir(),'MEMBER_SIZE_OR_TYPE_REJECTED')
        with z.open(m) as f: raw=f.read(MAX_BYTES+1)
    need(len(raw)==m.file_size and sha_bytes(raw)==spec['member_sha'],'MEMBER_HASH_MISMATCH')
    return raw
def json_rows(raw):
    obj=read_json_unique(raw.decode('utf-8-sig'))
    if isinstance(obj,dict):
        opts=[obj[k] for k in ('data','records','items','rows') if isinstance(obj.get(k),list)]
        need(len(opts)==1,'JSON_CONTAINER_AMBIGUOUS')
        obj=opts[0]
    need(isinstance(obj,list) and bool(obj) and isinstance(obj[0],dict),'JSON_SCHEMA_UNSUPPORTED')
    return obj
def table(raw,ext):
    if ext=='.json':
        items=json_rows(raw)
        fields=list(items[0])
        def rows():
            for r in items:
                need(isinstance(r,dict) and set(r)==set(fields),'ROW_SCHEMA_MISMATCH')
                yield [r[k] for k in fields]
        return fields,rows()
    need(ext=='.csv','FORMAT_UNSUPPORTED')
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    fields=next(reader,[])
    return fields,reader
def schema(fields):
    need(bool(fields) and all(isinstance(k,str) and k.strip() for k in fields),'INVALID_HEADER')
    f=[alias(k) for k in fields]
    need(len(f)==len(set(f)),'DUPLICATE_NORMALIZED_HEADER')
    text=[i for i,k in enumerate(f) if k in TEXT_ALIASES]
    label=[i for i,k in enumerate(f) if k in LABEL_ALIASES]
    safe=[{'index':i,'recognized_alias':k} for i,k in enumerate(f) if k in TEXT_ALIASES|LABEL_ALIASES|META_ALIASES]
    return {'columns':len(fields),'allowlisted_headers':safe,'unknown_header_count':len(fields)-len(safe),'text_candidate_indices':text,'label_candidate_indices':label,'status':'UNAMBIGUOUS_SCHEMA_CANDIDATE' if len(text)==len(label)==1 else 'SCHEMA_MAPPING_REVIEW_REQUIRED'}
def template(s):
    # Typed tuple avoids collisions with literal placeholder tokens; digit/URL removal is a coarse diagnostic.
    matches=re.compile(r'\b(?:https?://|www\.)\S+|\d+',re.UNICODE)
    result=[];start=0
    for m in matches.finditer(s):
        if m.start()>start: result.append(('LITERAL',s[start:m.start()]))
        result.append(('URL' if m.group().startswith(('http://','https://','www.')) else 'NUMBER',''))
        start=m.end()
    if start<len(s):result.append(('LITERAL',s[start:]))
    return tuple(result)
def local_authorization(path):
    need(path is not None and path.is_file(),'LOCAL_AUTHORIZATION_REQUIRED')
    a=read_json_unique(path.read_text(encoding='utf-8-sig'))
    need(a.get('purpose')=='PHASE_28_3_OFFLINE_AGGREGATE_OVERLAP_ONLY','AUTHORIZATION_SCOPE_MISMATCH')
    entries=a.get('sources',{})
    need(isinstance(entries,dict) and not set(entries)-set(SOURCE_IDS),'UNKNOWN_AUTHORIZATION_SOURCE')
    approved={}
    for sid,entry in entries.items():
        need(isinstance(entry,dict),'AUTHORIZATION_ENTRY_INVALID')
        if entry.get('authorized') is not True: continue
        need(all(isinstance(entry.get(k),str) and entry[k].strip() and entry[k]!='PENDING' for k in ('rights_evidence_ref','institutional_scope_ref','privacy_controls_ref','approved_by','date_utc')),'AUTHORIZATION_EVIDENCE_MISSING')
        approved[sid]=entry
    need(bool(approved),'NO_APPROVED_SOURCES')
    return approved
def select_indices(sc,entry=None):
    if entry is not None and 'column_indices' in entry:
        v=entry['column_indices']
        need(isinstance(v,dict) and set(v)=={'text','label'},'COLUMN_OVERRIDE_INVALID')
        t,l=v['text'],v['label']
        need(type(t) is int and type(l) is int and t!=l and 0<=t<sc['columns'] and 0<=l<sc['columns'],'COLUMN_OVERRIDE_INVALID')
        return t,l
    need(sc['status']=='UNAMBIGUOUS_SCHEMA_CANDIDATE','SCHEMA_MAPPING_REVIEW_REQUIRED')
    return sc['text_candidate_indices'][0],sc['label_candidate_indices'][0]
def profile_rows(fields,rows,sc,spec,entry):
    t,l=select_indices(sc,entry)
    counts=Counter(); groups=defaultdict(set); group_rows=Counter(); family_keys=defaultdict(set); blank=0
    for row in rows:
        need(len(row)==len(fields),'ROW_SCHEMA_MISMATCH')
        need(isinstance(row[t],str) and isinstance(row[l],(str,int)) and not isinstance(row[l],bool),'ROW_TYPE_MISMATCH')
        label=norm(str(row[l]))
        need(label in spec['labels'],'UNEXPECTED_SOURCE_LABEL')
        counts[label]+=1
        s=norm(row[t])
        if not s: blank+=1; continue
        key=template(s)
        groups[s].add(label);group_rows[s]+=1;family_keys[key].add(s)
    need(dict(counts)==spec['labels'],'PRIOR_LABEL_COUNT_MISMATCH')
    summary={'rows':sum(counts.values()),'source_label_counts':dict(counts),'blank_text_rows':blank,'exact_normalized_groups':len(groups),'nonempty_rows':sum(group_rows.values()),'exact_duplicate_excess_rows':sum(group_rows.values())-len(groups),'exact_groups_with_multiple_source_labels':sum(len(v)>1 for v in groups.values()),'typed_coarse_groups':len(family_keys),'typed_coarse_groups_with_multiple_exact_keys':sum(len(v)>1 for v in family_keys.values()),'largest_typed_coarse_group_rows':max((sum(group_rows[s] for s in ss) for ss in family_keys.values()),default=0)}
    return summary,groups,family_keys
def pairwise(data,specs):
    out=[]
    for a,b in itertools.combinations(sorted(data),2):
        ga,fa=data[a];gb,fb=data[b]
        x=set(ga)&set(gb); y=set(fa)&set(fb)
        out.append({'source_a':a,'source_b':b,'archive_country_a':specs[a]['country'],'archive_country_b':specs[b]['country'],'exact_groups_a':len(ga),'exact_groups_b':len(gb),'shared_exact_normalized_groups':len(x),'typed_coarse_groups_a':len(fa),'typed_coarse_groups_b':len(fb),'shared_typed_coarse_groups':len(y),'shared_typed_coarse_groups_without_shared_exact_key':sum(not (fa[k]&fb[k]) for k in y),'shared_exact_groups_with_different_source_label_sets':sum(ga[k]!=gb[k] for k in x)})
    return out
def output_dir(path):
    p=path.resolve()
    need(not p.exists(),'OUTPUT_ALREADY_EXISTS')
    need(not any((x/'.git').exists() for x in (p,*p.parents)),'OUTPUT_INSIDE_GIT_CHECKOUT')
    return p
def run(root,prior,out,mode='schema',auth=None,reference_root=None):
    out=output_dir(out)
    specs=load_specs(prior)
    approved=local_authorization(auth) if mode=='overlap' else {}
    cache={}; results={}; overlap={}
    for sid,spec in sorted(specs.items()):
        r={'source':sid,'archive_country':spec['country'],'expected_source_rows':sum(spec['labels'].values()),'publisher_byte_comparison':'NOT_PROVIDED','independent_label_verified':False}
        results[sid]=r
        try:
            raw=member_bytes(root,spec,cache);r['local_archive_and_member_hash_match']=True
            ext=Path(spec['member']).suffix.lower()
            fields,rows=table(raw,ext)
            sc=schema(fields);r['schema']=sc
            if reference_root is not None:
                ref=reference_root/(sid+ext)
                if ref.is_file():
                    r['publisher_byte_comparison']='MATCH_TO_USER_SUPPLIED_COPY_ORIGIN_UNVERIFIED' if sha_file(ref)==spec['member_sha'] else 'MISMATCH_TO_USER_SUPPLIED_COPY'
            if mode=='schema':
                r['status']=sc['status'];continue
            if sid not in approved:
                r['status']='NOT_AUTHORIZED_FOR_OVERLAP';continue
            if r['publisher_byte_comparison']=='MISMATCH_TO_USER_SUPPLIED_COPY':
                raise Blocked('REFERENCE_BYTE_MISMATCH_REVIEW_REQUIRED')
            result,groups,families=profile_rows(fields,rows,sc,spec,approved[sid])
            r['status']='AUTHORIZED_AGGREGATE_PROFILE_COMPLETE'; r['aggregate']=result
            overlap[sid]=(groups,families)
        except Blocked as e:
            r['status']=str(e)
        except (ValueError,UnicodeError,zipfile.BadZipFile,csv.Error,OSError,RuntimeError,TypeError,KeyError):
            r['status']='LOCAL_PARSE_OR_READ_FAILED'
    comparisons=pairwise(overlap,specs)
    report={'phase':'D8.2D.28.3','classification':'RESTRICTED_INTERNAL_AGGREGATE','mode':mode,'status':'SCHEMA_SCREEN_COMPLETE' if mode=='schema' else 'AUTHORIZED_AGGREGATE_OVERLAP_COMPLETE_WITH_REPORTED_COVERAGE','source_results':results,'sources_with_hash_match':sum(r.get('local_archive_and_member_hash_match',False) for r in results.values()),'sources_profiled_for_overlap':len(overlap),'possible_pairs_all_seven':21,'pairs_actually_compared':len(comparisons),'pairwise_overlap':comparisons,'all_seven_profiled':len(overlap)==7,'independent_gold_labels':0,'samples_drawn':False,'model_training':False,'metrics':0,'release_authorized':False}
    out.mkdir(parents=True,exist_ok=False)
    (out/'Phase_28_3_Aggregate.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--root',type=Path,required=True);ap.add_argument('--prior',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--mode',choices=['schema','overlap'],default='schema')
    ap.add_argument('--authorization',type=Path);ap.add_argument('--reference-root',type=Path)
    a=ap.parse_args()
    try: report=run(a.root,a.prior,a.out,a.mode,a.authorization,a.reference_root)
    except Blocked as e: print('BLOCKED:',str(e));return 2
    except (ValueError,OSError,KeyError,TypeError): print('BLOCKED: INPUT_OR_OUTPUT_VALIDATION_FAILED');return 2
    print('STATUS:',report['status'])
    for sid,r in report['source_results'].items():
        print(sid,'|',r['status'],'|',json.dumps(r.get('schema',{}),ensure_ascii=True))
        if 'aggregate' in r: print('  ',json.dumps(r['aggregate']))
    print('Hash-matched sources:',report['sources_with_hash_match'])
    print('Pairs actually compared:',report['pairs_actually_compared'],'/ 21')
    print('Nonzero overlap pairs:',json.dumps([p for p in report['pairwise_overlap'] if p['shared_exact_normalized_groups'] or p['shared_typed_coarse_groups']]))
    print('No raw data, gold labels, samples, training, metrics or release. Review aggregate before sharing.')
    return 0
if __name__=='__main__':raise SystemExit(main())
