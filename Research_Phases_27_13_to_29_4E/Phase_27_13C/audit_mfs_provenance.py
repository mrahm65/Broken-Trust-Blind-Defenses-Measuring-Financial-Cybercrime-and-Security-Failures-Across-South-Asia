"""Phase 27.13C: Offline aggregate provenance and group-leakage audit.
No network access, no raw text output; optional custodian-only sample locators.
Python 3.10+ standard library.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
from itertools import combinations
import zipfile

CATALOG = {
 "FSD": ("4. Financial Scams Detection Dataset V2.zip","dbe43d04af4170c4c48ba5a0f998020db323da8f9caf3c1247ecdb5b78d9b4b8",
         "Financial scams detection dataset/Financial scams detection dataset.csv"),
 "BTTC": ("6. BTTC - A Bangla Tri-class Text Corpus for Spam, Ha.zip","9b9a2d1413e039900f8586bf5f9076e1b1749f06e7cfa8fbe4bef72625ec13fa",
          "BTTC - A Bangla Tri-class Text Corpus for Spam, Ha/BTTC.csv"),
 "BengaliSMS": ("7. bengali-sms-smishing-dataset.zip","5ee4ac4325536b5a11c4f5dad3f37c213445889cac4d01a67a0933e571437bda",
                 "bengali-sms-smishing-dataset/csv/full_dataset.csv"),
 "Bangalabarta": ("8. Bangalabarta V3.zip","2f50ee93af46d5d331825189ab34e253b5b4783f024bc945d22042a1ba10f37d",
                   "banglabarta_clean/bangla_sms_clean.csv"),
 "BanglaPhish": ("9. BanglaPhish-2026.zip","744c3c58171ecb663800dc22bbd29c8e1a9f1be92a068c23fe2d27c5f107e0a6",
                 "9_BanglaPhish-2026/BanglaPhish-2026_v1.0_MASTER.csv"),
 "Dismislab": ("25. Dismislab_Financial_Scam_Investigations.zip","e06101a604d1a366ab70c40e1db7ade1dc4dfb00d268cf73a61fdf2d212c3fa0",None)
}
# Previous phase's exact patterns; preserve comparability before improving aliases.
PATTERNS = {k:re.compile(v) for k,v in {
 "bKash":r"\b(?:b[\s-]?kash|\u09ac\u09bf\u0995\u09be\u09b6)\b",
 "Nagad":r"\b(?:nagad|\u09a8\u0997\u09a6)\b",
 "Rocket":r"\b(?:rocket|\u09b0\u0995\u09c7\u099f)\b",
 "Upay":r"\b(?:upay|\u0989\u09aa\u09be\u09af\u09bc)\b",
 "DBBL":r"\b(?:dbbl|dutch[\s-]*bangla)\b",
}.items()}
LABELS = {"scam","ham","promo","spam","smish","normal","legitimate"}
# Only predefined metadata values are printed; arbitrary provenance text is not exported.
META_COLUMNS={"source","source_type","annotation_process","domain","domain_id","subcategory",
              "split","benchmark_split","sample_id","dataset_name","version","timestamp","date",
              "created_at","collected_at","source_url","license","language","lang"}
SAFE_METADATA={"sms","telegram","banglish","bengali","codemix","english","synthetic","real",
               "annotator-reviewed","manual","train","test","validation","email","app notification",
               "facebook post","messenger","web portal notice","push notification","website text",
               "facebook_message","website_text","website notice"}
TEXT_FIELDS=("text_bn","text","message","sms","content")

def sha_file(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()

def htext(s):
    return hashlib.sha256(s.encode("utf8")).hexdigest()

def normalize(s):
    return " ".join(unicodedata.normalize("NFKC",s or "").casefold().split())

def family(s):
    # Coarse sensitivity analysis, NOT a ground-truth translation/campaign grouping.
    s=re.sub(r"\b(?:https?://|www\.)\S+", " URLTOKEN ",s)
    s=re.sub(r"\d+", " NUMTOKEN ",s)
    return " ".join(s.split())

def label_value(s):
    v=(s or "").strip().casefold()
    return v if v in LABELS else "OTHER_OR_MISSING"

def private_output(path):
    out=Path(path).expanduser().resolve()
    if any((x/".git").exists() for x in (out,*out.parents)):
        raise ValueError("Output directory must be outside Git checkouts")
    if out.exists():
        raise FileExistsError("Output exists; choose a fresh private output directory")
    return out

def inspect_member(z, member):
    rows=0; blank=0; labels=Counter(); brandrows=Counter(); bran_inc=Counter()
    exact=defaultdict(set); fam=defaultdict(set); distinct_by_label=defaultdict(set)
    brand_exact_by_label=defaultdict(set); meta=defaultdict(Counter); records=[]
    with z.open(member) as f:
        r=csv.DictReader(io.TextIOWrapper(f,encoding="utf-8-sig",newline=""))
        fields=r.fieldnames or []
        lookup={c.casefold():c for c in fields}
        text_col=next((lookup[c] for c in TEXT_FIELDS if c in lookup),None)
        label_col=lookup.get("label")
        if not text_col or not label_col:
            return {"status":"MESSAGE_OR_LABEL_COLUMN_MISSING","columns":fields},None
        if len(fields)!=len(set(fields)):
            raise ValueError("Duplicate CSV column names")
        active_metadata=sorted(META_COLUMNS & set(lookup))
        for index,row in enumerate(r,1):
            rows+=1
            lab=label_value(row.get(label_col))
            labels[lab]+=1
            txt=normalize(row.get(text_col))
            for m in active_metadata:
                val=normalize(row.get(lookup[m]))
                if not val: key="MISSING"
                elif val in SAFE_METADATA: key=val
                else: key="PRESENT_OTHER_NOT_EXPORTED"
                meta[m][key]+=1
            if not txt:
                blank+=1
                continue
            b=[k for k,v in PATTERNS.items() if v.search(txt)]
            e=htext(txt); g=htext(family(txt))
            exact[e].add(lab); fam[g].add(lab)
            distinct_by_label[lab].add(e)
            if b:
                brandrows[lab]+=1
                brand_exact_by_label[lab].add(e)
                for k in b:bran_inc[k,lab]+=1
            # Only row ordinal and internal fingerprints, not message content.
            records.append((index,lab,bool(b),e,g))
    result={
     "status":"AUDITED_SOURCE_LABELS_ONLY","columns":fields,
     "rows":rows,"blank_normalized_text_rows":blank,
     "label_rows":dict(sorted(labels.items())),
     "any_brand_rows_by_label":{k:brandrows[k] for k in sorted(labels)},
     "any_brand_unique_exact_groups_by_label":{k:len(brand_exact_by_label[k]) for k in sorted(labels)},
     "brand_label_incidences":[{"brand":k[0],"source_label":k[1],"rows":n} for k,n in sorted(bran_inc.items())],
     "unique_exact_normalized_groups":len(exact),
     "nonempty_duplicate_rows":rows-blank-len(exact),
     "exact_groups_with_multiple_source_labels":sum(len(v)>1 for v in exact.values()),
     "coarse_template_groups":len(fam),
     "coarse_template_groups_with_multiple_source_labels":sum(len(v)>1 for v in fam.values()),
     "metadata_nonempty_and_safe_category_counts":{k:dict(sorted(v.items())) for k,v in sorted(meta.items())},
     "interpretation":"Source labels and keyword matches are not independently adjudicated. Template families are sensitivity groups only."
    }
    intern={"exact":exact,"family":fam,"records":records}
    return result,intern

def audit_archive(root, name, item):
    filename,expected,canonical=item
    path=Path(root)/filename
    output={"archive":filename,"dataset":name,"expected_sha256":expected}
    if not path.is_file():
        output["status"]="MISSING";return output,None
    digest=sha_file(path);output["actual_sha256"]=digest
    if digest!=expected:
        output["status"]="HASH_MISMATCH_NOT_PARSED";return output,None
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            output["status"]="CRC_FAILED";return output,None
        output["status"]="HASH_AND_CRC_PASS"
        # List relevant documentation member names only, never contents.
        output["possible_documentation_members"]=[
          {"member":i.filename,"bytes":i.file_size} for i in z.infolist()
          if not i.is_dir() and (re.search(r"readme|licen[cs]e|data.?card|metadata|documentation|terms|citation|paper|method",Path(i.filename).name,re.I)
               or Path(i.filename).suffix.lower() in (".pdf",".md",".txt",".json",".yaml",".yml",".docx"))
        ]
        if canonical is None:
            output["documentary_index_only"]=True
            output["csv_members"]=[i.filename for i in z.infolist() if i.filename.lower().endswith(".csv")]
            output["message_audit_status"]="NOT_APPLICABLE"
            return output,None
        if canonical not in z.namelist():
            output["status"]="CANONICAL_MEMBER_MISSING";return output,None
        viewnames={"canonical":canonical}
        # Explicitly choose only the named train/validation/test CSVs from corpus folders.
        for entry in z.namelist():
            base=Path(entry).name.lower()
            if base in ("train.csv","validation.csv","test.csv"):
                key=base[:-4]
                if key in viewnames:
                    output["status"]="AMBIGUOUS_SPLIT_MEMBERS";return output,None
                viewnames[key]=entry
        results={};contents={}
        for view,member in viewnames.items():
            result,intern=inspect_member(z,member)
            result["member"]=member
            results[view]=result
            if intern is not None:contents[view]=intern
        output["views"]=results
        splits=[x for x in ("train","validation","test") if x in contents]
        comparisons=[]
        for a,b in combinations(splits,2):
            comparisons.append({"split_a":a,"split_b":b,
              "shared_exact_normalized_groups":len(set(contents[a]["exact"]) & set(contents[b]["exact"])),
              "shared_coarse_template_groups":len(set(contents[a]["family"]) & set(contents[b]["family"]))})
        output["split_overlap"]=comparisons
        if "canonical" not in contents:
            output["status"]="CANONICAL_SCHEMA_NOT_SUPPORTED";return output,None
        c=contents["canonical"]
        if splits:
            union=set().union(*(set(contents[v]["exact"]) for v in splits))
            output["split_union"]={"unique_exact_groups":len(union),
              "canonical_exact_groups":len(c["exact"]),
              "only_in_canonical":len(set(c["exact"])-union),
              "only_in_splits":len(union-set(c["exact"]))}
        return output,{"canonical":c,"member":canonical,
                     "all_view_exact_union":set().union(*(set(v["exact"]) for v in contents.values()))}

def choose_review(corpus, max_per, seed):
    c=corpus["canonical"]
    eligible=defaultdict(list); used_exact=set()
    for ordinal,lab,matched,e,g in c["records"]:
        if e in used_exact or lab=="OTHER_OR_MISSING":continue
        used_exact.add(e)
        # Only exact-group conflicts are excluded. Masked template label mixing is reported,
        # not treated as proven contradiction.
        if len(c["exact"][e])>1:continue
        stratum=(lab,matched)
        eligible[stratum].append((ordinal,lab,matched,e,g))
    selected=[]; used_family=set(); strata=[]
    for stratum,items in sorted(eligible.items()):
        ranked=sorted(items,key=lambda x:htext(seed+"|"+x[3]))
        taken=[]
        for x in ranked:
            if len(taken)>=max_per:break
            if x[4] in used_family:continue
            used_family.add(x[4]);taken.append(x)
        selected.extend(taken)
        strata.append({"source_label":stratum[0],"any_brand":stratum[1],
          "eligible_exact_groups":len(items),"selected":len(taken)})
    # Deterministically shuffle IDs to avoid revealing strata from review-sheet order.
    selected=sorted(selected,key=lambda x:htext(seed+"|review-order|"+x[3]))
    return selected,strata

def write_queue(out, corpus, max_per, seed, rights_ref):
    selected,strata=choose_review(corpus,max_per,seed)
    with (out/"Custodian_PRIVATE_Locator.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f);w.writerow(["review_id","canonical_member","data_row_ordinal_excluding_header",
                                    "source_label_hidden_from_reviewers","any_brand_hidden","rights_ref_operator_attested"])
        for i,(ordinal,lab,matched,e,g) in enumerate(selected,1):
            w.writerow([f"MFS-R{i:04}",corpus["member"],ordinal,lab,int(matched),rights_ref])
    for reviewer in ("A","B"):
        with (out/f"Reviewer_{reviewer}_BLANK.csv").open("w",newline="",encoding="utf8") as f:
            w=csv.writer(f);w.writerow(["review_id","reviewer_id","scope_mfs_yes_no_uncertain","fraud_verdict_supports_no_uncertain",
             "mechanism_code","independent_evidence_ref","source_type_real_translated_synthetic_unknown",
             "privacy_checked","decision_utc","reasoning","attestation"])
            for i in range(1,len(selected)+1):w.writerow([f"MFS-R{i:04}"]+[""]*10)
    return {"status":"LOCATOR_QUEUE_ONLY_NO_MESSAGES_OR_HUMAN_LABELS","dataset":"BengaliSMS",
            "selected_groups":len(selected),"strata":strata,
            "sampling_warning":"Prespecified deterministic quota feasibility selection; family constraints and unequal strata mean not a probability or prevalence sample. Custodian must prepare authorized minimized text separately."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True);p.add_argument("--out",required=True)
    p.add_argument("--create-review-queue",action="store_true")
    p.add_argument("--rights-ref",default="")
    p.add_argument("--attest-authorized",action="store_true")
    p.add_argument("--per-stratum",type=int,default=10)
    p.add_argument("--seed",default="MFS-P27-13C-v1")
    a=p.parse_args()
    if a.create_review_queue and not(a.attest_authorized and a.rights_ref.strip()):
        p.error("Private queue requires explicit verified rights reference and attestation")
    if not 1<=a.per_stratum<=25:p.error("per-stratum must be 1 to 25")
    out=private_output(a.out)
    reports={};intern={}
    for source,item in CATALOG.items():
        try:
            result,details=audit_archive(a.root,source,item)
        except (OSError,ValueError,UnicodeError,csv.Error,zipfile.BadZipFile) as exc:
            result={"dataset":source,"status":"AUDIT_ERROR","error_type":type(exc).__name__};details=None
        reports[source]=result
        if details is not None:intern[source]=details
    pairs=[]
    for a1,b1 in combinations(intern,2):
        x=intern[a1];y=intern[b1]
        ax=set(x["canonical"]["exact"]);by=set(y["canonical"]["exact"])
        pairs.append({"a":a1,"b":b1,"canonical_a_groups":len(ax),"canonical_b_groups":len(by),
          "shared_canonical_exact_groups":len(ax & by),
          "shared_all_selected_view_exact_groups":len(x["all_view_exact_union"] & y["all_view_exact_union"]),
          "shared_canonical_coarse_template_groups":len(set(x["canonical"]["family"]) & set(y["canonical"]["family"]))})
    report={"phase":"D8.2D.27.13C","classification":"RESTRICTED_INTERNAL",
            "archive_audits":reports,"cross_corpus_overlap":pairs,
            "human_decisions":0,"gold_labels":0,"experimental_metrics":0,
            "provenance_and_independent_review_verified":False,"release_authorized":False,
            "review_queue":{"status":"NOT_CREATED"}}
    out.mkdir(parents=True,exist_ok=False)
    if a.create_review_queue:
        if "BengaliSMS" in intern:
            report["review_queue"]=write_queue(out,intern["BengaliSMS"],a.per_stratum,a.seed,a.rights_ref)
        else:report["review_queue"]={"status":"BLOCKED_CANONICAL_SOURCE_UNAVAILABLE"}
    (out/"Phase_27_13C_Aggregate_Audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print("Archive status:")
    for k,v in reports.items():
        print(k,v["status"])
        if k in intern:
            row=v["views"]["canonical"]
            print("  source labels",json.dumps(row["label_rows"]))
            print("  any-brand rows per label",json.dumps(row["any_brand_rows_by_label"]))
            print("  exact conflicting groups",row["exact_groups_with_multiple_source_labels"])
            print("  split overlap",json.dumps(v["split_overlap"]))
            print("  possible documentation members",len(v["possible_documentation_members"]))
    print("Cross-corpus overlap:",json.dumps(pairs))
    print("Review queue:",json.dumps(report["review_queue"]))
    print("No human labels, detector metrics or public release authorization.")
    print("Aggregate report saved in the specified local output folder.")
    return 0 if all(v["status"]=="HASH_AND_CRC_PASS" for v in reports.values()) else 3

if __name__=="__main__":raise SystemExit(main())
