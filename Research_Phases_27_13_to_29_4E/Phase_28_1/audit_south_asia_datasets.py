"""D8.2D.28.1: local-only, bounded archive and structured-schema audit.

No extraction, execution, network access, raw data export, independent labels,
or research-use approval. Python 3.10+ standard library.
"""
import argparse
import csv
from datetime import datetime,timezone
import sys
import hashlib
import io
import itertools
import json
import re
import stat
import unicodedata
import zipfile
import zlib
import lzma
from collections import Counter, defaultdict
from pathlib import Path

CATALOG = {
    "India": "Indian_Scam_SMS_Datasets.zip",
    "Pakistan": "Pakistan_Fraud_Datasets.zip",
    "Sri Lanka": "SriLanka_Fraud_Datasets.zip",
    "Nepal": "Nepal_Fraud_Datasets.zip",
    "Afghanistan": "Afghanistan_Fraud_Datasets.zip",
    "Bhutan": "Bhutan_Fraud_Datasets.zip",
    "Maldives": "Maldives_Fraud_Datasets.zip",
    "Myanmar": "Myanmar_Fraud_Datasets.zip",
}
MiB = 1024 * 1024
ROOT_LIMIT = 256 * MiB
MEMBER_LIMIT = 128 * MiB
PROFILE_LIMIT = 32 * MiB
TOTAL_LIMIT = 512 * MiB
ENTRY_LIMIT = 10000
MAX_DEPTH = 1
MAX_COLUMNS = 2048
MAX_FIELD = 4 * MiB
MAX_ROWS = 2_000_000
TABULAR = {".csv", ".tsv", ".json", ".jsonl", ".ndjson"}
EXT_TYPE = {
    **dict.fromkeys(TABULAR, "STRUCTURED"),
    **dict.fromkeys([".xls", ".xlsx", ".ods", ".dta", ".sav", ".sas7bdat", ".rds", ".parquet", ".fea", ".feather", ".arff", ".sqlite", ".db"], "OTHER_TABULAR"),
    **dict.fromkeys([".pdf", ".doc", ".docx", ".ppt", ".pptx"], "REPORT_DOCUMENT"),
    **dict.fromkeys([".txt", ".md", ".rst", ".html", ".htm", ".xml", ".yaml", ".yml"], "TEXT_OR_METADATA"),
    **dict.fromkeys([".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".tif", ".tiff", ".bmp"], "IMAGE"),
    **dict.fromkeys([".mp3", ".wav", ".mp4", ".avi", ".mov"], "MEDIA"),
    **dict.fromkeys([".py", ".r", ".ipynb", ".ps1", ".sh", ".js", ".exe", ".dll", ".pkl", ".pickle", ".pt", ".pth", ".onnx", ".bin", ".joblib"], "CODE_MODEL_EXECUTABLE"),
    ".zip": "NESTED_ZIP",
    **dict.fromkeys([".gz", ".bz2", ".xz", ".7z", ".rar", ".tar"], "OTHER_ARCHIVE"),
}
FIELDS = {
    "message": {"text","text_bn","sms","message","message_text","sms_text","content","body","description","message_body","sms_message","message_content"},
    "url": {"url","urls","domain","hostname","link","website","uri","phishing_url"},
    "label": {"label","labels","class","target","category","is_scam","is_phishing","fraud","fraud_label","spam","is_spam","scam","is_fraud","type","status"},
    "time": {"date","time","timestamp","datetime","collected_at","created_at","received_at","event_date","report_date","year","survey_year","first_seen"},
    "source": {"source","dataset","source_type","channel","platform","collection_method","provenance","country","country_code","language","region"},
    "survey": {"respondent_id","survey_id","weight","survey_weight","age","gender","income","education","household","sampling_weight","strata","psu","wave","question","response"},
    "transaction": {"transaction_id","transaction_amount","amount","currency","payment_method","wallet","transaction_type","loss","loss_amount","mfs"},
    "documentary": {"article","article_url","title","publisher","news_url","case_id","incident_id","report_id","reference"},
    "potential_identifier": {"phone","phone_number","mobile_number","sender","recipient","email","name","full_name","address","account","account_number","wallet_id","customer_id","user_id","national_id","nid","ip","ip_address","identifier","password","pin","otp"},
    "annotation": {"annotator","annotation","annotation_process","annotation_method","reviewer","annotator_id","annotation_source","confidence"},
}
SAFE_LABELS = {"scam","ham","spam","smish","smishing","phish","phishing","legitimate","benign","normal","promo","promotional","fraud","fraudulent","non-fraud","nonfraud","not fraud","non-scam","not scam","non-spam","malicious","safe","unsafe","0","1","2","true","false","yes","no","unknown","unlabeled"}
DOC_HINTS = ("readme","license","licence","codebook","dictionary","metadata","methodology","citation","documentation","terms","questionnaire","data_description","data-dictionary","datasheet")

def require(ok,msg):
    if not ok: raise ValueError(msg)

def out_path(path,root=None):
    p=Path(path).expanduser().resolve()
    require(not p.exists(),"Choose a new output directory")
    require(not any((a/".git").exists() for a in (p,*p.parents)),"Output must be outside Git checkouts")
    if root is not None:
        r=Path(root).resolve()
        require(p!=r and r not in p.parents,"Output must not be inside the source archive folder")
    return p

def normalize_field(value):
    s=unicodedata.normalize("NFKC",value).strip().casefold()
    return re.sub(r"[\s-]+","_",s)

def clean_label(value):
    if value is None or value=="":return "MISSING"
    if not isinstance(value,(str,int,float,bool)):return "OTHER_NOT_EXPORTED"
    if isinstance(value,str) and len(value)>100:return "OTHER_NOT_EXPORTED"
    s=unicodedata.normalize("NFKC",str(value)).strip().casefold()
    return s if s in SAFE_LABELS else ("MISSING" if not s else "OTHER_NOT_EXPORTED")

def field_categories(headers):
    normalized={normalize_field(h) for h in headers}
    # Only counts and allowlisted category names are emitted.
    return {group:len(normalized & aliases) for group,aliases in FIELDS.items() if normalized & aliases}

def candidate_type(categories):
    m,u,l=(categories.get(k,0)>0 for k in ("message","url","label"))
    if m and u and l:return "MESSAGE_AND_URL_WITH_LABEL_FIELD"
    if m and l:return "MESSAGE_WITH_LABEL_FIELD"
    if u and l:return "URL_WITH_LABEL_FIELD"
    if categories.get("survey",0)>=2:return "SURVEY_LIKE_FIELDS"
    if categories.get("transaction",0)>=2:return "TRANSACTION_LIKE_FIELDS"
    if categories.get("documentary",0)>=2:return "DOCUMENTARY_LIKE_FIELDS"
    if m or u:return "MESSAGE_OR_URL_WITHOUT_RECOGNIZED_LABEL_FIELD"
    return "UNCLASSIFIED_SCHEMA"

def text_decode(raw):
    if raw.startswith((b"\xff\xfe",b"\xfe\xff")):return raw.decode("utf-16"),"UTF16_BOM"
    return raw.decode("utf-8-sig"),"UTF8_OR_BOM"

def valid_headers(headers):
    require(0<len(headers)<=MAX_COLUMNS,"Invalid header count")
    n=[normalize_field(x) for x in headers]
    require(all(n) and len(n)==len(set(n)),"Empty or duplicate normalized column")
    require(all(len(x)<=1024 for x in headers),"Oversized header")

def profile_rows(headers,rows,encoding):
    valid_headers(headers)
    normalized=[normalize_field(x) for x in headers]
    cats=field_categories(headers)
    labs=[i for i,h in enumerate(normalized) if h in FIELDS["label"]]
    counts=Counter(); good=bad=total=0
    for row in rows:
        total+=1
        if total>MAX_ROWS:raise ValueError("Row cap exceeded")
        if len(row)!=len(headers):bad+=1;continue
        good+=1
        if len(labs)==1:counts[clean_label(row[labs[0]])]+=1
    return {"status":"PROFILE_COMPLETE" if not bad else "PROFILE_WITH_MALFORMED_ROWS",
            "encoding":encoding,"columns":len(headers),"data_rows":total,"well_shaped_rows":good,
            "malformed_rows":bad,"recognized_field_categories":cats,
            "candidate_schema":candidate_type(cats),"recognized_label_field_count":len(labs),
            "label_counts_allowlisted":dict(sorted(counts.items())) if len(labs)==1 else None,
            "label_meaning_verified":False,"collection_period_verified":False,
            "source_provenance_verified":False,"eligible_for_experiment":False}

def profile_csv(raw,ext):
    text,encoding=text_decode(raw)
    csv.field_size_limit(MAX_FIELD)
    reader=csv.reader(io.StringIO(text,newline=""),delimiter="\t" if ext==".tsv" else ",",strict=True)
    headers=next(reader,None)
    if headers is None:return {"status":"EMPTY_FILE"}
    # Blank physical lines ignored; actual empty fields still count.
    return profile_rows(headers,(r for r in reader if r),encoding)

def json_object(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj,"Duplicate JSON object key")
        obj[k]=v
    return obj

def profile_json(raw,ext):
    txt,encoding=text_decode(raw)
    if ext in (".jsonl",".ndjson"):
        iterator=(json.loads(line,object_pairs_hook=json_object) for line in io.StringIO(txt) if line.strip())
    else:
        obj=json.loads(txt,object_pairs_hook=json_object)
        if isinstance(obj,list):items=obj
        elif isinstance(obj,dict):
            options=[obj[k] for k in ("data","records","items","rows") if isinstance(obj.get(k),list)]
            if len(options)!=1:return {"status":"UNSUPPORTED_JSON_STRUCTURE"}
            items=options[0]
        else:return {"status":"UNSUPPORTED_JSON_STRUCTURE"}
        iterator=iter(items)
    first=next(iterator,None)
    if first is None:return {"status":"EMPTY_OR_UNSUPPORTED_JSON"}
    if not isinstance(first,dict) or not first:return {"status":"UNSUPPORTED_JSON_STRUCTURE"}
    headers=list(first)
    valid_headers(headers); names=set(headers)
    def rows():
        for r in itertools.chain([first],iterator):
            if not isinstance(r,dict) or set(r)!=names:yield []
            else:yield [r[h] for h in headers]
    return profile_rows(headers,rows(),encoding)

def profile(raw,ext):
    try:
        if ext in (".csv",".tsv"):return profile_csv(raw,ext)
        return profile_json(raw,ext)
    except (UnicodeError,csv.Error,ValueError,TypeError,RecursionError,OverflowError):
        return {"status":"PROFILE_ERROR_OR_LIMIT","eligible_for_experiment":False}

def unsafe_name(name):
    s=name.replace("\\","/")
    return (s.startswith("/") or bool(re.match(r"^[A-Za-z]:",s)) or
            any(x==".." for x in s.split("/")) or "\x00" in s)

def member_kind(filename):
    ext=Path(filename.replace("\\","/")).suffix.lower()
    # Do not leak arbitrary suffixes from names.
    safe=ext if ext in EXT_TYPE else "OTHER"
    return safe,EXT_TYPE.get(ext,"OTHER")

def doc_hint(filename):
    name=filename.replace("\\","/").rsplit("/",1)[-1].casefold()
    return any(x in name for x in DOC_HINTS)

def hash_member(z,info,keep,budget):
    require(info.file_size<=MEMBER_LIMIT and info.file_size<=budget[0],"Member or total byte limit")
    h=hashlib.sha256();buf=bytearray() if keep else None;count=0
    with z.open(info,"r") as f:
        while True:
            chunk=f.read(1024*1024)
            if not chunk:break
            count+=len(chunk);budget[0]-=len(chunk)
            if count>info.file_size or budget[0]<0:raise ValueError("Unexpected decompressed size")
            h.update(chunk)
            if keep:buf.extend(chunk)
    require(count==info.file_size,"Unexpected decompressed size")
    return h.hexdigest(),bytes(buf) if keep else None

def inspect_zip(raw,country,depth,parent,private,public,budget,serial,events):
    """Inspect without extraction; one bounded nested level. No path names in public records."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw),"r") as z:
            infos=[i for i in z.infolist() if not i.is_dir()]
            if len(infos)>ENTRY_LIMIT:
                events.append("ENTRY_LIMIT");return False
            name_counts=Counter(i.filename.replace("\\","/").casefold() for i in infos)
            ok=True
            for info in infos:
                serial[0]+=1
                ident="M%05d"%serial[0]
                ext,kind=member_kind(info.filename)
                row={"member_id":ident,"parent_id":parent,"depth":depth,"kind":kind,"extension":ext,
                     "uncompressed_bytes":info.file_size,"compressed_bytes":info.compress_size,"documentation_name_hint":doc_hint(info.filename),
                     "integrity":"NOT_CHECKED","profile":{"status":"NOT_APPLICABLE"}}
                local={**row,"member_name":info.filename,"sha256":None}
                public.append(row);private.append(local)
                symlink=stat.S_ISLNK((info.external_attr>>16)&0xffff)
                if unsafe_name(info.filename) or symlink or name_counts[info.filename.replace("\\","/").casefold()]>1:
                    row["integrity"]="UNSAFE_OR_AMBIGUOUS_MEMBER_SKIPPED";ok=False
                elif info.flag_bits&1:
                    row["integrity"]="ENCRYPTED_MEMBER_SKIPPED";ok=False
                elif (info.file_size>MEMBER_LIMIT or info.file_size>budget[0] or
                      (info.file_size>8*MiB and info.file_size>500*max(1,info.compress_size))):
                    row["integrity"]="RESOURCE_LIMIT_SKIPPED";ok=False
                else:
                    capture=(ext in TABULAR or ext==".zip") and info.file_size<=PROFILE_LIMIT
                    try:
                        sha,content=hash_member(z,info,capture,budget)
                        local["sha256"]=sha;row["integrity"]="CRC_AND_SHA256_PASS"
                        if ext in TABULAR:
                            row["profile"]=profile(content,ext) if capture else {"status":"PROFILE_SIZE_LIMIT"}
                        elif kind=="OTHER_TABULAR":
                            row["profile"]={"status":"FORMAT_INVENTORIED_NOT_PARSED"}
                        elif ext==".zip":
                            if depth>=MAX_DEPTH:
                                row["profile"]={"status":"NESTED_DEPTH_LIMIT"};events.append("NESTED_DEPTH_LIMIT");ok=False
                            elif not capture:
                                row["profile"]={"status":"NESTED_SIZE_LIMIT"};events.append("NESTED_SIZE_LIMIT");ok=False
                            else:
                                good=inspect_zip(content,country,depth+1,ident,private,public,budget,serial,events)
                                row["profile"]={"status":"NESTED_INSPECTED" if good else "NESTED_PARTIAL_OR_INVALID"}
                                ok=ok and good
                        elif kind=="OTHER_ARCHIVE":
                            row["profile"]={"status":"ARCHIVE_FORMAT_NOT_INSPECTED"};events.append("OTHER_ARCHIVE_NOT_INSPECTED");ok=False
                    except (OSError,RuntimeError,zipfile.BadZipFile,ValueError,NotImplementedError,EOFError,zlib.error,lzma.LZMAError):
                        row["integrity"]="CRC_OR_READ_FAILURE";ok=False
                local.update(row)
            return ok
    except (OSError,zipfile.BadZipFile,RuntimeError,ValueError,NotImplementedError,EOFError,zlib.error,lzma.LZMAError):
        events.append("INVALID_OR_UNREADABLE_ZIP");return False

def audit_country(root,country,filename):
    path=Path(root)/filename
    public=[];private=[];events=[]
    base={"country_archive_label":country,"archive":filename,"scope":"OPTIONAL_REGIONAL_EXTENSION" if country=="Myanmar" else "SOUTH_ASIA_COMPARISON",
          "archive_found":False,"archive_bytes":None,"archive_sha256":None,
          "status":"ARCHIVE_MISSING","members":[],"source_provenance_verified":False,
          "research_rights_verified":False,"actual_country_coverage_verified":False,
          "experiment_eligible":False}
    if not path.is_file():return base,private
    base["archive_found"]=True
    try:
        with path.open("rb") as f: raw=f.read(ROOT_LIMIT+1)
        base["archive_bytes"]=path.stat().st_size
        if len(raw)>ROOT_LIMIT or base["archive_bytes"]!=len(raw):
            base["status"]="ROOT_RESOURCE_LIMIT_OR_SIZE_CHANGED";return base,private
        base["archive_sha256"]=hashlib.sha256(raw).hexdigest()
        ok=inspect_zip(raw,country,0,None,private,public,[TOTAL_LIMIT],[0],events)
        base.update(status="ARCHIVE_INSPECTED" if ok else "ARCHIVE_PARTIAL_OR_INVALID",
                    members=public,archive_events=dict(Counter(events)),
                    listed_members=len(public),members_crc_and_sha256_pass=sum(r["integrity"]=="CRC_AND_SHA256_PASS" for r in public),
                    member_kinds=dict(Counter(r["kind"] for r in public)),
                    profile_status_counts=dict(Counter(r["profile"]["status"] for r in public)),
                    candidate_schema_counts=dict(Counter(r["profile"]["candidate_schema"] for r in public if "candidate_schema" in r["profile"])),
                    documentation_name_hints=sum(r["documentation_name_hint"] for r in public))
        leaves=[r["sha256"] for r in private if r.get("sha256") and r["kind"] not in ("NESTED_ZIP","OTHER_ARCHIVE")]
        base.update(verified_nonarchive_members=len(leaves),distinct_verified_nonarchive_member_digests=len(set(leaves)),
                    duplicate_verified_nonarchive_member_occurrences=len(leaves)-len(set(leaves)))
        if not public and ok:
            base["status"]="EMPTY_ARCHIVE"
    except OSError:
        base["status"]="ROOT_READ_FAILURE"
    return base,private

def cross_duplicates(private_map,statuses):
    by_country={country:{r["sha256"] for r in rows if r.get("sha256") and r["kind"] not in ("NESTED_ZIP","OTHER_ARCHIVE")}
                for country,rows in private_map.items()}
    pairs=[]
    for a,b in itertools.combinations(sorted(by_country),2):
        available=bool(by_country[a] and by_country[b])
        complete=all(statuses[c]=="ARCHIVE_INSPECTED" for c in (a,b))
        coverage=("NOT_COMPARABLE_NO_VERIFIED_MEMBERS" if not available else
                  "COMPLETE_WITHIN_ARCHIVE_AUDIT_SCOPE" if complete else "PARTIAL_COMPARISON")
        pairs.append({"country_a":a,"country_b":b,"distinct_verified_members_a":len(by_country[a]),
                      "distinct_verified_members_b":len(by_country[b]),
                      "shared_exact_member_byte_digests":len(by_country[a]&by_country[b]) if available else None,
                      "coverage":coverage,"comparison_scope":"READ_VERIFIED_NON_ARCHIVE_MEMBERS_ONLY"})
    return pairs

def write_csv(p,fields,rows):
    with p.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)

def run(root,out,catalog=CATALOG):
    root=Path(root).expanduser().resolve()
    require(root.is_dir(),"Source root not found")
    out=out_path(out,root)
    by=[];priv={}
    for country,filename in catalog.items():
        r,rows=audit_country(root,country,filename);by.append(r);priv[country]=rows
    pairs=cross_duplicates(priv,{r["country_archive_label"]:r["status"] for r in by})
    summary={"phase":"D8.2D.28.1","classification":"RESTRICTED_INTERNAL_AGGREGATE",
             "run_utc":datetime.now(timezone.utc).isoformat(),"python_version":sys.version.split()[0],
             "audit_version":"D8.2D.28.1-v1",
             "status":"LOCAL_INVENTORY_COMPLETE" if all(x["status"]=="ARCHIVE_INSPECTED" for x in by) else "LOCAL_INVENTORY_WITH_BLOCKERS",
             "scope":"Eight named comparison archives; Bangladesh Phase 27.14 continues separately",
             "expected_archives":len(catalog),"archives_found":sum(r["archive_found"] for r in by),
             "archives_fully_inspected_within_scope":sum(r["status"]=="ARCHIVE_INSPECTED" for r in by),
             "country_results":by,"cross_country_exact_file_overlap":pairs,
             "human_gold_labels":0,"detection_metrics":0,"experiment_ready_countries":0,
             "actual_real_samples_drawn":False,"release_authorized":False}
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_28_1_Aggregate.json").write_text(json.dumps(summary,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    (out/"Phase_28_1_Member_Inventory_PRIVATE.json").write_text(json.dumps({"classification":"PRIVATE_LOCAL_ONLY","countries":priv},indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    fields=["country_archive_label","scope","archive","archive_found","archive_bytes","archive_sha256","status","listed_members","members_crc_and_sha256_pass","documentation_name_hints","verified_nonarchive_members","distinct_verified_nonarchive_member_digests","duplicate_verified_nonarchive_member_occurrences","experiment_eligible"]
    write_csv(out/"Phase_28_1_Archive_Status.csv",fields,[{k:r.get(k,"") for k in fields} for r in by])
    profile_fields=["country_archive_label","member_id","parent_id","depth","kind","extension","integrity","documentation_name_hint","profile_status","columns","data_rows","malformed_rows","candidate_schema","recognized_field_categories_json","label_counts_allowlisted_json"]
    flat=[]
    for r in by:
        for m in r["members"]:
            p=m["profile"]
            flat.append({**{k:m.get(k,"") for k in profile_fields},"country_archive_label":r["country_archive_label"],
                "profile_status":p["status"],"columns":p.get("columns",""),"data_rows":p.get("data_rows",""),
                "malformed_rows":p.get("malformed_rows",""),"candidate_schema":p.get("candidate_schema",""),
                "recognized_field_categories_json":json.dumps(p.get("recognized_field_categories",{}),sort_keys=True),
                "label_counts_allowlisted_json":json.dumps(p.get("label_counts_allowlisted"),sort_keys=True)})
    write_csv(out/"Phase_28_1_Schema_Profiles.csv",profile_fields,flat)
    write_csv(out/"Phase_28_1_Cross_Country_File_Overlap.csv",["country_a","country_b","distinct_verified_members_a","distinct_verified_members_b","shared_exact_member_byte_digests","coverage","comparison_scope"],pairs)
    print("STATUS:",summary["status"])
    for r in by:
        print(r["country_archive_label"],"|",r["status"],"| members:",r.get("listed_members",0),
              "| schemas:",json.dumps(r.get("candidate_schema_counts",{}),sort_keys=True),
              "| documentation hints:",r.get("documentation_name_hints",0))
    print("Exact file overlap (nonzero pairs):",json.dumps([r for r in pairs if r["shared_exact_member_byte_digests"]]))
    print("Experiment-ready countries: 0 (evidence/rights review still required)")
    print("Share only the aggregate summary after reviewing it; private inventory stays local.")
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",required=True,help="Folder containing the eight named archives")
    p.add_argument("--out",required=True,help="New restricted output directory, outside Git and the source folder")
    a=p.parse_args()
    try:run(a.root,a.out)
    except (OSError,ValueError) as e:p.error(str(e))
if __name__=="__main__":main()
