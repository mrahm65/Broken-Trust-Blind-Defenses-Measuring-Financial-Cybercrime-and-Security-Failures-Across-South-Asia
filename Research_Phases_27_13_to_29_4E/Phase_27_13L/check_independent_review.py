"""Offline schema/agreement QA for two independently completed reviewer CSVs.
Never creates gold labels, assigns reviewer identities, loads raw evidence or uploads.
"""
import argparse, csv, json
from collections import Counter
from pathlib import Path
import re

RELEVANCE={"MFS_RELEVANT","NOT_MFS","UNCERTAIN"}
INTENT={"SCAM_INDICATED","NON_SCAM_INDICATED","UNRESOLVED","OUT_OF_SCOPE"}
EXPECTED={"candidate_id","mfs_relevance","message_intent"}
def read_ids(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        if r.fieldnames!=["candidate_id"]: raise ValueError("ID register must contain candidate_id only")
        ids=set()
        for row in r:
            k=row.get("candidate_id","")
            if None in row or not isinstance(k,str) or not re.fullmatch(r"[0-9a-f]{32}",k) or k in ids:
                raise ValueError("Malformed or duplicate opaque ID in register")
            ids.add(k)
        if not ids: raise ValueError("Empty register: not an executed review")
        return ids
def read_review(path,ids):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        if len(r.fieldnames or [])!=3 or set(r.fieldnames or [])!=EXPECTED:
            raise ValueError("Use three specified columns; exclude raw evidence, source labels and notes")
        rows={}
        for row in r:
            k=row.get("candidate_id",""); rel=row.get("mfs_relevance"); intent=row.get("message_intent")
            if None in row or k not in ids or k in rows: raise ValueError("Unknown or duplicate ID")
            if rel not in RELEVANCE or intent not in INTENT: raise ValueError("Missing or invalid review category")
            if (rel=="NOT_MFS")!=(intent=="OUT_OF_SCOPE") or (rel=="UNCERTAIN" and intent!="UNRESOLVED"):
                raise ValueError("Inconsistent relevance/intent: consult codebook")
            rows[k]=(rel,intent)
        if set(rows)!=ids: raise ValueError("Review incomplete: no complete paired review result")
        return rows
def agreement(a,b):
    n=len(a)
    ca=Counter(a);cb=Counter(b)
    agree=sum(x==y for x,y in zip(a,b));p=agree/n
    chance=sum(ca[k]*cb[k] for k in ca.keys()|cb.keys())/(n*n)
    return {"paired_reviews":n,"agreements":agree,"disagreements":n-agree,
            "percent_agreement":round(100*p,4),"cohens_kappa":round((p-chance)/(1-chance),6) if chance!=1 else None}
def run(register,review_a,review_b):
    if Path(review_a).resolve()==Path(review_b).resolve():raise ValueError("Provide distinct reviewer files")
    ids=read_ids(register); a=read_review(review_a,ids); b=read_review(review_b,ids); order=sorted(ids)
    rel=agreement([a[k][0] for k in order],[b[k][0] for k in order])
    intent=agreement([a[k][1] for k in order],[b[k][1] for k in order])
    # Intent comparison is conditional on both reviewers classifying MFS relevance.
    eligible=[k for k in order if a[k][0]==b[k][0]=="MFS_RELEVANT"]
    cond=agreement([a[k][1] for k in eligible],[b[k][1] for k in eligible]) if eligible else None
    return {"phase":"D8.2D.27.13F","paired_ids":len(order),
            "mfs_relevance_agreement":rel,"joint_intent_agreement_all_ids":intent,
            "intent_agreement_both_MFS_relevant":cond,
            "pairs_needing_adjudication":sum(a[k]!=b[k] for k in order),
            "reviewer_independence_verified_by_software":False,"candidate_gold_labels_created":0,
            "experimental_detection_metrics":0,"public_release_authorized":False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ids",required=True);p.add_argument("--reviewer-a",required=True);p.add_argument("--reviewer-b",required=True)
    a=p.parse_args()
    try:r=run(a.ids,a.reviewer_a,a.reviewer_b)
    except (OSError,ValueError,csv.Error) as e: p.error(str(e))
    print(json.dumps(r,indent=2))
if __name__=="__main__":main()
