"""Local, offline inventory of prior publisher HTML files; not a scam-artifact verifier."""
import argparse
import csv
import hashlib
import json
import os
import re
import stat
import zipfile
import zlib
import lzma
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT=Path(__file__).resolve().parent
REFERENCE=ROOT/"Phase_29_4_Publisher_Archive_Reference_Register.csv"
NAME=re.compile(r"BD-P11-(?:00[1-9]|01[0-9]|020)-Publisher\.html", re.I)
HEX=re.compile(r"[a-f0-9]{64}")
MAX_ENTRIES=250000
MAX_DEPTH=24
MAX_BYTES=2*1024*1024
MAX_CANDIDATES=500
MAX_ZIP_BYTES=512*1024*1024
STATUSES=("EXACT_MATCH_ONLY","EXACT_MATCH_WITH_OTHER_NONMATCHING_OR_UNREADABLE_COPIES",
          "FOUND_NO_EXACT_MATCH","UNREADABLE_ONLY","NOT_LOCATED_WITHIN_SCANNED_SCOPE",
          "NOT_LOCATED_PARTIAL_SCOPE")

class GateError(ValueError):
    pass

def need(ok,code):
    if not ok:
        raise GateError(code)

def references(path=REFERENCE, expected_count=20):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        need(r.fieldnames==["filename","expected_bytes","expected_sha256","document_type"],"REFERENCE_SCHEMA")
        entries=list(r)
    need(len(entries)==expected_count,"REFERENCE_COUNT")
    result={}
    for row in entries:
        name=row["filename"]
        need(NAME.fullmatch(name) is not None,"REFERENCE_NAME")
        need(row["document_type"]=="PUBLISHER_ARTICLE_HTML","REFERENCE_TYPE")
        need(isinstance(row["expected_sha256"],str) and HEX.fullmatch(row["expected_sha256"]) is not None,"REFERENCE_HASH")
        size=int(row["expected_bytes"])
        need(0<size<=MAX_BYTES,"REFERENCE_SIZE")
        key=name.casefold()
        need(key not in result,"REFERENCE_DUPLICATE")
        result[key]=(size,row["expected_sha256"])
    if expected_count==20:
        need(set(result)=={f"bd-p11-{i:03d}-publisher.html" for i in range(1,21)},"REFERENCE_FRAME")
    return result

def is_link(st):
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st,"st_file_attributes",0)&0x400)

def safe_input(path, directory):
    """Physical local path only; exclude symlinks/junctions and Git checkout ancestors."""
    original=Path(path).absolute()
    for part in (original,*original.parents):
        st=part.lstat()
        need(not is_link(st),"LINK_INPUT_BLOCKED")
        need(part.name.lower() != ".git" and not (part/".git").exists(),"GIT_INPUT_BLOCKED")
    if directory:
        need(original.is_dir(),"ROOT_NOT_DIRECTORY")
    else:
        need(original.is_file() and original.suffix.lower()==".zip","ZIP_INPUT_REQUIRED")
        need(original.stat().st_size<=MAX_ZIP_BYTES,"ZIP_SIZE_LIMIT")
    return original

def same_file_state(a,b):
    return (a.st_size,a.st_mtime_ns,a.st_dev,a.st_ino)==(b.st_size,b.st_mtime_ns,b.st_dev,b.st_ino)

def hash_stream(f,size,digest):
    # Never read more than the expected length plus one byte.
    h=hashlib.sha256()
    count=0
    while count<=size:
        b=f.read(min(65536,size+1-count))
        if not b:
            break
        count+=len(b)
        h.update(b)
    return "matched" if count==size and h.hexdigest()==digest else "mismatch"

def inspect_file(path,expected):
    try:
        before=path.lstat()
        if is_link(before) or not stat.S_ISREG(before.st_mode):
            return "unreadable"
        size,digest=expected
        if before.st_size!=size:
            return "mismatch"
        with path.open("rb") as f:
            opened=os.fstat(f.fileno())
            if not same_file_state(before,opened):
                return "unreadable"
            status=hash_stream(f,size,digest)
            after=os.fstat(f.fileno())
        return status if same_file_state(opened,after) and same_file_state(after,path.lstat()) else "unreadable"
    except OSError:
        return "unreadable"

def safe_member(info):
    name=info.filename.replace("\\","/")
    parts=PurePosixPath(name).parts
    unix_mode=(info.external_attr>>16)&0xffff
    return (not info.is_dir() and not name.startswith("/") and bool(parts)
            and all(part not in (".","..") and ":" not in part for part in parts)
            and not stat.S_ISLNK(unix_mode) and not info.flag_bits&1)

def inspect_member(z,info,expected):
    size,digest=expected
    if not safe_member(info):
        return "unreadable"
    if info.file_size!=size:
        return "mismatch"
    try:
        with z.open(info,"r") as f:
            return hash_stream(f,size,digest)
    except (OSError,RuntimeError,ValueError,zipfile.BadZipFile,NotImplementedError,EOFError,zlib.error,lzma.LZMAError):
        return "unreadable"

def scan(reference,roots,zips,max_entries=MAX_ENTRIES,max_depth=MAX_DEPTH,max_candidates=MAX_CANDIDATES):
    need(bool(roots or zips),"NO_INPUT_SCOPE")
    need(0<max_entries<=MAX_ENTRIES and 0<=max_depth<=MAX_DEPTH and 0<max_candidates<=MAX_CANDIDATES,"INVALID_BUDGET")
    stats=Counter()
    matches={key:Counter() for key in reference}
    seen_dirs=set()
    seen_files=set()
    seen_zips=set()
    complete=True
    stop=False
    def record(key,state):
        nonlocal stop,complete
        matches[key][state]+=1
        stats["candidate_copies_checked"]+=1
        if state=="unreadable":
            complete=False
        if stats["candidate_copies_checked"]>=max_candidates:
            stats["candidate_budget_reached"]+=1
            complete=False
            stop=True
    def entry():
        nonlocal stop,complete
        if stats["entries_examined"]>=max_entries:
            stats["entry_budget_reached"]+=1
            complete=False
            stop=True
            return False
        stats["entries_examined"]+=1
        return True
    for inp in roots:
        if stop:
            break
        try:
            root=safe_input(inp,True)
        except (OSError,GateError):
            stats["root_unavailable_or_blocked"]+=1
            complete=False
            continue
        stats["directory_roots_accepted"]+=1
        todo=[(root,0)]
        while todo and not stop:
            parent,depth=todo.pop()
            key=os.path.normcase(str(parent))
            if key in seen_dirs:
                continue
            seen_dirs.add(key)
            try:
                st=parent.lstat()
                if is_link(st) or (parent/".git").exists() or parent.name.lower()==".git":
                    stats["linked_or_git_directories_skipped"]+=1
                    continue
                with os.scandir(parent) as entries:
                    for e in entries:
                        if not entry():
                            break
                        path=Path(e.path)
                        name=e.name.casefold()
                        try:
                            st=e.stat(follow_symlinks=False)
                            if is_link(st):
                                stats["linked_entries_skipped"]+=1
                                if name in reference:
                                    record(name,"unreadable")
                                if stop: break
                                continue
                            if stat.S_ISDIR(st.st_mode):
                                if name==".git" or name=="__pycache__":
                                    stats["excluded_directory_entries"]+=1
                                    continue
                                if depth>=max_depth:
                                    stats["depth_limit_directories_skipped"]+=1
                                    complete=False
                                else:
                                    todo.append((path,depth+1))
                            elif name in reference:
                                identity=os.path.normcase(str(path))
                                if identity not in seen_files:
                                    seen_files.add(identity)
                                    record(name,inspect_file(path,reference[name]))
                                    if stop: break
                        except OSError:
                            stats["directory_entry_errors"]+=1
                            complete=False
                stats["directories_examined"]+=1
            except OSError:
                stats["directory_read_errors"]+=1
                complete=False
    for inp in zips:
        if stop:
            break
        try:
            path=safe_input(inp,False)
        except (GateError,OSError):
            stats["zip_unavailable_or_blocked"]+=1
            complete=False
            continue
        ident=os.path.normcase(str(path))
        if ident in seen_zips:
            continue
        seen_zips.add(ident)
        try:
            with zipfile.ZipFile(path) as z:
                infos=z.infolist()
                if len(infos)>max_entries-stats["entries_examined"]:
                    stats["zip_member_budget_skipped"]+=1
                    complete=False
                    continue
                stats["zip_files_opened"]+=1
                # Duplicate member paths (case-normalized) are ambiguous, even if bytes match.
                counts=Counter(i.filename.replace("\\","/").casefold() for i in infos)
                for i in infos:
                    if not entry(): break
                    name=PurePosixPath(i.filename.replace("\\","/")).name.casefold()
                    if name not in reference or i.is_dir():
                        continue
                    if counts[i.filename.replace("\\","/").casefold()]>1:
                        record(name,"unreadable")
                    else:
                        record(name,inspect_member(z,i,reference[name]))
                    if stop: break
        except (OSError,zipfile.BadZipFile,RuntimeError,ValueError,NotImplementedError,zlib.error,lzma.LZMAError):
            stats["zip_read_errors"]+=1
            complete=False
    counts=Counter()
    for c in matches.values():
        if c["matched"]:
            status=STATUSES[1] if c["mismatch"] or c["unreadable"] else STATUSES[0]
        elif c["mismatch"]:
            status=STATUSES[2]
        elif c["unreadable"]:
            status=STATUSES[3]
        else:
            status=STATUSES[4] if complete else STATUSES[5]
        counts[status]+=1
    matched=sum(1 for c in matches.values() if c["matched"])
    exact_bytes=sum(reference[k][0] for k,c in matches.items() if c["matched"])
    # Only aggregates leave memory; no paths, member names, case IDs, or content.
    result={
        "phase":"D8.2D.29.4B",
        "classification":"RESTRICTED_INTERNAL_AGGREGATE",
        "status":"LOCAL_PUBLISHER_ARCHIVE_INVENTORY_COMPLETE" if complete else "LOCAL_PUBLISHER_ARCHIVE_INVENTORY_PARTIAL",
        "reference_document_count":len(reference),
        "reference_expected_total_bytes":sum(v[0] for v in reference.values()),
        "publisher_article_documents_with_at_least_one_exact_copy":matched,
        "unique_expected_publisher_article_bytes_confirmed":exact_bytes,
        "document_status_counts":{s:counts[s] for s in STATUSES},
        "matching_copy_count":sum(c["matched"] for c in matches.values()),
        "nonmatching_copy_count":sum(c["mismatch"] for c in matches.values()),
        "unreadable_copy_count":sum(c["unreadable"] for c in matches.values()),
        "scan_coverage_complete_within_declared_supported_scope":complete,
        "directory_roots_supplied":len(roots),"zip_paths_supplied":len(zips),
        "scan_counts":{k:stats[k] for k in ("directory_roots_accepted","root_unavailable_or_blocked",
            "directories_examined","entries_examined","linked_or_git_directories_skipped",
            "linked_entries_skipped","excluded_directory_entries","depth_limit_directories_skipped",
            "directory_entry_errors","directory_read_errors","zip_files_opened",
            "zip_unavailable_or_blocked","zip_read_errors","zip_member_budget_skipped",
            "entry_budget_reached","candidate_copies_checked","candidate_budget_reached")},
        "observation_scope":"Prior registered publisher HTML only; regular files and explicitly supplied nonnested ZIPs; no HTML parsing",
        "verified_original_scam_artifacts_from_this_scan":0,
        "paid_transaction_or_decision_time_verified_from_this_scan":0,
        "historical_actor_access_verified_from_this_scan":0,
        "independently_verified_legitimate_workflow_controls_from_this_scan":0,
        "independent_gold_labels":0,"samples_drawn":False,"model_training":False,
        "detection_metrics":0,"release_authorized":False,
    }
    assert sum(result["document_status_counts"].values())==len(reference)
    return result

def write_report(result,path):
    p=Path(path).absolute()
    need(not p.exists(),"OUTPUT_ALREADY_EXISTS")
    need(p.parent.is_dir(),"OUTPUT_PARENT_MISSING")
    for a in p.parents:
        need(not is_link(a.lstat()),"OUTPUT_LINK_BLOCKED")
        need(a.name.lower()!=".git" and not (a/".git").exists(),"OUTPUT_GIT_BLOCKED")
    p.mkdir()
    (p/"Phase_29_4B_Local_Publisher_Archive_Aggregate.json").write_bytes((json.dumps(result,indent=2)+"\n").encode("utf-8"))
    with (p/"Phase_29_4B_Local_Document_Status_Counts.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f);w.writerow(["status","registered_documents"])
        w.writerows(result["document_status_counts"].items())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",action="append",default=[],type=Path,help="Authorized local folder (repeatable)")
    ap.add_argument("--zip",action="append",default=[],type=Path,help="Explicit local ZIP to inspect without extraction")
    ap.add_argument("--out",required=True,type=Path,help="New private local aggregate directory")
    ap.add_argument("--confirm-local-inventory-scope",action="store_true",
        help="Confirm that the selected local holdings may be inventoried and rehashed")
    a=ap.parse_args()
    try:
        need(a.confirm_local_inventory_scope,"LOCAL_INVENTORY_SCOPE_CONFIRMATION_REQUIRED")
        from verify_package import verify
        verify(quiet=True)
        # Validate output location before reading source bytes; write_report checks again.
        need(not a.out.exists(),"OUTPUT_ALREADY_EXISTS")
        need(a.out.absolute().parent.is_dir(),"OUTPUT_PARENT_MISSING")
        for part in a.out.absolute().parents:
            need(not is_link(part.lstat()),"OUTPUT_LINK_BLOCKED")
            need(part.name.lower()!=".git" and not (part/".git").exists(),"OUTPUT_GIT_BLOCKED")
        result=scan(references(),a.root,a.zip)
        result["reference_register_sha256"]=hashlib.sha256(REFERENCE.read_bytes()).hexdigest()
        write_report(result,a.out)
        print(json.dumps(result,indent=2))
        return 0
    except (GateError,OSError,ValueError,RuntimeError):
        # Gate errors are fixed codes; do not leak filenames or private paths.
        import sys
        e=sys.exc_info()[1]
        print("BLOCKED:",str(e) if isinstance(e,GateError) else "PACKAGE_OR_IO_VALIDATION")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
