"""Phase 27.13E: offline source-aware candidate staging. Python 3.10+.
Default: aggregate only. No message contents, URLs, or message hashes exported.
"""
from collections import Counter, defaultdict
from pathlib import Path
import argparse, csv, hashlib, io, json, re, secrets, unicodedata, zipfile

CATALOG = {
    "FSD": {
        "archive": "4. Financial Scams Detection Dataset V2.zip",
        "sha256": "dbe43d04af4170c4c48ba5a0f998020db323da8f9caf3c1247ecdb5b78d9b4b8",
        "member": "Financial scams detection dataset/Financial scams detection dataset.csv",
        "publisher": "https://doi.org/10.17632/znsk27yk3h.2",
        "labels": {"ham": 213, "scam": 310}, "brands": {"ham": 8, "scam": 2},
        "exact_groups": 519, "metadata": ["source", "source_type", "annotation_process", "date", "timestamp", "collected_at"],
    },
    "BTTC": {
        "archive": "6. BTTC - A Bangla Tri-class Text Corpus for Spam, Ha.zip",
        "sha256": "9b9a2d1413e039900f8586bf5f9076e1b1749f06e7cfa8fbe4bef72625ec13fa",
        "member": "BTTC - A Bangla Tri-class Text Corpus for Spam, Ha/BTTC.csv",
        "publisher": "https://doi.org/10.17632/5wrm959d6f.1",
        "labels": {"ham": 3904, "promo": 3695, "spam": 2684},
        "brands": {"ham": 17, "promo": 295, "spam": 119},
        "exact_groups": 10262, "metadata": ["source", "source_type", "annotation_process", "date", "timestamp", "collected_at"],
    },
}
# Exact same selection / normalization as the Phase 27.13C audit.
PATTERNS = {k: re.compile(v) for k,v in {
    "bKash":r"\b(?:b[\s-]?kash|\u09ac\u09bf\u0995\u09be\u09b6)\b",
    "Nagad":r"\b(?:nagad|\u09a8\u0997\u09a6)\b",
    "Rocket":r"\b(?:rocket|\u09b0\u0995\u09c7\u099f)\b",
    "Upay":r"\b(?:upay|\u0989\u09aa\u09af\u09bc)\b",
    "DBBL":r"\b(?:dbbl|dutch[\s-]*bangla)\b",
}.items()}
TEXT_FIELDS = ("text_bn","text","message","sms","content")
SAFE_VALUES = {
    "source": {"sms","telegram","email","chat","messenger"},
    "source_type": {"sms","telegram","email","chat","messenger"},
    "annotation_process": {"manual","annotator-reviewed"},
}
def normalize(s):
    return " ".join(unicodedata.normalize("NFKC",s or "").casefold().split())
def family(s):
    s=re.sub(r"\b(?:https?://|www\.)\S+"," URLTOKEN ",s)
    s=re.sub(r"\d+"," NUMTOKEN ",s)
    return " ".join(s.split())
def sha_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def meta_value(key, value):
    val=normalize(value)
    if not val: return "MISSING"
    return val if val in SAFE_VALUES.get(key,set()) else "PRESENT_OTHER_NOT_EXPORTED"
def checked_output(path):
    out=Path(path).expanduser().resolve()
    if out.exists(): raise ValueError("Choose a new output directory.")
    if any((p/".git").exists() for p in (out,*out.parents)):
        raise ValueError("Output must be outside Git checkouts.")
    return out
def audit(root,name,spec,publisher_csv=None):
    report={"dataset":name,"archive":spec["archive"],"archive_expected_sha256":spec["sha256"],
            "source_publisher_reference":spec["publisher"],"publisher_byte_comparison":"NOT_PROVIDED"}
    p=Path(root)/spec["archive"]
    if not p.is_file(): return {**report,"status":"ARCHIVE_MISSING"},[]
    report["archive_actual_sha256"]=sha_file(p)
    if report["archive_actual_sha256"]!=spec["sha256"]:
        return {**report,"status":"ARCHIVE_HASH_MISMATCH_NOT_PARSED"},[]
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None:
            return {**report,"status":"CRC_FAIL"},[]
        if z.namelist().count(spec["member"])!=1:
            return {**report,"status":"CANONICAL_MEMBER_MISSING_OR_AMBIGUOUS"},[]
        raw=z.read(spec["member"])
    report["canonical_csv_sha256"]=hashlib.sha256(raw).hexdigest()
    report["canonical_csv_bytes"]=len(raw)
    if publisher_csv is not None:
        if not Path(publisher_csv).is_file():
            report["publisher_byte_comparison"]="REFERENCE_FILE_NOT_FOUND"
        else:
            report["supplied_reference_sha256"]=sha_file(publisher_csv)
            report["publisher_byte_comparison"]=("BYTE_MATCH_TO_USER_SUPPLIED_REFERENCE_ORIGIN_UNVERIFIED"
                if report["supplied_reference_sha256"]==report["canonical_csv_sha256"]
                else "BYTE_MISMATCH_REQUIRES_LINEAGE_REVIEW")
    counts=Counter(); brands=Counter(); groups=defaultdict(set); records=[]
    columns_by_safe_metadata=defaultdict(Counter)
    with io.StringIO(raw.decode("utf-8-sig"),newline="") as f:
        reader=csv.DictReader(f)
        fields=reader.fieldnames or []
        lookup={k.casefold():k for k in fields}
        if len(lookup)!=len(fields): return {**report,"status":"DUPLICATE_COLUMNS"},[]
        txtcol=next((lookup[x] for x in TEXT_FIELDS if x in lookup),None)
        if not txtcol or "label" not in lookup: return {**report,"status":"REQUIRED_COLUMN_MISSING"},[]
        active=[k for k in spec["metadata"] if k in lookup]
        report["present_metadata_fields"]=active
        report["absent_metadata_fields"]=[k for k in spec["metadata"] if k not in lookup]
        for i,row in enumerate(reader,1):
            if None in row or any(v is None for v in row.values()):
                return {**report,"status":"MALFORMED_CSV_ROW"},[]
            label=normalize(row[lookup["label"]])
            if label not in spec["labels"]: return {**report,"status":"UNEXPECTED_SOURCE_LABEL"},[]
            counts[label]+=1
            normalized=normalize(row[txtcol])
            meta={k:meta_value(k,row[lookup[k]]) for k in active}
            for k,v in meta.items(): columns_by_safe_metadata[k][v]+=1
            if not normalized: continue
            matched=[k for k,patt in PATTERNS.items() if patt.search(normalized)]
            if matched: brands[label]+=1
            groups[normalized].add(label)
            records.append({"dataset":name,"row":i,"label":label,"exact":normalized,
                "coarse":family(normalized),"match":bool(matched),"meta":meta})
    expected={k:brands[k] for k in counts}
    consistent=(dict(counts)==spec["labels"] and expected==spec["brands"] and len(groups)==spec["exact_groups"])
    report.update({"status":"LOCAL_PHASE_27_13C_COUNTS_MATCH" if consistent else "PRIOR_COUNTS_MISMATCH",
         "rows":sum(counts.values()),"label_rows":dict(counts),
         "brand_rows":sum(brands.values()),"brand_rows_by_source_label":expected,
         "exact_normalized_groups":len(groups),"exact_groups_with_conflicting_source_labels":sum(len(v)>1 for v in groups.values()),
         "metadata_counts":{k:dict(v) for k,v in columns_by_safe_metadata.items()},
         "authenticity":"SOURCE_REPORTED_NOT_INDEPENDENTLY_VERIFIED",
         "collection_time":"UNKNOWN_UNLESS_SEPARATELY_VERIFIED"})
    return report,records if consistent else []

def group_candidates(records):
    exact=defaultdict(list); coarse=defaultdict(set)
    for row in records:
        exact[row["exact"]].append(row)
        coarse[row["coarse"]].add(row["exact"])
    candidates=[(k,rr) for k,rr in exact.items() if any(r["match"] for r in rr)]
    def disposition(rr):
        if len({r["dataset"] for r in rr})>1: return "QUARANTINE_CROSS_SOURCE"
        if len({r["label"] for r in rr})>1: return "QUARANTINE_LABEL_CONFLICT"
        return "PROVISIONAL_NOT_GOLD"
    summary={
        "candidate_rows":sum(sum(r["match"] for r in rr) for _,rr in candidates),
        "candidate_exact_groups":len(candidates),
        "candidate_coarse_groups":len({rr[0]["coarse"] for _,rr in candidates}),
        "dispositions_by_exact_group":dict(Counter(disposition(rr) for _,rr in candidates)),
        "full_corpus_cross_source_exact_groups":sum(len({r["dataset"] for r in rr})>1 for rr in exact.values()),
        "coarse_groups_with_multiple_exact_groups":sum(len(v)>1 for v in coarse.values()),
        "cross_source_coarse_groups":sum(len({r["dataset"] for key in keys for r in exact[key]})>1 for keys in coarse.values()),
        "candidate_metadata_counts":{},
    }
    metas=defaultdict(Counter)
    for _,rr in candidates:
        for r in rr:
            if r["match"]:
                for k,v in r["meta"].items():
                    metas[r["dataset"]+"."+k][v]+=1
    summary["candidate_metadata_counts"]={k:dict(v) for k,v in metas.items()}
    return candidates,summary,disposition

def write_private_locators(out,candidates,disposition):
    # Opaque IDs are deliberately per run. Map and source labels are custodian-only.
    coarse_ids={}
    with (out/"PRIVATE_Custodian_Candidate_Locators.csv").open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["candidate_group_id","coarse_sensitivity_group_id","dataset","data_row_ordinal_1_based",
                    "source_label","source_channel","annotation_process","group_disposition"])
        for _,rr in candidates:
            gid=secrets.token_hex(16)
            coarse_id=coarse_ids.setdefault(rr[0]["coarse"],secrets.token_hex(16))
            for r in rr:
                w.writerow([gid,coarse_id,r["dataset"],r["row"],r["label"],
                            r["meta"].get("source",r["meta"].get("source_type","ABSENT")),
                            r["meta"].get("annotation_process","ABSENT"),disposition(rr)])
    return "PRIVATE_LOCATORS_CREATED_NOT_REVIEW_PACKETS"

def run(root,out,publisher_refs=None,stage=False,rights_ref="",attested=False,catalog=CATALOG):
    if stage and not (attested and rights_ref.strip()):
        raise ValueError("Private staging requires real local authorization and its record reference.")
    out=checked_output(out)
    reports={}; rows=[]
    for name,spec in catalog.items():
        try:
            rep,rec=audit(root,name,spec,(publisher_refs or {}).get(name))
        except (OSError,UnicodeError,csv.Error,zipfile.BadZipFile,ValueError) as e:
            rep={"dataset":name,"status":"AUDIT_ERROR","error_type":type(e).__name__};rec=[]
        reports[name]=rep;rows.extend(rec)
    ok=all(r["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" for r in reports.values())
    report={"phase":"D8.2D.27.13E","classification":"RESTRICTED_INTERNAL","dataset_results":reports,
            "candidate_groups":None,"local_counts_reconciled":ok,
            "independent_publisher_identity_verified":False,"rights_clearance_independently_verified":False,
            "independent_gold_labels":0,"human_review_packets_created":False,
            "metrics":0,"release_authorized":False,"private_staging":"NOT_REQUESTED"}
    out.mkdir(parents=True,exist_ok=False)
    if ok:
        candidates,summary,disposition=group_candidates(rows)
        report["candidate_groups"]=summary
        if stage:
            report["private_staging"]=write_private_locators(out,candidates,disposition)
            # Authorization reference may be sensitive; never include in aggregate.
            (out/"PRIVATE_Authorization_Reference.txt").write_text(rights_ref+"\n",encoding="utf-8")
    elif stage: report["private_staging"]="BLOCKED_LOCAL_COUNT_OR_INTEGRITY_FAILURE"
    (out/"Phase_27_13E_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True);p.add_argument("--out",required=True)
    p.add_argument("--fsd-publisher-csv");p.add_argument("--bttc-publisher-csv")
    p.add_argument("--stage-private",action="store_true");p.add_argument("--rights-ref",default="")
    p.add_argument("--attest-authorized",action="store_true")
    a=p.parse_args()
    try:
        r=run(a.root,a.out,{"FSD":a.fsd_publisher_csv,"BTTC":a.bttc_publisher_csv},
              a.stage_private,a.rights_ref,a.attest_authorized)
    except ValueError as e: p.error(str(e))
    print(json.dumps(r,indent=2))
    print("No raw text, human labels, detection metrics, or public release authorization.")
    return 0 if r["local_counts_reconciled"] else 3
if __name__=="__main__": raise SystemExit(main())
