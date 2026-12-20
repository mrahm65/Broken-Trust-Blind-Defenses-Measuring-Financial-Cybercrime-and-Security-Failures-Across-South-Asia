"""D8.2D.27.13K: aggregate-only sampling feasibility, NOT actual sample selection."""
import argparse,csv,hashlib,json,zipfile
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from stage_mfs_candidates import CATALOG,audit,checked_output
from audit_candidate_sensitivity import summarize
from audit_template_group_sensitivity import FRAME,CSV_SHA,DOMINANT,dominant_group,profile_dominant

J_SHA="3d848d19c9845bbbf576347917eb06028c696b63b3b749ba1c8717a31f207394"
BUDGET={"locked":50,"expanded_only":10,"nonkeyword":60}
DIAGNOSTIC_KEYS=5
OUTPUT="Phase_27_13K_Aggregate.json"
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def category(rr):
    if any(r["locked"] for r in rr):return "locked"
    if any(r["expanded"] for r in rr):return "expanded_only"
    return "nonkeyword"

def one_or_mixed(vals):
    v=set(vals)
    if len(v)==1:return next(iter(v))
    return "MIXED"

def is_rare(r):
    return r["dataset"]=="FSD" and r["label"]=="scam" and r["expanded"]

def group_stratum(rr):
    pool=category(rr)
    source=one_or_mixed(r["dataset"] for r in rr)
    label=one_or_mixed(r["label"] for r in rr)
    channel=one_or_mixed(r["meta"].get("source",r["meta"].get("source_type","ABSENT")) for r in rr)
    rare=any(is_rare(r) for r in rr)
    return (pool,source,label,channel,rare)

def eligible_rows(rr,key):
    pool,_,_,_,rare=key
    if rare: return [r for r in rr if is_rare(r)]
    if pool=="locked":return [r for r in rr if r["locked"]]
    if pool=="expanded_only":return [r for r in rr if r["expanded"] and not r["locked"]]
    return rr

def allocation(counts,budget):
    if budget<0:raise ValueError("Negative budget")
    if any(n<=0 for n in counts.values()):raise ValueError("Empty stratum")
    # All rare-candidate-group strata are certainty strata. Otherwise reserve
    # one group per observed stratum, then distribute by diminishing sqrt(N).
    initial={k:(n if k[-1] else 1) for k,n in counts.items()}
    target=min(budget,sum(counts.values()))
    if sum(initial.values())>target:return None
    q=dict(initial)
    while sum(q.values())<target:
        k=min((k for k,n in counts.items() if q[k]<n),
              key=lambda k:(-Fraction(counts[k],(q[k]+1)**2),k))
        q[k]+=1
    return q

def construct(items,dominant_key,budgets=BUDGET,diagnostic_keys=DIAGNOSTIC_KEYS):
    # No group identities are returned or selected.
    groups=defaultdict(list)
    for r in items:groups[r["coarse"]].append(r)
    if dominant_key not in groups:raise ValueError("Missing dominant key")
    diagnostic=groups.pop(dominant_key)
    if category(diagnostic)!="nonkeyword":raise ValueError("Dominant group no longer nonkeyword")
    strata=defaultdict(Counter); pools=defaultdict(Counter)
    all_exact=set(); total=Counter(); co=Counter()
    for rr in groups.values():
        key=group_stratum(rr);pool=key[0]; elig=eligible_rows(rr,key)
        if not elig:raise ValueError("No eligible exact key")
        e={r["exact"] for r in rr}; ee={r["exact"] for r in elig}
        if all_exact & e:raise ValueError("Exact group in multiple primary groups")
        all_exact.update(e)
        c=Counter(groups=1,all_rows=len(rr),all_exact_keys=len(e),eligible_rows=len(elig),eligible_exact_keys=len(ee),
                  locked_rows=sum(r["locked"] for r in rr),expanded_only_rows=sum(r["expanded"] and not r["locked"] for r in rr),
                  nonkeyword_rows=sum(not r["expanded"] for r in rr))
        strata[key].update(c);pools[pool].update(c);total.update(c)
        if pool=="locked":
            co["expanded_only_rows_in_locked_groups"]+=c["expanded_only_rows"]
            co["groups_with_locked_and_expanded_only"]+=int(c["expanded_only_rows"]>0)
        if pool!="nonkeyword":
            co["nonkeyword_rows_in_candidate_groups"]+=c["nonkeyword_rows"]
            co["candidate_groups_containing_nonkeyword_rows"]+=int(c["nonkeyword_rows"]>0)
        co["fsd_scam_candidate_groups"]+=int(key[-1])
        co["groups_with_mixed_source_labels"]+=int(key[2]=="MIXED")
        co["groups_with_mixed_channels"]+=int(key[3]=="MIXED")
    if all_exact & {r["exact"] for r in diagnostic}:raise ValueError("Diagnostic shares exact keys")
    if total["all_rows"]+len(diagnostic)!=len(items):raise ValueError("Rows lost")
    if total["locked_rows"]+total["expanded_only_rows"]+total["nonkeyword_rows"]!=total["all_rows"]:raise ValueError("Category counts not conserved")
    output=[]; pool_summary=[]; blocked=False
    for pool,b in budgets.items():
        counts={k:c["groups"] for k,c in strata.items() if k[0]==pool}
        q=allocation(counts,b)
        if q is None:blocked=True
        for k,N in sorted(counts.items()):
            c=strata[k];n=q[k] if q is not None else None
            output.append({"pool":pool,"dataset":k[1],"source_label":k[2],"channel":k[3],"fsd_scam_candidate_certainty":k[4],
                           **dict(c),"planned_groups":n,
                           "future_group_inclusion_probability":(n/N if n is not None else None),
                           "future_group_design_weight":(N/n if n else None)})
        got=sum(q.values()) if q is not None else None
        pool_summary.append({"pool":pool,**dict(pools[pool]),"observed_strata":len(counts),"budget_groups":b,
                             "planned_groups":got,"unused_budget":b-got if got is not None else None,
                             "status":"FEASIBLE" if q is not None else "BLOCKED_INSUFFICIENT_BUDGET_FOR_COVERAGE"})
    df=len({r["exact"] for r in diagnostic})
    return {"status":"ALLOCATION_FEASIBLE_NOT_DRAWN" if not blocked else "ALLOCATION_BLOCKED",
            "full_frame_rows":len(items),"full_frame_reference_groups":len(groups)+1,
            "probability_pilot_frame":dict(total),"pool_summary":pool_summary,
            "stratum_allocation":output,"co_residence_counts":dict(co),
            "dominant_diagnostic":{"groups":1,"rows":len(diagnostic),"exact_keys":df,
                "planned_exact_keys":min(diagnostic_keys,df),"excluded_from_probability_pilot":True,
                "purpose":"Within-group heterogeneity diagnostic, not independent groups or gold negatives"},
            "planned_primary_groups":sum(v["planned_groups"] for v in pool_summary) if not blocked else None,
            "sample_drawn":False,"review_packets_created":False}

def run(root,out,prior,catalog=CATALOG,expected_csv=CSV_SHA,expected_frame=FRAME,target=DOMINANT,
        prior_sha=J_SHA,budgets=BUDGET):
    out=checked_output(out)
    report={"phase":"D8.2D.27.13K","classification":"RESTRICTED_INTERNAL","status":"INPUT_GATE_BLOCKED",
            "human_review_deferred":True,"independent_gold_labels":0,"model_training":False,
            "detection_metrics":0,"release_authorized":False}
    prior=Path(prior)
    if not prior.is_file() or sha(prior)!=prior_sha:
        report["prior_aggregate_hash_match"]=False
    else:
        report["prior_aggregate_hash_match"]=True
        j=json.loads(prior.read_text(encoding="utf-8-sig"))
        checks={}; recs=[]
        for name,spec in catalog.items():
            try:r,rr=audit(root,name,spec)
            except (OSError,UnicodeError,ValueError,csv.Error,zipfile.BadZipFile) as exc:
                r={"status":"AUDIT_ERROR","error_type":type(exc).__name__};rr=[]
            digest=r.get("canonical_csv_sha256")
            checks[name]={"status":r["status"],"canonical_csv_sha256":digest,
                          "canonical_sha256_match":bool(digest) and digest==expected_csv.get(name)}
            recs.extend(rr)
        report["input_checks"]=checks
        if checks and all(x["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" and x["canonical_sha256_match"] for x in checks.values()):
            items,sens,_,_=summarize(recs)
            frame=(len(items),len({r["exact"] for r in items}),len({r["coarse"] for r in items}),
                   sens["locked"]["rows"],sens["locked"]["exact_groups"],sens["locked"]["coarse_groups"],
                   sens["expanded"]["rows"],sens["expanded"]["exact_groups"],sens["expanded"]["coarse_groups"])
            report["observed_frame_counts"]=frame
            report["prior_frame_match"]=frame==expected_frame and list(frame)==j["observed_frame_counts"]
            if not report["prior_frame_match"]:report["status"]="FRAME_GATE_BLOCKED"
            else:
                info,rr=dominant_group(items,*target[:2]);report["dominant_reference_gate"]=info
                d=j["analysis"]["dominant_group"]
                if info["maximum_reference_key_stratum_rows"]!=target[2] or info["tied_maxima"]!=1 or not rr:
                    report["status"]="DOMINANT_GATE_BLOCKED"
                elif info!=j["dominant_reference_gate"] or profile_dominant(rr)!=d:
                    report["status"]="PRIOR_DOMINANT_PROFILE_MISMATCH"
                else:
                    report["status"]="AGGREGATE_SAMPLING_PLAN_COMPLETE"
                    report["plan"]=construct(items,rr[0]["coarse"],budgets)
                    if report["plan"]["status"]=="ALLOCATION_BLOCKED":report["status"]="ALLOCATION_GATE_BLOCKED"
    out.mkdir(parents=True,exist_ok=False)
    (out/OUTPUT).write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True);p.add_argument("--out",required=True)
    p.add_argument("--prior",default=str(Path(__file__).with_name("Phase_27_13J_Input_Aggregate.json")))
    a=p.parse_args()
    try:r=run(a.root,a.out,a.prior)
    except ValueError as exc:p.error(str(exc))
    print("STATUS:",r["status"])
    if "plan" in r:
        d=r["plan"]
        print("Pool summary:",json.dumps(d["pool_summary"],indent=2))
        print("Co-residence:",json.dumps(d["co_residence_counts"],indent=2))
        print("Dominant diagnostic:",json.dumps(d["dominant_diagnostic"],indent=2))
        print("Proposed primary groups:",d["planned_primary_groups"])
        print("No sample drawn, no reviewed labels, no detector performance.")
    else:print(json.dumps(r,indent=2))
    print("Aggregate JSON:",Path(a.out)/OUTPUT)
    return 0 if r["status"]=="AGGREGATE_SAMPLING_PLAN_COMPLETE" else 3
if __name__=="__main__":raise SystemExit(main())
