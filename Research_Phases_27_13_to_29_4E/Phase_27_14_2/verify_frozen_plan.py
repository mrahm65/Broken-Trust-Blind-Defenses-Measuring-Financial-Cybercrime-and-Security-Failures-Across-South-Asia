"""Verify Phase K aggregate and frozen technical pilot design; no data access or sample draw."""
import argparse,csv,hashlib,json,math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

EXPECTED_SHA="499080324ee9098d9398b6a69b9058202015e82bbbf384e866f245f35f277365"
EXPECTED_CANONICAL={
    "FSD":"58ec802e4de8768643e3be0badbaedb3ae5017a273e8f3898e72f6a29cbc96ad",
    "BTTC":"87367f60706f3179ab49a10eb4904b53bcbd7ecf9695e5549862fe307a43ab79"}
EXPECTED_FRAME=[10806,10781,7326,441,438,361,452,449,370]
BUDGET={"locked":50,"expanded_only":10,"nonkeyword":60}
EXPECTED_POOLS={"locked":(361,441,438,7,50),"expanded_only":(9,11,11,2,9),"nonkeyword":(6955,8180,8158,10,60)}
COUNTS=("groups","all_rows","all_exact_keys","eligible_rows","eligible_exact_keys","locked_rows","expanded_only_rows","nonkeyword_rows")
KEYS=("pool","dataset","source_label","channel","fsd_scam_candidate_certainty")
FIELDS=KEYS+COUNTS+("planned_groups","inclusion_probability_fraction","design_weight_fraction",
                    "future_group_inclusion_probability","future_group_design_weight","certainty","singleton_noncertainty")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def integer(x):return type(x) is int and x>=0
def expected_allocation(counts,b):
    q={k:(N if k[-1] else 1) for k,N in counts.items()}
    target=min(sum(counts.values()),b)
    require(sum(q.values())<=target,"Mandatory stratum allocation exceeds budget")
    while sum(q.values())<target:
        k=sorted((k for k,N in counts.items() if q[k]<N),
                 key=lambda k:(-Fraction(counts[k],(q[k]+1)**2),k))[0]
        q[k]+=1
    return q
def verify(r):
    require(r["phase"]=="D8.2D.27.13K" and r["status"]=="AGGREGATE_SAMPLING_PLAN_COMPLETE","Wrong phase/status")
    require(r["prior_aggregate_hash_match"] is True and r["prior_frame_match"] is True
            and r["observed_frame_counts"]==EXPECTED_FRAME,"Prior frame gate failed")
    require(set(r["input_checks"])==set(EXPECTED_CANONICAL),"Input sources mismatch")
    for src,h in EXPECTED_CANONICAL.items():
        x=r["input_checks"][src];require(x["canonical_sha256_match"] is True and x["canonical_csv_sha256"]==h
            and x["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH","Canonical digest gate failed")
    require(r["human_review_deferred"] is True and r["independent_gold_labels"]==0
            and r["model_training"] is False and r["detection_metrics"]==0 and r["release_authorized"] is False,"Unexpected downstream state")
    p=r["plan"]
    require(p["status"]=="ALLOCATION_FEASIBLE_NOT_DRAWN" and p["sample_drawn"] is False
            and p["review_packets_created"] is False,"Unexpected draw/packet state")
    rows=p["stratum_allocation"];require(len(rows)==19,"Expected 19 strata")
    by_pool=defaultdict(dict);seen=set();frozen=[]
    for x in rows:
        k=tuple(x[a] for a in KEYS);require(k not in seen,"Duplicate stratum");seen.add(k)
        require(k[0] in BUDGET and k[1] in EXPECTED_CANONICAL and type(k[-1]) is bool,"Unexpected stratum identity")
        require(all(integer(x[c]) for c in COUNTS+("planned_groups",)),"Invalid counts")
        N=x["groups"];n=x["planned_groups"]
        require(1<=n<=N<=x["eligible_exact_keys"]<=x["all_exact_keys"]<=x["all_rows"],"Invalid group/key counts")
        require(x["eligible_exact_keys"]<=x["eligible_rows"]<=x["all_rows"],"Invalid eligible count")
        require(x["locked_rows"]+x["expanded_only_rows"]+x["nonkeyword_rows"]==x["all_rows"],"Row categories do not reconcile")
        require(x[{"locked":"locked_rows","expanded_only":"expanded_only_rows","nonkeyword":"nonkeyword_rows"}[k[0]]]==x["all_rows"],"Unexpected cross-pool co-residence")
        require(x["eligible_rows"]==x["all_rows"] and x["eligible_exact_keys"]==x["all_exact_keys"],"Eligibility mismatch")
        require(k[-1]==(k[0]=="locked" and k[1]=="FSD" and k[2]=="scam"),"Rare flag mismatch")
        require(not k[-1] or n==N,"Rare candidate census failed")
        prob=Fraction(n,N);weight=1/prob
        require(math.isclose(x["future_group_inclusion_probability"],float(prob),rel_tol=1e-12,abs_tol=1e-14),"Inclusion probability mismatch")
        require(math.isclose(x["future_group_design_weight"],float(weight),rel_tol=1e-12,abs_tol=1e-14),"Design weight mismatch")
        by_pool[k[0]][k]=x
        frozen.append({**{f:x[f] for f in KEYS+COUNTS+("planned_groups",)},"inclusion_probability_fraction":str(prob),
                       "design_weight_fraction":str(weight),"future_group_inclusion_probability":float(prob),
                       "future_group_design_weight":float(weight),"certainty":n==N,"singleton_noncertainty":n==1 and N>1})
    require(set(by_pool)==set(BUDGET),"Pool set mismatch")
    ps={v["pool"]:v for v in p["pool_summary"]};require(len(ps)==len(p["pool_summary"])==3,"Pool summary duplicate or missing")
    total={f:0 for f in COUNTS}
    for pool,xs in by_pool.items():
        cnt={k:x["groups"] for k,x in xs.items()}
        q=expected_allocation(cnt,BUDGET[pool])
        require(all(x["planned_groups"]==q[k] for k,x in xs.items()),"Deterministic allocation mismatch")
        sums={f:sum(x[f] for x in xs.values()) for f in COUNTS}
        n=sum(q.values())
        require((sums["groups"],sums["all_rows"],sums["all_exact_keys"],len(xs),n)==EXPECTED_POOLS[pool],"Unexpected pool counts")
        v=ps[pool]
        require(all(v[f]==sums[f] for f in COUNTS) and v["observed_strata"]==len(xs) and v["budget_groups"]==BUDGET[pool] and v["planned_groups"]==n and v["unused_budget"]==BUDGET[pool]-n and v["status"]=="FEASIBLE","Pool summary mismatch")
        for f in COUNTS:total[f]+=sums[f]
    require(all(p["probability_pilot_frame"][f]==v for f,v in total.items()),"Primary frame summary mismatch")
    d=p["dominant_diagnostic"]
    require((d["groups"],d["rows"],d["exact_keys"],d["planned_exact_keys"])==(1,2174,2174,5) and d["excluded_from_probability_pilot"] is True,"Dominant diagnostic mismatch")
    require(p["full_frame_rows"]==total["all_rows"]+d["rows"]==10806 and p["full_frame_reference_groups"]==total["groups"]+d["groups"]==7326 and total["all_exact_keys"]+d["exact_keys"]==10781,"Full frame does not reconcile")
    require(sum(x["planned_groups"] for x in frozen)==p["planned_primary_groups"]==119,"Pilot planned total mismatch")
    require(p["co_residence_counts"]=={"fsd_scam_candidate_groups":2,"groups_with_mixed_source_labels":18,"groups_with_mixed_channels":0,
             "expanded_only_rows_in_locked_groups":0,"groups_with_locked_and_expanded_only":0,"nonkeyword_rows_in_candidate_groups":0,
             "candidate_groups_containing_nonkeyword_rows":0},"Co-residence mismatch")
    require(sum(x["groups"] for x in frozen if x["source_label"]=="MIXED")==18,"Mixed stratum mismatch")
    def metrics(rr):
        w=sum((Fraction(x["groups"],x["planned_groups"])*x["planned_groups"] for x in rr),Fraction(0))
        w2=sum((Fraction(x["groups"],x["planned_groups"])**2*x["planned_groups"] for x in rr),Fraction(0))
        return {"planned_groups":sum(x["planned_groups"] for x in rr),"sum_planned_group_weights":float(w),
                "minimum_weight":min(x["future_group_design_weight"] for x in rr),
                "maximum_weight":max(x["future_group_design_weight"] for x in rr),
                "kish_weight_only_effective_size":float(w*w/w2),
                "certainty_strata":sum(x["certainty"] for x in rr),"certainty_groups":sum(x["planned_groups"] for x in rr if x["certainty"]),
                "singleton_noncertainty_strata":sum(x["singleton_noncertainty"] for x in rr)}
    return frozen,{"status":"TECHNICAL_PLAN_VERIFIED_NOT_AUTHORIZED_TO_DRAW","strata":19,
                    "pool_weight_diagnostics":{k:metrics([x for x in frozen if x["pool"]==k]) for k in BUDGET},
                    "overall_weight_diagnostics":metrics(frozen),"primary_planned_groups":119,"diagnostic_planned_exact_keys":5,
                    "planned_annotation_items":124,"planned_initial_reviews_at_two_reviewers":248,
                    "sampling_authorized":False,"sample_drawn":False,"review_packets_created":False,
                    "human_gold_labels":0,"model_training":False,"detection_metrics":0,"public_release_authorized":False}
def read_frozen(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f);require(tuple(r.fieldnames or [])==FIELDS,"Frozen CSV headers mismatch")
        return list(r)
def verify_files(prior,table):
    b=Path(prior).read_bytes();require(hashlib.sha256(b).hexdigest()==EXPECTED_SHA,"Phase K input hash mismatch")
    frozen,result=verify(json.loads(b));actual=read_frozen(table)
    require(actual==[{k:str(v[k]) for k in FIELDS} for v in frozen],"Frozen stratum table differs from verified aggregate")
    return result
def main():
    here=Path(__file__).resolve().parent
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior",default=here/"Phase_27_13K_Input_Aggregate.json")
    parser.add_argument("--table",default=here/"Phase_27_13L_Frozen_Stratum_Allocation.csv")
    args=parser.parse_args()
    try:r=verify_files(args.prior,args.table)
    except (ValueError,KeyError,TypeError,OSError,ZeroDivisionError) as exc:parser.error(str(exc))
    print(json.dumps(r,indent=2))
if __name__=="__main__":main()
