"""Phase 29.4C — bounded offline filename/metadata discovery only.
No file contents, URLs, archive member bytes, images, messages or payment records opened.
ZIP central directories only. No authenticity or eligibility decision.
"""
import argparse
import csv
import json
import os
import re
import stat
import zipfile
from collections import Counter
from pathlib import Path,PurePosixPath

CASE=re.compile(r"(?<![A-Za-z0-9])BD[-_]P11[-_](00[1-9]|01[0-9]|020)(?![0-9])",re.I)
PUBLISHER=re.compile(r"BD-P11-(?:00[1-9]|01[0-9]|020)-Publisher\.html",re.I)
FORMATS={
    "IMAGE_MEDIA":{".png",".jpg",".jpeg",".webp",".gif",".bmp",".tif",".tiff",".svg",".mp4",".mov",".mkv",".webm",".wav",".mp3",".m4a",".ogg"},
    "WEB_CAPTURE_FORMAT":{".html",".htm",".mhtml",".mht",".warc",".har",".wacz"},
    "MESSAGE_EXPORT_FORMAT":{".eml",".msg",".mbox",".sms"},
    "STRUCTURED_RECORD_FORMAT":{".csv",".tsv",".json",".jsonl",".xml",".xlsx",".xls",".db",".sqlite",".sqlite3",".log"},
    "DOCUMENT_FORMAT":{".pdf",".docx",".doc",".txt",".md",".rtf",".odt"},
    "ARCHIVE_FORMAT":{".zip",".gz",".7z",".rar",".tar"},
}
KIND_BY_SUFFIX={e:k for k,es in FORMATS.items() for e in es}
KINDS=tuple(FORMATS)+("OTHER_FORMAT",)
MAX_ENTRIES=250000
MAX_DEPTH=24
MAX_INDEX=40000
MAX_ZIP_BYTES=512*1024*1024
EXCLUDED={"d8_human_annotation","d8_private_provider_snapshots",".git","__pycache__"}

class GateError(ValueError):
    pass

def require(ok,code):
    if not ok: raise GateError(code)

def linked(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st,"st_file_attributes",0)&0x400)

def safe_path(path,is_dir):
    p=Path(path).absolute()
    for a in (p,*p.parents):
        require(not linked(a.lstat()),"LINK_BLOCKED")
        require(a.name.lower()!=".git" and not (a/".git").exists(),"GIT_BLOCKED")
    require(p.is_dir() if is_dir else p.is_file(),"INPUT_TYPE")
    if not is_dir:
        require(p.suffix.lower()==".zip" and p.stat().st_size<=MAX_ZIP_BYTES,"ZIP_TYPE_OR_SIZE")
    return p

def tag(rel):
    ids=set(CASE.findall(str(rel)))
    if len(ids)==1:
        return next(iter(ids)),"SINGLE_CASE_FILENAME_HINT"
    return None,"AMBIGUOUS_MULTIPLE_CASE_HINTS" if ids else "NO_RECOGNIZED_CASE_HINT"

def kind(name):
    return KIND_BY_SUFFIX.get(Path(name).suffix.lower(),"OTHER_FORMAT")

def member_safe(i):
    path=i.filename.replace("\\","/")
    parts=PurePosixPath(path).parts
    return (not i.is_dir() and not path.startswith("/") and bool(parts)
            and all(x not in ("..",".") and ":" not in x for x in parts)
            and not stat.S_ISLNK((i.external_attr>>16)&0xffff))

def inventory(roots,archives,limit=MAX_ENTRIES,depth_limit=MAX_DEPTH,index_limit=MAX_INDEX,private_index=False):
    require(bool(roots or archives),"NO_SCOPE")
    require(0<limit<=MAX_ENTRIES and 0<=depth_limit<=MAX_DEPTH and 0<index_limit<=MAX_INDEX,"INVALID_BUDGET")
    stats=Counter(); groups=Counter(); formats=Counter(); unlinked=Counter(); ambiguous=Counter()
    by_case={f"{i:03d}":Counter() for i in range(1,21)}
    rows=[]; complete=True; stop=False; seen_dirs=set(); seen_files=set(); seen_zips=set()
    def record(label,name,size,path,member=""):
        nonlocal complete,stop
        case,relation=tag(label)
        k=kind(name)
        if PUBLISHER.fullmatch(name):
            stats["registered_publisher_filename_occurrences_excluded"]+=1
            return
        groups[relation]+=1
        if relation=="SINGLE_CASE_FILENAME_HINT":
            formats[k]+=1
            by_case[case][k]+=1
        elif relation=="AMBIGUOUS_MULTIPLE_CASE_HINTS":
            ambiguous[k]+=1
        else:
            unlinked[k]+=1
        if private_index and relation!="NO_RECOGNIZED_CASE_HINT":
            if len(rows)>=index_limit:
                stats["private_index_limit_reached"]+=1; complete=False; stop=True; return
            rows.append({"case_hint":case or "AMBIGUOUS","linkage_basis":relation,
                        "format_hint":k,"size_bytes":size,"local_path_PRIVATE":str(path),
                        "zip_member_PRIVATE":member,"verification_status":"UNVERIFIED_FILENAME_OR_FORMAT_HINT_ONLY"})
    def entry():
        nonlocal complete,stop
        if stats["entries_examined"]>=limit:
            stats["entry_limit_reached"]+=1;complete=False;stop=True;return False
        stats["entries_examined"]+=1;return True
    for root_arg in roots:
        if stop: break
        try: root=safe_path(root_arg,True)
        except (OSError,GateError): stats["root_blocked_or_unavailable"]+=1;complete=False;continue
        stats["roots_accepted"]+=1
        dirs=[(root,0)]
        while dirs and not stop:
            d,depth=dirs.pop(); dkey=os.path.normcase(str(d))
            if dkey in seen_dirs: continue
            seen_dirs.add(dkey)
            try:
                if linked(d.lstat()) or (d/".git").exists():
                    stats["linked_or_git_skipped"]+=1;continue
                with os.scandir(d) as entries:
                    for e in entries:
                        if not entry(): break
                        path=Path(e.path)
                        try:
                            st=e.stat(follow_symlinks=False)
                            if linked(st): stats["linked_or_git_skipped"]+=1;continue
                            if stat.S_ISDIR(st.st_mode):
                                if e.name.lower() in EXCLUDED:
                                    stats["excluded_directories"]+=1;continue
                                if depth>=depth_limit:
                                    stats["depth_limit_reached"]+=1;complete=False
                                else: dirs.append((path,depth+1))
                            elif stat.S_ISREG(st.st_mode):
                                fkey=os.path.normcase(str(path))
                                if fkey in seen_files:continue
                                seen_files.add(fkey)
                                stats["regular_file_occurrences_examined"]+=1
                                # Root name can itself carry a case ID; no higher ancestor used.
                                label=root.name+"/"+path.relative_to(root).as_posix()
                                record(label,e.name,st.st_size,path)
                                if stop: break
                        except OSError:
                            stats["entry_read_errors"]+=1;complete=False
                stats["directories_examined"]+=1
            except OSError:
                stats["directory_read_errors"]+=1;complete=False
    for arg in archives:
        if stop:break
        try:p=safe_path(arg,False)
        except (OSError,GateError):stats["zip_blocked_or_unavailable"]+=1;complete=False;continue
        key=os.path.normcase(str(p))
        if key in seen_zips:continue
        seen_zips.add(key)
        try:
            with zipfile.ZipFile(p) as z:
                infos=z.infolist()
                if len(infos)>limit-stats["entries_examined"]:
                    stats["zip_member_budget_skipped"]+=1;complete=False;continue
                stats["zips_examined"]+=1
                dup=Counter(i.filename.replace("\\","/").casefold() for i in infos)
                for i in infos:
                    if not entry():break
                    if i.is_dir():continue
                    if not member_safe(i) or dup[i.filename.replace("\\","/").casefold()]>1:
                        stats["unsafe_or_duplicate_zip_members_skipped"]+=1;complete=False;continue
                    name=PurePosixPath(i.filename.replace("\\","/")).name
                    stats["zip_file_member_occurrences_examined"]+=1
                    record(p.name+"/"+i.filename,name,i.file_size,p,i.filename)
                    if stop:break
        except (OSError,zipfile.BadZipFile,RuntimeError,ValueError,NotImplementedError):
            stats["zip_read_errors"]+=1;complete=False
    assert sum(formats.values())==groups["SINGLE_CASE_FILENAME_HINT"]
    assert sum(unlinked.values())==groups["NO_RECOGNIZED_CASE_HINT"]
    assert sum(ambiguous.values())==groups["AMBIGUOUS_MULTIPLE_CASE_HINTS"]
    coverage={k:sum(1 for c in by_case.values() if c[k]) for k in KINDS}
    result={
        "phase":"D8.2D.29.4C",
        "classification":"RESTRICTED_INTERNAL_AGGREGATE",
        "status":"METADATA_DISCOVERY_COMPLETE_WITHIN_DECLARED_SCOPE" if complete else "METADATA_DISCOVERY_PARTIAL",
        "scan_coverage_complete_within_supported_scope":complete,
        "case_reference_count":20,
        "directory_roots_supplied":len(roots),"zip_paths_supplied":len(archives),
        "scan_counts":{k:stats[k] for k in ("roots_accepted","root_blocked_or_unavailable","directories_examined",
            "entries_examined","regular_file_occurrences_examined","registered_publisher_filename_occurrences_excluded",
            "linked_or_git_skipped","excluded_directories","depth_limit_reached","entry_read_errors","directory_read_errors",
            "entry_limit_reached","zips_examined","zip_file_member_occurrences_examined","zip_blocked_or_unavailable",
            "zip_member_budget_skipped","unsafe_or_duplicate_zip_members_skipped","zip_read_errors","private_index_limit_reached")},
        "nonpublisher_occurrences_by_case_hint":{k:groups[k] for k in ("SINGLE_CASE_FILENAME_HINT","AMBIGUOUS_MULTIPLE_CASE_HINTS","NO_RECOGNIZED_CASE_HINT")},
        "case_linked_nonpublisher_format_counts":{k:formats[k] for k in KINDS},
        "case_count_with_at_least_one_nonpublisher_filename_hint":sum(bool(c) for c in by_case.values()),
        "case_count_with_format_hint_nonexclusive":coverage,
        "ambiguous_case_hint_format_counts":{k:ambiguous[k] for k in KINDS},
        "unlinked_format_counts":{k:unlinked[k] for k in KINDS},
        "private_locator_index_requested":private_index,"private_locator_rows":len(rows),
        "private_locator_scope":"Single-case or ambiguous filename hints only; unlinked files not indexed",
        "counting_unit":"File or supported ZIP-member occurrences; no content deduplication, artifact authenticity or true case linkage",
        "verified_original_scam_artifacts_from_metadata_scan":0,
        "verified_payment_decision_times_from_metadata_scan":0,
        "verified_historical_actor_access_from_metadata_scan":0,
        "verified_matched_legitimate_workflows_from_metadata_scan":0,
        "independent_gold_labels":0,"samples_drawn":False,"model_training":False,"detection_metrics":0,"release_authorized":False,
    }
    return result,rows

def output_valid(p):
    p=Path(p).absolute()
    require(not p.exists() and not p.is_symlink(),"OUTPUT_EXISTS")
    require(p.parent.is_dir(),"OUTPUT_PARENT_MISSING")
    for a in p.parents:
        require(not linked(a.lstat()),"OUTPUT_LINK_BLOCKED")
        require(a.name.lower()!=".git" and not (a/".git").exists(),"OUTPUT_GIT_BLOCKED")
    return p

def save(result,rows,p):
    p=output_valid(p);p.mkdir()
    (p/"Phase_29_4C_Local_Metadata_Aggregate.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("utf-8"))
    if result["private_locator_index_requested"]:
        with (p/"PRIVATE_Case_Filename_Hints.csv").open("w",encoding="utf-8-sig",newline="") as f:
            keys=["case_hint","linkage_basis","format_hint","size_bytes","local_path_PRIVATE","zip_member_PRIVATE","verification_status"]
            w=csv.DictWriter(f,fieldnames=keys);w.writeheader()
            # Escape spreadsheet formula-like strings; use as inert text, not clickable links.
            for row in rows:
                w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@")) else v) for k,v in row.items()})

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",action="append",default=[],type=Path)
    ap.add_argument("--zip",action="append",default=[],type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--private-index",action="store_true")
    ap.add_argument("--confirm-local-inventory-scope",action="store_true")
    a=ap.parse_args()
    try:
        require(a.confirm_local_inventory_scope,"LOCAL_SCOPE_CONFIRMATION_REQUIRED")
        from verify_package import verify
        verify(quiet=True)
        output_valid(a.out)
        r,rows=inventory(a.root,a.zip,private_index=a.private_index)
        save(r,rows,a.out)
        print(json.dumps(r,indent=2))
        return 0
    except (GateError,OSError,ValueError,RuntimeError) as e:
        print("BLOCKED:",str(e) if isinstance(e,GateError) else "PACKAGE_OR_IO_VALIDATION")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
