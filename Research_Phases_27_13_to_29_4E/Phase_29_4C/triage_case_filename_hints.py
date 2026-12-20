"""Phase 29.4D: investigator-only holdings triage, not artifact authentication.
Reads only earlier private filename index, never referenced artifact files.
"""
import argparse
import csv
import json
import re
import stat
from collections import Counter
from pathlib import Path, PureWindowsPath, PurePosixPath

KEYS=["case_hint","linkage_basis","format_hint","size_bytes","local_path_PRIVATE","zip_member_PRIVATE","verification_status"]
CODES={"1":"RESEARCH_GENERATED_OR_DERIVATIVE","2":"PUBLISHER_OR_SECONDARY_DOCUMENT",
       "3":"POTENTIAL_ORIGINAL_RECORD_UNVERIFIED","4":"OTHER_KNOWN_NONORIGINAL","5":"UNRESOLVED_NOT_ASSESSED"}
CASE=re.compile(r"(?:00[1-9]|01[0-9]|020)")

class GateError(ValueError):pass

def need(ok,code):
    if not ok:raise GateError(code)

def linked(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st,"st_file_attributes",0)&0x400)

def check_ancestors(p):
    for a in (p,*p.parents):
        need(not linked(a.lstat()),"LINK_BLOCKED")
        need(a.name.lower()!=".git" and not (a/".git").exists(),"GIT_BLOCKED")

def read_index(path):
    p=Path(path).absolute()
    check_ancestors(p)
    need(p.name=="PRIVATE_Case_Filename_Hints.csv" and p.is_file() and p.stat().st_size<=1024*1024,"INDEX_TYPE_OR_SIZE")
    with p.open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        need(r.fieldnames==KEYS,"INDEX_SCHEMA")
        rows=list(r)
    need(len(rows)==6,"INDEX_EXPECTED_SIX_ROWS")
    seen=set()
    for row in rows:
        need(set(row)==set(KEYS) and all(isinstance(v,str) for v in row.values()),"ROW_SCHEMA")
        need(CASE.fullmatch(row["case_hint"]) is not None,"CASE_HINT")
        need(row["linkage_basis"]=="SINGLE_CASE_FILENAME_HINT","LINKAGE_HINT")
        need(row["verification_status"]=="UNVERIFIED_FILENAME_OR_FORMAT_HINT_ONLY","VERIFICATION_STATUS")
        need(row["format_hint"] in {"STRUCTURED_RECORD_FORMAT","DOCUMENT_FORMAT"},"FORMAT_HINT")
        size=int(row["size_bytes"]);need(size>=0,"SIZE_HINT")
        need(bool(row["local_path_PRIVATE"]),"LOCATOR_REQUIRED")
        for name in ("local_path_PRIVATE","zip_member_PRIVATE"):
            need(not any(ord(c)<32 or ord(c)==127 for c in row[name]),"LOCATOR_CONTROL_CHARACTER")
        k=(row["local_path_PRIVATE"],row["zip_member_PRIVATE"])
        need(k not in seen,"DUPLICATE_LOCATOR");seen.add(k)
    need(Counter(r["format_hint"] for r in rows)=={"STRUCTURED_RECORD_FORMAT":5,"DOCUMENT_FORMAT":1},"FORMAT_COUNTS")
    need(len({r["case_hint"] for r in rows})==2,"CASE_COUNT")
    need(len({r["case_hint"] for r in rows if r["format_hint"]=="STRUCTURED_RECORD_FORMAT"})==2,"STRUCTURED_CASE_COUNT")
    return rows

def make_result(rows,answers):
    need(len(rows)==len(answers)==6,"DECISION_COUNT")
    need(all(a in CODES for a in answers),"DECISION_CODE")
    decisions=[{"private_index_row":i,"case_hint_PRIVATE":r["case_hint"],"format_hint":r["format_hint"],
                "operator_inventory_category":CODES[a],"verification_status":"NOT_AUTHENTICATED"}
                for i,(r,a) in enumerate(zip(rows,answers),1)]
    counts=Counter(d["operator_inventory_category"] for d in decisions)
    potential=[d for d in decisions if d["operator_inventory_category"]==CODES["3"]]
    unknown=counts[CODES["5"]]
    result={
        "phase":"D8.2D.29.4D","classification":"RESTRICTED_INTERNAL_AGGREGATE",
        "status":"OPERATOR_FILENAME_HOLDINGS_TRIAGE_COMPLETE",
        "prior_case_hinted_occurrences_reconciled":6,
        "operator_category_counts":{v:counts[v] for v in CODES.values()},
        "potential_original_occurrences_operator_reported":len(potential),
        "potential_original_case_filename_hints_nonexclusive":len({d["case_hint_PRIVATE"] for d in potential}),
        "unresolved_occurrences":unknown,
        "unlinked_occurrences_outside_this_triage":113,
        "unlinked_web_capture_format_occurrences_outside_this_triage":14,
        "interpretation":"Operator holdings-identity triage only; potential originals are unverified, all categories are investigator-reported. Unlinked files and excluded holdings not reviewed.",
        "verified_original_scam_artifacts_from_triage":0,
        "verified_decision_times_from_triage":0,
        "verified_actor_access_from_triage":0,
        "verified_legitimate_workflow_controls_from_triage":0,
        "actual_samples_drawn":False,"independent_gold_labels":0,"model_training":False,
        "detection_metrics":0,"release_authorized":False,
    }
    assert sum(result["operator_category_counts"].values())==6
    return result,decisions

def output_path(p):
    p=Path(p).absolute()
    need(not p.exists() and not p.is_symlink(),"OUTPUT_EXISTS")
    need(p.parent.is_dir(),"OUTPUT_PARENT_MISSING");check_ancestors(p.parent)
    return p

def save(p,result,decisions):
    p=output_path(p);p.mkdir()
    (p/"Phase_29_4D_Triage_Aggregate.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("utf-8"))
    with (p/"PRIVATE_Operator_Triage_Record.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(decisions[0]));w.writeheader();w.writerows(decisions)

def basename(v):
    return PurePosixPath(PureWindowsPath(v).name).name

def prompt(rows):
    print("LOCAL PRIVATE WORKFLOW: do not share these prompts or filenames.")
    print("Choose known holdings identity only from your existing knowledge and permitted provenance records.")
    print("Do not open executable files, visit URLs, render suspicious HTML, or inspect unapproved contents. If unsure choose 5.")
    for k,v in CODES.items():print(k,v)
    answers=[]
    for i,row in enumerate(rows,1):
        print("\nRecord",i,"of 6 |",row["format_hint"])
        print("Filename (local only):",basename(row["zip_member_PRIVATE"] or row["local_path_PRIVATE"]))
        while True:
            a=input("Holdings category (1-5; Enter = unresolved): ").strip() or "5"
            if a in CODES:break
            print("Enter 1, 2, 3, 4, or 5.")
        answers.append(a)
    return answers

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--index",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--confirm-private-inventory-triage-scope",action="store_true")
    a=ap.parse_args()
    try:
        need(a.confirm_private_inventory_triage_scope,"LOCAL_SCOPE_CONFIRMATION_REQUIRED")
        from verify_package import verify
        verify(quiet=True);output_path(a.out)
        rows=read_index(a.index);result,decisions=make_result(rows,prompt(rows));save(a.out,result,decisions)
        print("\nTriage saved. Share ONLY Phase_29_4D_Triage_Aggregate.json after review; do not share terminal prompts.")
        return 0
    except (KeyboardInterrupt,EOFError):
        print("\nCANCELLED: no completed triage saved");return 2
    except (GateError,OSError,ValueError,RuntimeError) as e:
        print("BLOCKED:",str(e) if isinstance(e,GateError) else "PACKAGE_OR_IO_VALIDATION");return 1

if __name__=="__main__":raise SystemExit(main())
