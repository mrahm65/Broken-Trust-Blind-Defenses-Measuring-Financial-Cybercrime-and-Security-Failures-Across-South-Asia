"""Phase 27.13J: offline aggregate-only template grouping sensitivity.
No text, template strings, URLs, row IDs, group hashes or assignments exported.
Python 3.10+; standard library; no network.
"""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from stage_mfs_candidates import CATALOG, audit, checked_output, family
from audit_candidate_sensitivity import summarize, digest_split, SPLITS, SEED

FRAME = (10806, 10781, 7326, 441, 438, 361, 452, 449, 370)
CSV_SHA = {
    "FSD": "58ec802e4de8768643e3be0badbaedb3ae5017a273e8f3898e72f6a29cbc96ad",
    "BTTC": "87367f60706f3179ab49a10eb4904b53bcbd7ecf9695e5549862fe307a43ab79",
}
DOMINANT = ("BTTC", "ham", 2174)
MODES = ("reference", "typed_both", "preserve_urls", "preserve_numbers",
         "preserve_digit_lengths", "exact")
VIEWS = ("all", "locked", "expanded")
TOKEN = re.compile(r"(?P<url>\b(?:https?://|www\.)\S+)|(?P<digits>\d+)")
DESIGN = {
    "reference": "Unchanged Phase H family key",
    "typed_both": "Typed URL and digit tokens; keep literal spans and spacing",
    "preserve_urls": "Typed digits outside URLs only; retain complete URL spans",
    "preserve_numbers": "Typed URL tokens only; retain digit runs outside URLs",
    "preserve_digit_lengths": "Typed URL tokens; typed digit runs with their length",
    "exact": "Unchanged Phase E NFKC/casefold/whitespace exact key",
}

def token_key(s, mode):
    """A collision-resistant typed representation. All values stay in memory."""
    parts = []
    pos = 0
    for m in TOKEN.finditer(s):
        if m.start() > pos:
            parts.append(("literal", s[pos:m.start()]))
        value = m.group()
        if m.lastgroup == "url":
            parts.append(("literal_url", value) if mode == "preserve_urls" else ("URL",))
        elif mode == "preserve_numbers":
            parts.append(("literal_digits", value))
        elif mode == "preserve_digit_lengths":
            parts.append(("DIGITS", len(value)))
        else:
            parts.append(("DIGITS",))
        pos = m.end()
    if pos < len(s):
        parts.append(("literal", s[pos:]))
    return tuple(parts)

def key_for(r, mode):
    # Nest all alternatives under H's key: no new reference-group merges.
    parent = r["coarse"]
    if mode == "reference":
        return (parent,)
    if mode == "exact":
        return (parent, r["exact"])
    if mode not in MODES:
        raise ValueError("Unknown grouping rule")
    return (parent, token_key(r["exact"], mode))

def pairs(n):
    return n*(n-1)//2

def pct(n, d):
    return round(100*n/d, 4) if d else None

def view_rows(items, view):
    return items if view == "all" else [r for r in items if r[view]]

def characterize(items, mode):
    groups = defaultdict(list)
    parents = defaultdict(set)
    exact_keys = defaultdict(set)
    reference_groups = defaultdict(list)
    for r in items:
        k = key_for(r, mode)
        groups[k].append(r)
        parents[r["coarse"]].add(k)
        exact_keys[r["exact"]].add(k)
        reference_groups[r["coarse"]].append(r)
    if any(len(v) != 1 for v in exact_keys.values()):
        raise ValueError("Exact duplicate integrity violated")
    sizes = [len(rr) for rr in groups.values()]
    old_pairs = sum(pairs(len(rr)) for rr in reference_groups.values())
    new_pairs = sum(pairs(n) for n in sizes)
    distinct_exact_pairs = sum(pairs(n) for n in Counter(r["exact"] for r in items).values())
    def conflict(rr):
        labels = defaultdict(set)
        for r in rr:
            labels[r["dataset"]].add(r["label"])
        return any(len(v)>1 for v in labels.values())
    return {
        "rows": len(items),
        "groups": len(groups),
        "distinct_exact_keys": len(exact_keys),
        "largest_group_rows": max(sizes, default=0),
        "largest_group_pct": pct(max(sizes, default=0), len(items)),
        "singleton_groups": sum(n==1 for n in sizes),
        "groups_with_multiple_exact_keys": sum(len({r["exact"] for r in rr})>1 for rr in groups.values()),
        "groups_shared_across_sources": sum(len({r["dataset"] for r in rr})>1 for rr in groups.values()),
        "groups_with_within_source_label_mixing": sum(conflict(rr) for rr in groups.values()),
        "reference_groups_split_structurally": sum(len(v)>1 for v in parents.values()),
        "reference_within_group_row_pairs": old_pairs,
        "variant_within_group_row_pairs": new_pairs,
        "exact_duplicate_row_pairs": distinct_exact_pairs,
        "reference_pairs_separated": old_pairs-new_pairs,
        "reference_pairs_separated_pct": pct(old_pairs-new_pairs,old_pairs),
        "variant_pairs_between_distinct_exact_keys": new_pairs-distinct_exact_pairs,
    }

def partition_simulation(items, mode):
    """Hash buckets for sensitivity, not Phase H optimized assignments."""
    e, old, variant = defaultdict(set), defaultdict(set), defaultdict(set)
    sizes = Counter()
    for r in items:
        k = key_for(r,mode)
        # Reference reproduces Phase G/H baseline hash, alternatives do not.
        serial = k[0] if mode == "reference" else json.dumps(k,ensure_ascii=False,separators=(",",":"))
        split = digest_split(serial, SEED)
        sizes[split]+=1
        e[r["exact"]].add(split)
        old[r["coarse"]].add(split)
        variant[k].add(split)
    def crossing(d):
        return sum(len(v)>1 for v in d.values())
    result = {"partition_rows": {s:sizes[s] for s in SPLITS},
              "exact_groups_crossing":crossing(e), "variant_groups_crossing":crossing(variant),
              "reference_groups_crossing":crossing(old)}
    if result["exact_groups_crossing"] or result["variant_groups_crossing"]:
        raise ValueError("Partition invariant failed")
    return result

def stratum_summary(items, mode):
    strata = defaultdict(Counter)
    for r in items:
        strata[(r["dataset"],r["label"])][key_for(r,mode)]+=1
    return [{"dataset":d,"source_label":l,"rows":sum(c.values()),"groups":len(c),
             "largest_group_rows":max(c.values()),"largest_group_pct":pct(max(c.values()),sum(c.values())),
             "three_nonempty_partitions_necessary_condition":len(c)>=3}
            for (d,l),c in sorted(strata.items())]

def dominant_group(items, dataset, label):
    counts = Counter(r["coarse"] for r in items if r["dataset"]==dataset and r["label"]==label)
    largest = max(counts.values(),default=0)
    ties = [k for k,v in counts.items() if v==largest]
    info = {"target_dataset":dataset,"target_source_label":label,"target_stratum_rows":sum(counts.values()),
            "maximum_reference_key_stratum_rows":largest,"tied_maxima":len(ties),
            "maximum_share_of_stratum_pct":pct(largest,sum(counts.values()))}
    return info, ([r for r in items if r["coarse"]==ties[0]] if len(ties)==1 else [])

def profile_dominant(rows):
    tokens = Counter()
    by_label = Counter((r["dataset"],r["label"]) for r in rows)
    by_meta = defaultdict(Counter)
    for r in rows:
        kinds = {m.lastgroup for m in TOKEN.finditer(r["exact"])}
        tokens["rows_with_url"] += int("url" in kinds)
        tokens["rows_with_digits_outside_url"] += int("digits" in kinds)
        tokens["rows_with_both"] += int(kinds=={"url","digits"})
        tokens["rows_with_neither"] += int(not kinds)
        for field in ("source","annotation_process"):
            # Values supplied by pinned allow-list sanitizer.
            by_meta[(r["dataset"],field)][r.get("meta",{}).get(field,"ABSENT")]+=1
    return {"rows":len(rows),"exact_keys":len({r["exact"] for r in rows}),
            "largest_exact_key_rows":max(Counter(r["exact"] for r in rows).values()),
            "source_label_counts":[{"dataset":d,"source_label":l,"rows":n} for (d,l),n in sorted(by_label.items())],
            "safe_metadata_counts":[{"dataset":d,"field":f,"counts":dict(sorted(c.items()))}
                                    for (d,f),c in sorted(by_meta.items())],
            "locked_rows":sum(r["locked"] for r in rows),
            "expanded_rows":sum(r["expanded"] for r in rows),
            "masking_token_presence":dict(tokens),
            "grouping_sensitivity":[{"rule":m,**characterize(rows,m)} for m in MODES]}

def analyze(items, dominant, target_dataset="BTTC", target_label="ham"):
    results=[]
    for m in MODES:
        for v in VIEWS:
            selected=view_rows(items,v)
            results.append({"rule":m,"view":v,**characterize(selected,m),
                            "hash_partition_sensitivity":partition_simulation(selected,m),
                            "source_label_support":stratum_summary(selected,m)})
    target_rows=[r for r in dominant if r["dataset"]==target_dataset and r["label"]==target_label]
    return {"rules":DESIGN,"views":list(VIEWS),"dominant_group":profile_dominant(dominant),
            "dominant_target_stratum_sensitivity":[{"rule":m,**characterize(target_rows,m)} for m in MODES],
            "full_and_candidate_sensitivity":results,
            "interpretation":"Alternative rules refine Phase H; separation is not evidence of semantic independence."}

def run(root,out,catalog=CATALOG,expected_frame=FRAME,expected_csv=CSV_SHA,target=DOMINANT):
    out=checked_output(out)
    if not catalog:
        raise ValueError("Empty input catalog")
    recs=[]; checks={}
    for name,spec in catalog.items():
        try:
            rep,rr=audit(root,name,spec)
        except (OSError,ValueError,UnicodeError,csv.Error,zipfile.BadZipFile) as exc:
            rep={"status":"AUDIT_ERROR","error_type":type(exc).__name__};rr=[]
        digest=rep.get("canonical_csv_sha256")
        checks[name]={"status":rep["status"],"canonical_csv_sha256":digest,
                      "canonical_sha256_match":bool(digest) and digest==expected_csv.get(name)}
        recs.extend(rr)
    report={"phase":"D8.2D.27.13J","classification":"RESTRICTED_INTERNAL",
            "status":"INPUT_GATE_BLOCKED","input_checks":checks,"human_review_deferred":True,
            "gold_labels":0,"model_training":False,"detection_metrics":0,"release_authorized":False}
    if all(c["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" and c["canonical_sha256_match"] for c in checks.values()):
        items,sens,_,_=summarize(recs)
        observed=(len(items),len({r["exact"] for r in items}),len({r["coarse"] for r in items}),
                  sens["locked"]["rows"],sens["locked"]["exact_groups"],sens["locked"]["coarse_groups"],
                  sens["expanded"]["rows"],sens["expanded"]["exact_groups"],sens["expanded"]["coarse_groups"])
        report["prior_frame_counts_match"]=observed==expected_frame
        report["observed_frame_counts"]=observed
        if observed!=expected_frame:
            report["status"]="PRIOR_FRAME_MISMATCH"
        elif any(r["coarse"]!=family(r["exact"]) for r in items):
            report["status"]="REFERENCE_RULE_MISMATCH"
        else:
            info,rows=dominant_group(items,*target[:2])
            report["dominant_reference_gate"]=info
            if info["maximum_reference_key_stratum_rows"]!=target[2] or info["tied_maxima"]!=1:
                report["status"]="DOMINANT_GROUP_GATE_BLOCKED"
            else:
                report.update(status="AGGREGATE_TEMPLATE_SENSITIVITY_COMPLETE",analysis=analyze(items,rows,*target[:2]))
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_27_13J_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    try:
        r=run(args.root,args.out)
    except ValueError as exc:
        p.error(str(exc))
    print("STATUS:",r["status"])
    if "analysis" in r:
        d=r["analysis"]["dominant_group"]
        print("Dominant reference gate:",json.dumps(r["dominant_reference_gate"],indent=2))
        print("Dominant complete group rows:",d["rows"],"| Distinct exact keys:",d["exact_keys"])
        print("Source labels:",json.dumps(d["source_label_counts"]))
        print("Mask presence:",json.dumps(d["masking_token_presence"]))
        for x in d["grouping_sensitivity"]:
            print(x["rule"],"| groups:",x["groups"],"| largest:",x["largest_group_rows"],
                  "| reference pairs separated %:",x["reference_pairs_separated_pct"])
        print("Full-corpus and candidate grouping and hash-crossing sensitivity:")
        for x in r["analysis"]["full_and_candidate_sensitivity"]:
            print(x["rule"],x["view"],"| groups:",x["groups"],"| largest:",x["largest_group_rows"],
                  "| reference crossings:",x["hash_partition_sensitivity"]["reference_groups_crossing"])
    else:
        print(json.dumps(r,indent=2))
    print("Aggregate JSON:",Path(args.out)/"Phase_27_13J_Aggregate.json")
    print("No raw text, labels from independent reviewers, detection metrics or public release.")
    return 0 if r["status"]=="AGGREGATE_TEMPLATE_SENSITIVITY_COMPLETE" else 3
if __name__=="__main__":
    raise SystemExit(main())
