"""Synthetic-only demonstration of blinded worksheet and agreement routing.
No real reviewer assignment, evidence export or gold-label generation."""
from collections import Counter
from fractions import Fraction
import csv, json, argparse
from pathlib import Path
from controlled_sampling import synthetic_run,require,checked_output
from check_independent_review import RELEVANCE,INTENT,agreement
FIELDS=("candidate_id","mfs_relevance","message_intent","evidence_sufficiency")
VALID_ROLES={"PRIMARY","DIAGNOSTIC"}

def worksheets(sampled):
    # Only opaque IDs; identical sorted order independent of selection stratum.
    ids=sorted(r["candidate_id"] for r in sampled)
    require(len(ids)==len(set(ids))==124,"Duplicate/missing IDs")
    return [{k:(i if k=="candidate_id" else "") for k in FIELDS} for i in ids]

def validate(rows,ids):
    by={}
    for r in rows:
        require(set(r)==set(FIELDS),"Review schema mismatch")
        i,rel,intent,suff=(r[k] for k in FIELDS)
        require(i in ids and i not in by,"Unknown or duplicate ID")
        require(rel in RELEVANCE and intent in INTENT and suff in {"SUFFICIENT","INSUFFICIENT"},"Incomplete/invalid review")
        require((rel=="NOT_MFS")== (intent=="OUT_OF_SCOPE") and
            (rel!="UNCERTAIN" or intent=="UNRESOLVED"),"Inconsistent relevance and intent")
        require(suff!="INSUFFICIENT" or intent=="UNRESOLVED","Insufficient evidence requires unresolved intent")
        by[i]=(rel,intent,suff)
    require(set(by)==set(ids),"Missing review")
    return by

def review_qa(sampled,a,b):
    require(a is not b,"Distinct review inputs required")
    mapping={r["candidate_id"]:r["role"] for r in sampled}
    require(len(mapping)==len(sampled)==124 and set(mapping.values())==VALID_ROLES and
        Counter(mapping.values())=={"PRIMARY":119,"DIAGNOSTIC":5},"Unexpected custodian map")
    aa=validate(a,mapping);bb=validate(b,mapping)
    queue=[]
    for i in sorted(mapping):
        x,y=aa[i],bb[i];reasons=[]
        if x!=y:reasons.append("DISAGREEMENT")
        if "UNCERTAIN" in (x[0],y[0]) or "UNRESOLVED" in (x[1],y[1]):reasons.append("UNCERTAIN_OR_UNRESOLVED")
        if "INSUFFICIENT" in (x[2],y[2]):reasons.append("INSUFFICIENT_EVIDENCE")
        if reasons:queue.append(dict(candidate_id=i,reason_codes=";".join(reasons),final_mfs_relevance="",
             final_message_intent="",evidence_rationale_local_reference="",adjudicator_record_reference="",status="PENDING"))
    metrics={}
    for role in sorted(VALID_ROLES):
        ids=sorted(i for i,v in mapping.items() if v==role)
        cond=[i for i in ids if aa[i][0]==bb[i][0]=="MFS_RELEVANT"]
        def dim(k,ids):
            if not ids:return None
            x=[aa[i][k] for i in ids];y=[bb[i][k] for i in ids]
            return {**agreement(x,y),"reviewer_a_counts":dict(Counter(x)),"reviewer_b_counts":dict(Counter(y))}
        metrics[role]=dict(relevance=dim(0,ids),intent_all=dim(1,ids),intent_both_relevant=dim(1,cond),
            evidence_sufficiency=dim(2,ids),items_needing_adjudication=sum(mapping[r["candidate_id"]]==role for r in queue))
    return metrics,queue

def synthetic_reviews(sampled):
    # Deliberate agreement, disagreement, agreed uncertainty and insufficiency.
    # These decisions are artificial and must never be described as human data.
    a=[];b=[]
    for i,row in enumerate(worksheets(sampled)):
        k=row["candidate_id"]
        x=("MFS_RELEVANT","SCAM_INDICATED","SUFFICIENT")
        y=x
        if i%7==0:y=("MFS_RELEVANT","NON_SCAM_INDICATED","SUFFICIENT")
        if i%11==0:x=y=("UNCERTAIN","UNRESOLVED","INSUFFICIENT")
        if i%13==0:x=y=("NOT_MFS","OUT_OF_SCOPE","SUFFICIENT")
        if i%17==0:x=y=("MFS_RELEVANT","UNRESOLVED","SUFFICIENT")
        a.append(dict(zip(FIELDS,(k,*x))));b.append(dict(zip(FIELDS,(k,*y))))
    return a,b

def run():
    sampled,_=synthetic_run()
    a,b=synthetic_reviews(sampled)
    metrics,queue=review_qa(sampled,a,b)
    return dict(status="SYNTHETIC_REVIEW_QA_COMPLETE",synthetic_item_pairs=len(sampled),
        synthetic_initial_decisions=len(a)+len(b),synthetic_adjudication_queue_items=len(queue),
        synthetic_agreement_by_role=metrics,human_decisions=0,gold_labels=0,
        reviewer_independence_verified=False,actual_review_packets_created=False,release_authorized=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        out=checked_output(a.out);s=run()
        out.mkdir(parents=True,exist_ok=False)
        (out/"Phase_27_14_2_Synthetic_Review_QA_Summary.json").write_text(json.dumps(s,indent=2)+"\n")
        print("SYNTHETIC REVIEW QA:",s["synthetic_item_pairs"],"pairs;",s["synthetic_adjudication_queue_items"],"routed for adjudication (artificial).")
    except (OSError,ValueError,KeyError,TypeError) as e:p.error(str(e))
if __name__=="__main__":main()
