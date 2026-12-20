"""Local metadata-only re-inventory and operator holdings-identity triage.
Never reads or renders candidate contents. Requires same declared scope as 29.4C.
"""
import argparse
import json
from collections import Counter
from pathlib import Path, PureWindowsPath
from inventory_unlinked_web import inventory, output_valid, require, GateError, kind
from verify_package import verify

ROOT=Path(__file__).resolve().parent
CODES={
 "1":"RESEARCH_GENERATED_OR_DERIVATIVE",
 "2":"PUBLISHER_OR_SECONDARY_DOCUMENT",
 "3":"POTENTIAL_ORIGINAL_RECORD_UNVERIFIED",
 "4":"OTHER_KNOWN_NONORIGINAL",
 "5":"UNRESOLVED_NOT_ASSESSED"
}

def load_prior():
    c=json.loads((ROOT/"Phase_29_4C_Reported_Local_Metadata_Aggregate.json").read_text(encoding="utf-8-sig"))
    d=json.loads((ROOT/"Phase_29_4D_Reported_Local_Triage_Aggregate.json").read_text(encoding="utf-8-sig"))
    require(c["phase"]=="D8.2D.29.4C" and c["scan_coverage_complete_within_supported_scope"] is True, "PRIOR_C_GATE")
    require(c["unlinked_format_counts"]["WEB_CAPTURE_FORMAT"]==14 and sum(c["unlinked_format_counts"].values())==113,"PRIOR_C_COUNTS")
    require(d["phase"]=="D8.2D.29.4D" and d["prior_case_hinted_occurrences_reconciled"]==6,"PRIOR_D_GATE")
    require(d["unlinked_web_capture_format_occurrences_outside_this_triage"]==14 and d["unlinked_occurrences_outside_this_triage"]==113,"PRIOR_D_COUNTS")
    require(d["operator_category_counts"]==dict(zip(CODES.values(),[5,0,0,0,1])),"PRIOR_D_TRIAGE")
    return c,d

def check_scan(r,rows,c):
    require(r["scan_coverage_complete_within_supported_scope"] is True,"SCAN_PARTIAL")
    require(r["directory_roots_supplied"]==c["directory_roots_supplied"] and r["zip_paths_supplied"]==c["zip_paths_supplied"],"SCOPE_COUNT_CHANGED")
    s=r["scan_counts"];p=c["scan_counts"]
    for k in ("roots_accepted","zips_examined","registered_publisher_filename_occurrences_excluded"):
        require(s[k]==p[k],"SCOPE_OR_PUBLISHER_COUNT_CHANGED")
    for k in ("SINGLE_CASE_FILENAME_HINT","AMBIGUOUS_MULTIPLE_CASE_HINTS"):
        require(r["nonpublisher_occurrences_by_case_hint"][k]==c["nonpublisher_occurrences_by_case_hint"][k],"CASE_HINT_COUNT_CHANGED")
    require(r["case_linked_nonpublisher_format_counts"]==c["case_linked_nonpublisher_format_counts"],"CASE_HINT_FORMAT_CHANGED")
    require(r["unlinked_format_counts"]["WEB_CAPTURE_FORMAT"]==len(rows)==14,"WEB_COUNT_CHANGED")
    seen=set()
    for row in rows:
        require(row["format_hint"]=="WEB_CAPTURE_FORMAT" and row["linkage_basis"]=="NO_RECOGNIZED_CASE_HINT" and row["case_hint"]=="UNLINKED","ROW_SCOPE")
        loc=(row["local_path_PRIVATE"],row["zip_member_PRIVATE"])
        require(loc not in seen,"DUPLICATE_LOCATOR")
        seen.add(loc)
        require(kind(row["zip_member_PRIVATE"] or row["local_path_PRIVATE"])=="WEB_CAPTURE_FORMAT","FORMAT_CHANGED")
    return sorted(rows,key=lambda row:(str(row["local_path_PRIVATE"]).casefold(),str(row["zip_member_PRIVATE"]).casefold()))

def prompt(rows,ask=input):
    print("LOCAL ONLY. Do not share prompts or filenames. Do not open, render or navigate to files or URLs.")
    print("Classify only using known origin or already authorized provenance records. Enter defaults to 5.")
    for key,value in CODES.items():print(key,value)
    answers=[]
    for i,row in enumerate(rows,1):
        filename=PureWindowsPath(str(row["zip_member_PRIVATE"] or row["local_path_PRIVATE"])).name
        print("\nOccurrence",i,"of",len(rows),"| WEB_CAPTURE_FORMAT")
        print("Filename (local only):",json.dumps(filename,ensure_ascii=True))
        while True:
            a=ask("Holdings category (1-5; Enter = unresolved): ").strip() or "5"
            if a in CODES:break
            print("Enter 1, 2, 3, 4, or 5.")
        answers.append(a)
    return answers

def result_for(r,rows,answers):
    require(len(rows)==len(answers)==14 and all(a in CODES for a in answers),"DECISIONS")
    counts=Counter(CODES[a] for a in answers)
    return {"phase":"D8.2D.29.4E","classification":"RESTRICTED_INTERNAL_AGGREGATE",
      "status":"UNLINKED_WEB_FORMAT_HOLDINGS_TRIAGE_COMPLETE",
      "current_unlinked_web_occurrences_triaged":14,
      "prior_unlinked_web_count_reconciled":True,
      "prior_occurrence_identity_reconciled":False,
      "scan_coverage_complete_within_supported_scope":r["scan_coverage_complete_within_supported_scope"],
      "operator_category_counts":{v:counts[v] for v in CODES.values()},
      "potential_original_occurrences_operator_reported":counts[CODES["3"]],
      "unresolved_occurrences":counts[CODES["5"]],
      "prior_case_hinted_triage":6,"prior_case_hinted_unresolved":1,
      "prior_unlinked_nonweb_occurrences_outside_this_triage":99,
      "verified_original_scam_artifacts_from_triage":0,"verified_decision_times_from_triage":0,
      "verified_actor_access_from_triage":0,"verified_legitimate_workflow_controls_from_triage":0,
      "actual_samples_drawn":False,"independent_gold_labels":0,"model_training":False,"detection_metrics":0,"release_authorized":False,
      "interpretation":"Current bounded re-inventory count matches prior 14; prior unlinked occurrence identities were not recorded, so identity equality cannot be established. Investigator-reported categories only; no content opened, case linkage, authenticity, or timing established."}

def save(out,r,rows,answers):
    result=result_for(r,rows,answers)
    p=output_valid(out);p.mkdir()
    private=[dict(row,operator_category=CODES[a],authenticity="NOT_AUTHENTICATED") for row,a in zip(rows,answers)]
    (p/"PRIVATE_Unlinked_Web_Triage.json").write_text(json.dumps(private,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    (p/"Phase_29_4E_Triage_Aggregate.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",action="append",required=True,type=Path)
    ap.add_argument("--zip",action="append",default=[],type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--confirm-same-local-metadata-scope",action="store_true")
    a=ap.parse_args()
    try:
        require(a.confirm_same_local_metadata_scope,"LOCAL_SCOPE_CONFIRMATION_REQUIRED")
        verify(quiet=True)
        c,d=load_prior();output_valid(a.out)
        r,rows=inventory(a.root,a.zip,private_index=True)
        print("Current unlinked web-format occurrences:",r["unlinked_format_counts"]["WEB_CAPTURE_FORMAT"])
        rows=check_scan(r,rows,c)
        answers=prompt(rows)
        save(a.out,r,rows,answers)
        print("Triage saved. Share ONLY Phase_29_4E_Triage_Aggregate.json after review.")
        return 0
    except (KeyboardInterrupt,EOFError):
        print("CANCELLED: no completed triage saved");return 2
    except (GateError,OSError,ValueError,RuntimeError,KeyError,TypeError) as e:
        print("BLOCKED:",str(e) if isinstance(e,GateError) else "PACKAGE_OR_IO_VALIDATION");return 1

if __name__=="__main__":raise SystemExit(main())
