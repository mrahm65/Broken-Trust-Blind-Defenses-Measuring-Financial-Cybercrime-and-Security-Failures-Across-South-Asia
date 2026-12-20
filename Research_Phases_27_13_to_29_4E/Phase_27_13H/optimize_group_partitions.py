"""Aggregate group-balance feasibility simulation, standard library only.
No raw messages, IDs, per-group assignments, trained detector or gold labels.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse,csv,hashlib,json,zipfile
from stage_mfs_candidates import CATALOG,audit,checked_output
from audit_candidate_sensitivity import summarize,digest_split,SPLITS,SEED

RATIOS=(.70,.15,.15)
MAX_PASSES=8
MODES=("all","locked","expanded","expanded_only")
def make_groups(items):
    predicates={"all":lambda r:True,"locked":lambda r:r["locked"],"expanded":lambda r:r["expanded"],"expanded_only":lambda r:r["expanded_only"]}
    groups=defaultdict(Counter); exact=set()
    for r in items:
        exact.add(r["exact"])
        for k in MODES:
            if predicates[k](r):groups[r["coarse"]][(k,r["dataset"],r["label"])]+=1
    totals=Counter()
    for g in groups.values():totals.update(g)
    return dict(groups),totals,len(exact)
def objective_weights(totals):
    # Equal tier weight for ALL source rows and LOCKED candidate rows; within
    # each tier equal weight per nonempty dataset+source-label stratum.
    active={m:sum(k[0]==m and n>0 for k,n in totals.items()) for m in ("all","locked")}
    tiers=sum(n>0 for n in active.values())
    return {k:1/(tiers*active[k[0]]*n*n) for k,n in totals.items() if k[0] in active and n>0}
def objectives(totals):
    weights=objective_weights(totals)
    return weights,{k:[totals[k]*a for a in RATIOS] for k in weights}
def counts_for(groups,assignment):
    c=[Counter() for _ in SPLITS]
    for g,v in groups.items():c[assignment[g]].update(v)
    return c
def score(counts,weights,targets):
    return sum(w*(counts[i][k]-targets[k][i])**2 for k,w in weights.items() for i in range(3))
def delta_add(v,i,c,w,t):
    return sum(w[k]*(2*(c[i][k]-t[k][i])*a+a*a) for k,a in v.items() if k in w)
def delta_remove(v,i,c,w,t):
    return sum(w[k]*(-2*(c[i][k]-t[k][i])*a+a*a) for k,a in v.items() if k in w)
def key_hash(k):
    return hashlib.sha256(("D8.2D.27.13H-v1\0"+k).encode("utf-8")).hexdigest()
def order_groups(groups,totals):
    # Largest relative stratum contributions first, deterministic ties.
    return sorted(groups,key=lambda g:(-max((n/totals[k] for k,n in groups[g].items() if k[0] in ("all","locked")) ,default=0),
                   -sum(n for k,n in groups[g].items() if k[0]=="all"),key_hash(g)))
def greedy(groups,totals,w,t):
    c=[Counter() for _ in SPLITS];a={}
    for g in order_groups(groups,totals):
        v=groups[g]
        i=min(range(3),key=lambda i:(delta_add(v,i,c,w,t),i))
        a[g]=i;c[i].update(v)
    return a
def refine(groups,totals,initial,w,t,max_passes=MAX_PASSES):
    a=dict(initial);c=counts_for(groups,a);order=order_groups(groups,totals);moves=0;passes=0
    for _ in range(max_passes):
        passes+=1;this=0
        for g in order:
            i=a[g];v=groups[g]
            rm=delta_remove(v,i,c,w,t)
            options=[(rm+delta_add(v,j,c,w,t),j) for j in range(3) if i!=j]
            improvement,j=min(options)
            if improvement < -1e-12:
                c[i].subtract(v);c[j].update(v);a[g]=j;this+=1
        moves+=this
        if not this:break
    return a,moves,passes
def feasibility(groups,totals):
    info={}
    for k,n in sorted(totals.items()):
        vals=[v[k] for v in groups.values() if v[k]]
        largest=max(vals);g=len(vals)
        info[k]={"rows":n,"distinct_coarse_keys":g,"largest_coarse_key_rows":largest,
                 "largest_key_pct":round(100*largest/n,4),
                 "three_nonempty_partitions_possible_necessary_condition":g>=3,
                 "largest_key_excess_over_largest_target_rows":round(max(0,largest-RATIOS[0]*n),4)}
    return [{"mode":k[0],"dataset":k[1],"source_label":k[2],**v} for k,v in info.items()]
def assess(items,groups,totals,a,w,t,name):
    if set(a)!=set(groups) or any(i not in range(3) for i in a.values()):raise ValueError("Invalid group assignment")
    c=counts_for(groups,a)
    e=defaultdict(set);co=defaultdict(set)
    for r in items:
        s=a[r["coarse"]];e[r["exact"]].add(s);co[r["coarse"]].add(s)
    exact_cross=sum(len(v)>1 for v in e.values());coarse_cross=sum(len(v)>1 for v in co.values())
    if exact_cross or coarse_cross:raise ValueError("Grouping invariant failed")
    table=[]
    for k,n in sorted(totals.items()):
        if sum(v[k] for v in c)!=n:raise ValueError("Counts not conserved")
        for i,s in enumerate(SPLITS):
            rows=c[i][k]
            table.append({"mode":k[0],"dataset":k[1],"source_label":k[2],"partition":s,"rows":rows,
                          "total_stratum_rows":n,"target_rows":round(RATIOS[i]*n,4),
                          "realized_pct":round(100*rows/n,4),"target_pct":100*RATIOS[i],
                          "abs_error_pp":round(abs(100*rows/n-100*RATIOS[i]),4)})
    aggregates={}
    for m in MODES:
        trows=[x for x in table if x["mode"]==m]
        if not trows:continue
        aggregates[m]={"max_abs_error_pp":max(x["abs_error_pp"] for x in trows),
                      "mean_abs_error_pp":round(sum(x["abs_error_pp"] for x in trows)/len(trows),4),
                      "empty_stratum_partitions":sum(x["rows"]==0 for x in trows),
                      "partition_rows":{s:sum(x["rows"] for x in trows if x["partition"]==s) for s in SPLITS}}
    return {"strategy":name,"objective":round(score(c,w,t),10),"exact_group_crossings":exact_cross,
            "coarse_group_crossings":coarse_cross,"balance_summary":aggregates,"stratum_partition_counts":table}
def simulate(items):
    groups,totals,exact=make_groups(items)
    if not groups:raise ValueError("No eligible groups")
    w,t=objectives(totals)
    base={g:SPLITS.index(digest_split(g,SEED)) for g in groups}
    gr=greedy(groups,totals,w,t)
    bscore=score(counts_for(groups,base),w,t);gscore=score(counts_for(groups,gr),w,t)
    initial,start=(base,"baseline_hash") if bscore<=gscore else (gr,"greedy")
    improve,moves,passes=refine(groups,totals,initial,w,t)
    results=[assess(items,groups,totals,a,w,t,name) for name,a in [("baseline_hash",base),("greedy",gr),("local_refinement",improve)]]
    if results[-1]["objective"]>min(results[0]["objective"],results[1]["objective"])+1e-9:raise ValueError("Refinement regressed")
    return {"rows":len(items),"exact_groups":exact,"coarse_groups":len(groups),
            "objective_definition":"Equal tier weights across all and locked source-label strata; normalized squared fractional deviations; expanded-only/expanded evaluated, not optimized.",
            "refinement_start":start,"refinement_moves":moves,"refinement_passes":passes,
            "results":results,"sparse_support":feasibility(groups,totals),
            "best_strategy":"local_refinement","optimality_certificate":False}
def run(root,out,catalog=CATALOG,expected=(10806,10781,7326,441,438,361,452,449,370)):
    out=checked_output(out)
    records=[];checks={}
    for name,spec in catalog.items():
        try:r,rr=audit(root,name,spec)
        except (OSError,ValueError,UnicodeError,csv.Error,zipfile.BadZipFile) as exc:
            r={"status":"AUDIT_ERROR","error_type":type(exc).__name__};rr=[]
        checks[name]={"status":r["status"],"canonical_csv_sha256":r.get("canonical_csv_sha256")};records.extend(rr)
    report={"phase":"D8.2D.27.13H","classification":"RESTRICTED_INTERNAL","status":"INPUT_GATE_BLOCKED",
            "input_checks":checks,"human_review_deferred":True,"gold_labels":0,"model_training":False,"detection_metrics":0,"release_authorized":False}
    if all(r["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" for r in checks.values()):
        items,sens,_,_=summarize(records)
        groups,_,exact=make_groups(items)
        actual=(len(items),exact,len(groups),sens["locked"]["rows"],sens["locked"]["exact_groups"],sens["locked"]["coarse_groups"],
                sens["expanded"]["rows"],sens["expanded"]["exact_groups"],sens["expanded"]["coarse_groups"])
        report["prior_frame_counts_match"]=actual==expected
        if actual!=expected:report.update(status="PRIOR_FRAME_MISMATCH",observed_frame_counts=actual)
        else:report.update(status="AGGREGATE_BALANCE_SIMULATION_COMPLETE",simulation=simulate(items))
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_27_13H_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    try:r=run(a.root,a.out)
    except ValueError as e:p.error(str(e))
    if r["status"]=="AGGREGATE_BALANCE_SIMULATION_COMPLETE":
        s=r["simulation"]
        print("STATUS:",r["status"]," | GROUPS:",s["coarse_groups"]," | ROWS:",s["rows"])
        for x in s["results"]:
            print(json.dumps({k:v for k,v in x.items() if k!="stratum_partition_counts"},indent=2))
        print("Sparse support (fewer than 3 coarse keys):")
        print(json.dumps([x for x in s["sparse_support"] if not x["three_nonempty_partitions_possible_necessary_condition"]],indent=2))
        print("Full aggregate report saved:",Path(a.out)/"Phase_27_13H_Aggregate.json")
    else: print(json.dumps(r,indent=2))
    return 0 if r["status"]=="AGGREGATE_BALANCE_SIMULATION_COMPLETE" else 3
if __name__=="__main__":raise SystemExit(main())
