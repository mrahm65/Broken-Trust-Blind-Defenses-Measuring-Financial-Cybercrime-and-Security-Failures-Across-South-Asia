"""Rebuild aggregate-only tables and figures from the archived console summaries."""
from pathlib import Path
from itertools import combinations
import argparse, csv, json, hashlib
from collections import Counter

ROOT = Path(__file__).resolve().parent
COUNTRIES = ('Bangladesh','India','Pakistan')
ROLE_LONG = ('REPORTED_NONSPAM_OR_NORMAL','REPORTED_PROMOTION','REPORTED_GENERIC_SPAM',
             'REPORTED_FRAUD_OR_SMISHING_CANDIDATE','REPORTED_MIXED_SPAM_SCAM_CANDIDATE')
ROLE_SHORT = ('normal_reported','promotion_reported','generic_spam_reported','explicit_fraud_candidate_reported','mixed_spam_scam_candidate_reported')

def load(pattern):
    paths = list((ROOT/'inputs').glob(pattern))
    if len(paths) != 1: raise ValueError('Missing or ambiguous input: '+pattern)
    return json.loads(paths[0].read_text(encoding='utf-8'))

def require(ok, tag):
    if not ok: raise ValueError('RECONCILIATION_FAILED: '+tag)

def pct(n,d): return round(100*n/d,4)

def write_csv(path, rows):
    with path.open('w', newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)

def build(out):
    a=load('Phase_28_2_*Reconciliation.json')
    h=load('Phase_28_3H_*Summary.json')
    u=load('Phase_28_3I_*Summary.json')
    r=load('Phase_28_4A_*Summary.json')
    b=load('Phase_28_4B_*Summary.json')
    c=load('Phase_28_4C_*Summary.json')
    d=load('Phase_28_4D_*Summary.json')
    e=load('Phase_28_4E_*Summary.json')
    s=h['source_profiles']; p=h['pairwise_overlap']; ids=[x['source'] for x in s]; by={x['source']:x for x in s}
    require(len(ids)==len(set(ids))==7 and len(p)==21 and {frozenset((x['source_a'],x['source_b'])) for x in p}=={frozenset(z) for z in combinations(ids,2)},'source and pair coverage')
    total=sum(x['rows'] for x in s); nonempty=sum(x['nonempty_rows'] for x in s)
    require(total==u['source_records']==30720 and nonempty==u['nonempty_records']==30719,'row counts')
    require(all(x['rows']==x['nonempty_rows']+x['blank_text_rows'] and x['nonempty_rows']-x['exact_normalized_groups']==x['exact_duplicate_excess_rows'] and sum(x['source_label_counts'].values())==x['rows'] for x in s),'source counts')
    for k,field,pfield in [('exact','exact_normalized_groups','shared_exact_normalized_groups'),('typed_coarse','typed_coarse_groups','shared_typed_coarse_groups')]:
        m={int(k):v for k,v in u[k]['source_multiplicity_counts'].items()}
        require(sum(m.values())==u[k]['distinct_keys'] and sum(i*n for i,n in m.items())==u[k]['sum_per_source_keys']==sum(x[field] for x in s),k+' union')
        require(sum(i*(i-1)//2*n for i,n in m.items())==sum(x[pfield] for x in p),k+' intersections')
        require(all(0<=x[pfield]<=min(by[x['source_a']][field],by[x['source_b']][field]) for x in p),k+' bounds')
    exact=u['exact']['distinct_keys']; coarse=u['typed_coarse']['distinct_keys']
    require(exact==r['global_exact_role_summary']['exact_groups']==b['all_exact_groups']==d['global_exact_groups'],'global exact')
    require(coarse==b['all_coarse_groups']==d['global_coarse_groups'],'global coarse')
    dup=nonempty-exact
    require(dup==u['global_nonempty_duplicate_excess'],'duplicate excess')
    attr=b['exclusive_attrition_exact_groups']; kept=attr['single_role_country_exclusive_coarse_group']
    require(sum(attr.values())==exact and attr['multiple_reported_roles']==r['global_exact_role_summary']['multiple_reported_role_groups'] and attr==d['exclusive_attrition_exact_groups'],'exclusive attrition')
    support=b['country_exclusive_pool_by_archive_country']
    require(sum(z['eligible_exact_groups'] for z in support.values())==kept,'country totals')
    for k in COUNTRIES:
        z=support[k]
        require(sum(z['reported_role_exact_group_counts'].values())==z['eligible_exact_groups'],'country roles')
    prim=d['primary_strata']; quotas=c['pilot_strata']
    require(len(prim)==len(quotas)==6 and {(v['archive_country'],v['reported_role']) for v in prim}=={(k,role) for k in COUNTRIES for role in (ROLE_LONG[0],ROLE_LONG[3])},'stratum identities')
    for v in prim:
        q=next(w for w in quotas if (w['archive_country'],w['reported_role'])==(v['archive_country'],v['reported_role']))
        require(q['pure_retained_coarse_support_lower_bound']<=v['pure_retained_coarse_groups']<=q['pure_retained_coarse_support_upper_bound'] and v['proposed_quota']==q['proposed_group_quota']==20,'quota')

    primary_exact=sum(z['retained_exact_members_in_pure_groups'] for z in prim)
    primary_coarse=sum(z['pure_retained_coarse_groups'] for z in prim)
    re=d['derived_aggregate_reconciliation']; pure_exact=re['exact_members_in_pure_retained_coarse_groups_all_roles']
    require(primary_exact==re['primary_retained_exact_members'] and primary_coarse==re['primary_coarse_groups'] and pure_exact+re['exact_members_in_mixed_retained_coarse_groups']==kept,'pilot frame arithmetic')
    require(all(x['samples_drawn'] is False and x['release_authorized'] is False for x in (h,u,r,b,c,d,e)),'drawing/release flags')
    require(not any(e[k] for k in ['pilot_approved','independent_review_scope_confirmed','reviewers_confirmed','all_separately_stored_prior_pilot_and_calibration_records_excluded_or_resolved']),'readiness blocked')
    t=out/'tables';f=out/'figures';t.mkdir(parents=True,exist_ok=True);f.mkdir(parents=True,exist_ok=True)
    write_csv(t/'Table_1_Source_Profiles.csv',[{k:x[k] for k in ('source','rows','blank_text_rows','nonempty_rows','exact_normalized_groups','exact_duplicate_excess_rows','typed_coarse_groups','largest_typed_coarse_group_rows','exact_groups_with_multiple_source_labels')} for x in s])
    write_csv(t/'Table_2_Pairwise_Overlap.csv',[dict(x, exact_pct_of_a=pct(x['shared_exact_normalized_groups'],by[x['source_a']]['exact_normalized_groups']),exact_pct_of_b=pct(x['shared_exact_normalized_groups'],by[x['source_b']]['exact_normalized_groups'])) for x in p])
    write_csv(t/'Table_3_Global_Union.csv',[dict(key_type=k,source_membership_sum=u[k]['sum_per_source_keys'],distinct_keys=u[k]['distinct_keys'],membership_excess=u[k]['sum_per_source_keys']-u[k]['distinct_keys'],multi_source_keys=sum(v for i,v in u[k]['source_multiplicity_counts'].items() if int(i)>1)) for k in ('exact','typed_coarse')])
    write_csv(t/'Table_4_Role_Crosswalk.csv',[dict(source=sid,source_label=lab,provisional_role=role) for sid,mp in r['role_map'].items() for lab,role in mp.items()])
    write_csv(t/'Table_5_Country_Role_Support.csv',[dict(archive_country=k,eligible_exact_groups=z['eligible_exact_groups'],eligible_coarse_groups=z['eligible_coarse_groups'],**{short:z['reported_role_exact_group_counts'][long] for short,long in zip(ROLE_SHORT,ROLE_LONG)}) for k,z in support.items()])
    write_csv(t/'Table_6_Hypothetical_Holdouts.csv',[dict(held_out_archive_country=z['held_out_archive_country'],development_exact_groups=z['hypothetical_development']['eligible_exact_groups'],test_exact_groups=z['hypothetical_test']['eligible_exact_groups'],development_coarse_groups=z['hypothetical_development']['eligible_coarse_groups'],test_coarse_groups=z['hypothetical_test']['eligible_coarse_groups'],exact_crossings=z['exact_key_crossings'],coarse_crossings=z['coarse_key_crossings']) for z in b['hypothetical_country_holdouts']])
    write_csv(t/'Table_7_Proposed_Pilot_Frame.csv',[dict(v,status='NOT_APPROVED_NOT_DRAWN') for v in prim])
    write_csv(t/'Table_8_Exact_Group_Attrition.csv',[dict(stage=k,exact_groups=n,removed_from_previous=loss) for k,n,loss in [('Global exact union',exact,0),('Single reported role',exact-attr['multiple_reported_roles'],attr['multiple_reported_roles']),('Country-exclusive coarse ownership',kept,attr['single_role_cross_country_coarse_group']),('Pure retained coarse groups, all roles',pure_exact,kept-pure_exact),('Two common roles',primary_exact,pure_exact-primary_exact)]])
    write_csv(t/'Table_9_Archive_Inventory.csv',[dict(archive_count=a['archive_count'],member_count=a['member_count'],integrity_pass_members=a['member_integrity_pass_count'],row_profiles=a['row_profile_count'],documentation_hints=a['documentation_name_hints'],cross_country_byte_pairs=a['cross_country_pairs'],nonzero_byte_pairs=a['cross_country_nonzero_exact_byte_pairs'],candidate_message_files=a['candidate_labeled_distinct_files'],candidate_file_rows=a['candidate_labeled_file_rows_not_unique_messages'],survey_file_rows=a['survey_file_rows_total'])])
    di=r['derived_pair_incidence_totals']
    write_csv(t/'Table_10_Label_Semantics.csv',[dict(measure=k,count=v) for k,v in di.items()]+[dict(measure='global_multi_role_exact_groups',count=attr['multiple_reported_roles'])])
    write_csv(t/'Input_Evidence_SHA256.csv',[dict(file=x.name,bytes=x.stat().st_size,sha256=hashlib.sha256(x.read_bytes()).hexdigest()) for x in sorted((ROOT/'inputs').glob('*.json'))])
    summary=dict(status='AGGREGATES_RECONCILED',source_rows=total,nonempty_rows=nonempty,exact_groups=exact,typed_coarse_groups=coarse,duplicate_excess=dup,duplicate_excess_pct_of_nonempty=pct(dup,nonempty),within_source_duplicate_excess=nonempty-u['exact']['sum_per_source_keys'],cross_source_membership_excess=u['exact']['sum_per_source_keys']-exact,multi_source_exact_groups=sum(v for k,v in u['exact']['source_multiplicity_counts'].items() if int(k)>1),multi_role_exact_groups=attr['multiple_reported_roles'],country_exclusive_exact_groups=kept,primary_frame_exact_members=primary_exact,primary_frame_coarse_groups=primary_coarse,proposed_group_quota=sum(z['proposed_quota'] for z in prim),pilot_approved=False,samples_drawn=False,independent_gold_labels=0,models_trained=False,metrics=0,release_authorized=False,evidence='Reported local audit outputs; arithmetic reconciliation; no independent raw-data rerun')
    (out/'Phase_29_1_Summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
    mat=np.zeros((7,7))
    for x in p:
        i,j=ids.index(x['source_a']),ids.index(x['source_b'])
        mat[i,j]=pct(x['shared_exact_normalized_groups'],by[ids[i]]['exact_normalized_groups'])
        mat[j,i]=pct(x['shared_exact_normalized_groups'],by[ids[j]]['exact_normalized_groups'])
    mask=np.ma.array(mat,mask=np.eye(7,dtype=bool))
    fig,ax=plt.subplots(figsize=(8.1,6.4),layout='constrained')
    im=ax.imshow(mask,vmin=0,vmax=100,cmap='Blues')
    ax.set_xticks(range(7),ids,rotation=35,ha='right');ax.set_yticks(range(7),ids);ax.set_xlabel('Comparison source');ax.set_ylabel('Reference source (denominator)')
    for i in range(7):
        for j in range(7):
            v=mat[i,j]
            ax.text(j,i,'—' if i==j else ('0' if v==0 else f'{v:.2f}'),ha='center',va='center',color='white' if v>55 else '#152839',fontsize=9)
    fig.colorbar(im,ax=ax,label='Reference source exact keys shared (%)',shrink=.82)
    ax.set_title('Cross-source exact-message containment',loc='left',fontweight='bold',pad=13)
    for ext in ('png','svg','pdf'):fig.savefig(f/('Figure_1_Exact_Containment.'+ext),dpi=240)
    plt.close(fig)
    stages=['Global exact union','Single reported role','Country-exclusive ownership','Pure retained groups (all roles)','Primary roles only']
    vals=[exact,exact-attr['multiple_reported_roles'],kept,pure_exact,primary_exact]
    fig,ax=plt.subplots(figsize=(8.5,4.2),layout='constrained')
    bars=ax.barh(stages[::-1],vals[::-1],color=['#2B776C','#457B9D','#457B9D','#457B9D','#234F78'])
    ax.bar_label(bars,labels=[f'{v:,}' for v in vals[::-1]],padding=6,fontsize=10)
    ax.set_xlim(0,max(vals)*1.18);ax.set_xlabel('Distinct exact message groups (not source rows)');ax.set_title('Eligibility and proposed frame attrition',loc='left',fontweight='bold',pad=10)
    ax.spines[['top','right','left']].set_visible(False);ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True);ax.tick_params(axis='y',length=0)
    for ext in ('png','svg','pdf'):fig.savefig(f/('Figure_2_Frame_Attrition.'+ext),dpi=240)
    plt.close(fig)
    return summary

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out', type=Path,required=True);args=parser.parse_args()
    # Separate output directory; never overwrite prior results.
    if args.out.exists(): raise SystemExit('OUTPUT_ALREADY_EXISTS')
    args.out.mkdir(parents=True)
    print(json.dumps(build(args.out),indent=2))
