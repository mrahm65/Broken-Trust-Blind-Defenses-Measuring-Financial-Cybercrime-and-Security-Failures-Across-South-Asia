"""Reconcile Phase 28.1 outputs; no raw messages, file paths or member hashes exported."""
import argparse, csv, hashlib, itertools, json
from collections import Counter
from pathlib import Path

PREFIX = 'Phase_28_1_'
FILES = ['Aggregate.json','Member_Inventory_PRIVATE.json','Archive_Status.csv','Schema_Profiles.csv','Cross_Country_File_Overlap.csv']
def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))
def require(condition, label):
    if not condition:
        raise ValueError(label)
def reconcile(root):
    p = {s:root/(PREFIX+s) for s in FILES}
    aggregate=json.loads(p[FILES[0]].read_text(encoding='utf-8-sig'))
    private=json.loads(p[FILES[1]].read_text(encoding='utf-8-sig'))
    archives=read_csv(p[FILES[2]])
    profiles=read_csv(p[FILES[3]])
    pairs=read_csv(p[FILES[4]])
    countries={c['country_archive_label']:c for c in aggregate['country_results']}
    require(len(countries)==8 and set(countries)==set(private['countries']), 'Country inventory mismatch')
    require(aggregate['release_authorized'] is False and aggregate['actual_real_samples_drawn'] is False, 'Upstream gate mismatch')
    archive_map={r['country_archive_label']:r for r in archives}
    prof_map={(r['country_archive_label'],r['member_id']):r for r in profiles}
    require(len(archives)==len(archive_map)==8 and set(archive_map)==set(countries), 'Archive table mismatch')
    require(len(profiles)==len(prof_map), 'Duplicate member IDs in profile table')
    sets={}
    dup=[]
    total_profiles=0
    statuses=[]
    for country,c in countries.items():
        row=archive_map[country]
        for field in ('scope','archive','archive_found','archive_bytes','archive_sha256','status','listed_members','members_crc_and_sha256_pass','documentation_name_hints','verified_nonarchive_members','distinct_verified_nonarchive_member_digests','duplicate_verified_nonarchive_member_occurrences','experiment_eligible'):
            require(str(c[field])==row[field], 'Archive field mismatch: '+country+' '+field)
        priv={m['member_id']:m for m in private['countries'][country]}
        require(len(priv)==len(c['members'])==len(private['countries'][country]),'Member count mismatch: '+country)
        counts=Counter()
        groups={}
        for m in c['members']:
            mid=m['member_id']
            pm=priv[mid]
            require({k:v for k,v in pm.items() if k not in ('member_name','sha256')}==m,'Private/public profile mismatch: '+country+' '+mid)
            require(m['integrity']=='CRC_AND_SHA256_PASS','Member integrity not pass')
            r=prof_map.pop((country,mid))
            pr=m['profile']
            expected={ 'member_id':mid, 'parent_id':m['parent_id'] or '', 'depth':m['depth'],'kind':m['kind'],'extension':m['extension'],'integrity':m['integrity'],'documentation_name_hint':m['documentation_name_hint'],'profile_status':pr['status'],'columns':pr.get('columns',''),'data_rows':pr.get('data_rows',''),'malformed_rows':pr.get('malformed_rows',''),'candidate_schema':pr.get('candidate_schema','')}
            require(all(str(v)==r[k] for k,v in expected.items()),'Schema table mismatch: '+country+' '+mid)
            require(json.loads(r['recognized_field_categories_json'])==pr.get('recognized_field_categories',{}),'Field categories mismatch')
            require(json.loads(r['label_counts_allowlisted_json'])==pr.get('label_counts_allowlisted'),'Label counts mismatch')
            counts[pr['status']]+=1
            if m['kind']!='NESTED_ZIP':
                groups.setdefault(pm['sha256'],[]).append(mid)
        sets[country]=set(groups)
        require(len(groups)==c['distinct_verified_nonarchive_member_digests'],'Distinct byte count mismatch')
        for ids in groups.values():
            if len(ids)>1: dup.append({'archive_country':country,'member_ids':sorted(ids),'copies':len(ids)})
        n=counts['PROFILE_COMPLETE']+counts['PROFILE_WITH_MALFORMED_ROWS']
        total_profiles+=n
        statuses.append({'archive_country':country,'members':len(priv),'members_pass':c['members_crc_and_sha256_pass'],'row_profiles':n,'documentation_hints':c['documentation_name_hints'],'duplicate_file_occurrences':sum(len(v)-1 for v in groups.values()),'experiment_ready':False})
    require(not prof_map,'Unexpected profile rows')
    expected_pairs={tuple(sorted(p)) for p in itertools.combinations(countries,2)}
    record_pairs={tuple(sorted((r['country_a'],r['country_b']))):r for r in aggregate['cross_country_exact_file_overlap']}
    csv_pairs={tuple(sorted((r['country_a'],r['country_b']))):r for r in pairs}
    require(len(pairs)==len(csv_pairs)==len(record_pairs)==28 and set(csv_pairs)==set(record_pairs)==expected_pairs,'Pair coverage mismatch')
    for pair,r in record_pairs.items():
        cc=csv_pairs[pair]
        require(all(str(v)==cc[k] for k,v in r.items()),'Overlap CSV mismatch')
        a,b=r['country_a'],r['country_b']
        require(len(sets[a])==r['distinct_verified_members_a'] and len(sets[b])==r['distinct_verified_members_b'],'Overlap denominators mismatch')
        require(len(sets[a]&sets[b])==r['shared_exact_member_byte_digests'],'Overlap digest mismatch')
    source_members=[('India','M00009'),('India','M00010'),('India','M00018'),('India','M00026'),('Pakistan','M00007')]
    survey_members=[('India','M00029',2024),('Pakistan','M00012',2024),('Sri Lanka','M00014',2024),('Nepal','M00024',2024),('Afghanistan','M00019',2021),('Myanmar','M00009',2021)]
    def profile(country,mid):
        return next(m['profile'] for m in countries[country]['members'] if m['member_id']==mid)
    text_rows=sum(profile(c,m)['data_rows'] for c,m in source_members)
    survey_counts=Counter()
    for c,m,year in survey_members: survey_counts[year]+=profile(c,m)['data_rows']
    return {'phase':'D8.2D.28.2','classification':'RESTRICTED_INTERNAL_AGGREGATE','status':'UPLOADED_AUDIT_RECONCILED','upstream_run_utc':aggregate['run_utc'],'input_files_reconciled':5,'archive_country_counts':statuses,'archive_count':len(countries),'member_count':sum(s['members'] for s in statuses),'member_integrity_pass_count':sum(s['members_pass'] for s in statuses),'row_profile_count':total_profiles,'documentation_name_hints':sum(s['documentation_hints'] for s in statuses),'within_country_duplicate_groups':dup,'cross_country_pairs':28,'cross_country_nonzero_exact_byte_pairs':sum(bool(r['shared_exact_member_byte_digests']) for r in record_pairs.values()),'candidate_labeled_distinct_files':len(source_members),'candidate_labeled_file_rows_not_unique_messages':text_rows,'survey_distinct_files':len(survey_members),'survey_file_rows_by_field_year':dict(survey_counts),'survey_file_rows_total':sum(survey_counts.values()),'real_sample_drawn':False,'independent_gold_labels':0,'experiment_ready_countries':0,'public_release_authorized':False,'interpretation':'Reconciled reported checks, not a new inspection of source archive bytes. Member IDs are archive-scoped. Source assignments are based on public descriptions and local inventory, not exact publisher byte comparison.'}
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--inputs',required=True,type=Path)
    args=ap.parse_args()
    result=reconcile(args.inputs)
    print(json.dumps(result,indent=2))
