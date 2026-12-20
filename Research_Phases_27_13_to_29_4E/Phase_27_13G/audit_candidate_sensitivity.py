"""Aggregate-only selection sensitivity and partition feasibility audit.
No raw messages, links, per-row IDs/hashes, split assignments or model training.
Python 3.10+, no network. Reuses pinned Phase 27.13E input validation.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse,csv,hashlib,json,re,unicodedata,zipfile
from stage_mfs_candidates import CATALOG,PATTERNS,normalize,audit,checked_output

# Prespecified exploratory literal aliases, not a verified provider registry.
ALIASES={
    "bKash":("bkash","b-kash","b kash","বিকাশ"),
    "Nagad":("nagad","নগদ"),
    "Rocket":("rocket","রকেট"),
    "Upay":("upay","উপায়","উপায়"),
    "DBBL":("dbbl","dutch bangla","dutch-bangla","dutchbangla","ডিবিবিএল","ডাচ বাংলা","ডাচ-বাংলা"),
}
MATCHERS={k:re.compile("|".join(re.escape(x) for x in sorted({normalize(v) for v in vs},key=lambda x:(-len(x),x))))
          for k,vs in ALIASES.items()}
SPLITS=("train","validation","test")
SEED="D8.2D.27.13G-v1"
def token_character(ch):
    return bool(ch) and (unicodedata.category(ch)[0] in "LMN" or unicodedata.category(ch)=="Pc")
def boundary_match(regex,s):
    return any(not token_character(s[m.start()-1] if m.start() else "")
               and not token_character(s[m.end()] if m.end()<len(s) else "")
               for m in regex.finditer(s))
def selection(s):
    original={k for k,p in PATTERNS.items() if p.search(s)}
    variant={k for k,p in MATCHERS.items() if boundary_match(p,s)}
    # Union ensures the earlier cohort is preserved; changes are sensitivity only.
    return original,original|variant
def digest_split(key,seed=SEED):
    value=int.from_bytes(hashlib.sha256((seed+"\0"+key).encode("utf-8")).digest()[:8],"big")
    frac=value/(1<<64)
    return "train" if frac<0.70 else ("validation" if frac<0.85 else "test")
def pct(num,den): return round(100*num/den,4) if den else None
def summarize(records):
    strata=defaultdict(lambda:Counter(rows=0,locked_rows=0,expanded_rows=0,expanded_only_rows=0))
    brands=defaultdict(Counter)
    memberships={m:{"rows":0,"exact":set(),"coarse":set()} for m in ("locked","expanded","expanded_only")}
    exact_labels=defaultdict(set);exact_sources=defaultdict(set)
    exact_selected=defaultdict(set);exact_coarse={};coarse_sources=defaultdict(set)
    items=[]
    for r in records:
        orig,expanded=selection(r["exact"])
        if bool(orig)!=r["match"]:raise ValueError("Locked selection mismatch")
        flags={"locked":bool(orig),"expanded":bool(expanded),"expanded_only":bool(expanded) and not orig}
        item={**r,**flags};items.append(item)
        dimensions=[("dataset",r["dataset"]),("source_label",r["dataset"]+"."+r["label"])]
        if "source" in r["meta"]: dimensions.append(("channel",r["dataset"]+"."+r["meta"]["source"]))
        else: dimensions.append(("channel",r["dataset"]+".ABSENT"))
        if "annotation_process" in r["meta"]: dimensions.append(("annotation_process",r["dataset"]+"."+r["meta"]["annotation_process"]))
        else: dimensions.append(("annotation_process",r["dataset"]+".ABSENT"))
        for a,b in dimensions:
            c=strata[a,b];c["rows"]+=1
            for m,flag in flags.items():c[m+"_rows"]+=int(flag)
        for brand in orig:brands[r["dataset"],brand]["locked_rows"]+=1
        for brand in expanded:brands[r["dataset"],brand]["expanded_rows"]+=1
        for brand in expanded-orig:brands[r["dataset"],brand]["added_brand_incidence"]+=1
        key=r["exact"]; exact_coarse[key]=r["coarse"]
        exact_labels[key].add((r["dataset"],r["label"]));exact_sources[key].add(r["dataset"])
        coarse_sources[r["coarse"]].add(r["dataset"])
        for m,flag in flags.items():
            if flag:
                memberships[m]["rows"]+=1;memberships[m]["exact"].add(key);memberships[m]["coarse"].add(r["coarse"])
                exact_selected[key].add(m)
    result={}
    for mode,g in memberships.items():
        result[mode]={"rows":g["rows"],"exact_groups":len(g["exact"]),"coarse_groups":len(g["coarse"]),
            "cross_source_exact_groups":sum(len(exact_sources[k])>1 for k in g["exact"]),
            "within_source_conflicting_exact_groups":sum(any(sum(d==src for d,l in exact_labels[k])>1 for src in exact_sources[k]) for k in g["exact"]),
            "coarse_groups_also_in_other_sources":sum(len(coarse_sources[k])>1 for k in g["coarse"])}
    result["coarse_groups_shared_locked_and_expanded_only"]=len(memberships["locked"]["coarse"] & memberships["expanded_only"]["coarse"])
    result["expanded_only_exact_overlap_with_locked"]=len(memberships["locked"]["exact"] & memberships["expanded_only"]["exact"])
    return items,result,[{"dimension":a,"stratum":b,**dict(c),
       "locked_rate_pct":pct(c["locked_rows"],c["rows"]),"expanded_rate_pct":pct(c["expanded_rows"],c["rows"])}
       for (a,b),c in sorted(strata.items())],[
       {"dataset":d,"brand":b,"locked_rows":c["locked_rows"],"expanded_rows":c["expanded_rows"],
        "added_brand_incidence":c["added_brand_incidence"]} for (d,b),c in sorted(brands.items())]
def partition_audit(items,strategy,seed=SEED):
    e=defaultdict(set);c=defaultdict(set);sel_e={"locked":defaultdict(set),"expanded":defaultdict(set)}
    sel_c={"locked":defaultdict(set),"expanded":defaultdict(set)}
    counts=defaultdict(Counter)
    for r in items:
        if strategy=="row_random": key=r["dataset"]+"\0"+str(r["row"])
        elif strategy=="exact_group": key=r["exact"]
        elif strategy=="coarse_group": key=r["coarse"]
        else:raise ValueError("Unknown partition strategy")
        s=digest_split(key,seed);e[r["exact"]].add(s);c[r["coarse"]].add(s)
        cc=counts[r["dataset"],r["label"],s];cc["rows"]+=1
        for k in ("locked","expanded"):
            if r[k]:
                cc[k+"_rows"]+=1;sel_e[k][r["exact"]].add(s);sel_c[k][r["coarse"]].add(s)
    def shared(m):return sum(len(s)>1 for s in m.values())
    return {"strategy":strategy,"target_ratio":"70/15/15 hash buckets; realized proportions vary",
        "full_nonblank_rows":len(items),"full_exact_groups":len(e),"full_coarse_groups":len(c),
        "full_exact_groups_crossing_partitions":shared(e),"full_coarse_groups_crossing_partitions":shared(c),
        "candidate_crossings":{k:{"exact_groups":len(sel_e[k]),"coarse_groups":len(sel_c[k]),
          "exact_crossing":shared(sel_e[k]),"coarse_crossing":shared(sel_c[k])} for k in sel_e},
        "source_label_partition_counts":[{"dataset":d,"source_label":l,"partition":s,"rows":v["rows"],
              "locked_candidate_rows":v["locked_rows"],"expanded_candidate_rows":v["expanded_rows"]}
              for (d,l,s),v in sorted(counts.items())]}
def run(root,out,catalog=CATALOG,expected_locked=(441,438,361)):
    out=checked_output(out)
    reports={};records=[]
    for name,spec in catalog.items():
        try:rep,rec=audit(root,name,spec)
        except (OSError,ValueError,UnicodeError,csv.Error,zipfile.BadZipFile) as exc:
            rep={"dataset":name,"status":"AUDIT_ERROR","error_type":type(exc).__name__};rec=[]
        reports[name]={"status":rep["status"],"canonical_csv_sha256":rep.get("canonical_csv_sha256"),
                       "total_rows":rep.get("rows"),"nonblank_rows":len(rec)}
        records.extend(rec)
    good=all(r["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" for r in reports.values())
    report={"phase":"D8.2D.27.13G","classification":"RESTRICTED_INTERNAL","input_checks":reports,
            "seed":SEED,"status":"INPUT_GATE_BLOCKED","human_review_deferred":True,
            "gold_labels":0,"detection_metrics":0,"model_training":False,"release_authorized":False}
    if good:
        items,sens,strata,brands=summarize(records)
        g=sens["locked"]
        if (g["rows"],g["exact_groups"],g["coarse_groups"])==expected_locked:
            report.update(status="AGGREGATE_AUDIT_COMPLETE",selection_sensitivity=sens,
                selection_strata=strata,brand_incidences=brands,
                partition_simulations=[partition_audit(items,s) for s in ("row_random","exact_group","coarse_group")],
                caveat="Synthetic hash partitions of existing source data for leakage feasibility, not a frozen benchmark or temporal split. Keyword estimates are not truth labels.")
        else:report.update(status="LOCKED_FRAME_MISMATCH",observed_locked_counts=g)
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_27_13G_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True);p.add_argument("--out",required=True)
    a=p.parse_args()
    try:r=run(a.root,a.out)
    except ValueError as e:p.error(str(e))
    print(json.dumps(r,indent=2))
    return 0 if r["status"]=="AGGREGATE_AUDIT_COMPLETE" else 3
if __name__=="__main__":raise SystemExit(main())
