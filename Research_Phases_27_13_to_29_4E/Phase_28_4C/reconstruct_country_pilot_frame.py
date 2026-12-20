"""D8.2D.28.4D: local aggregate frame freeze, no selection or reviewer packets."""
import argparse
import hashlib
import json
import types
from collections import defaultdict, Counter
from pathlib import Path

B_SCRIPT_SHA = "a334180d586a94ab5bae885f26fdf903ed0d3fdbfe15990fed6fccd9b23605a9"
C_SCRIPT_SHA = "7c965365d9441d2a7d4a81eb2fa4ffb1306d9d77b950a8f0cd0541fc5face1b6"
COUNTRIES = ("Bangladesh", "India", "Pakistan")
NORMAL = "REPORTED_NONSPAM_OR_NORMAL"
FRAUD = "REPORTED_FRAUD_OR_SMISHING_CANDIDATE"
PILOT_ROLES = (NORMAL,FRAUD)
QUOTA = 20

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def pinned(path, fingerprint):
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==fingerprint,"UPSTREAM_SCRIPT_HASH_MISMATCH")
    mod=types.ModuleType(path.stem)
    mod.__file__=str(path)
    exec(compile(raw,str(path),"exec"),mod.__dict__)
    return mod

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def frame_counts(roles,families,country_map,bounds,role_names):
    need(set(roles)==set(families)==set(country_map),"SOURCE_SET_MISMATCH")
    need(set(country_map.values())==set(COUNTRIES),"COUNTRY_MAP_MISMATCH")
    owners=defaultdict(set)
    merged=defaultdict(set)
    exact_family={}
    coarse_exact=defaultdict(set)
    for sid in sorted(roles):
        seen=set()
        for key, labs in roles[sid].items():
            need(bool(labs) and set(labs)<=set(role_names),"UNKNOWN_ROLE")
            owners[key].add(sid)
            merged[key].update(labs)
        for fam,keys in families[sid].items():
            need(bool(keys),"EMPTY_COARSE_GROUP")
            for key in keys:
                need(key not in seen and key in roles[sid],"SOURCE_MEMBERSHIP_MISMATCH")
                seen.add(key)
                need(key not in exact_family or exact_family[key]==fam,"INCONSISTENT_COARSE_KEY")
                exact_family[key]=fam
                coarse_exact[fam].add(key)
        need(seen==set(roles[sid]),"SOURCE_COVERAGE_MISMATCH")
    pure=defaultdict(dict)
    mixed=Counter()
    attr=Counter({"multiple_reported_roles":0,"single_role_cross_country_coarse_group":0,
                  "single_role_country_exclusive_coarse_group":0})
    cross=0
    for fam,keys in coarse_exact.items():
        countries={country_map[s] for key in keys for s in owners[key]}
        shared=len(countries)>1
        cross+=shared
        retained={}
        for key in keys:
            if len(merged[key])!=1:
                attr["multiple_reported_roles"]+=1
            elif shared:
                attr["single_role_cross_country_coarse_group"]+=1
            else:
                attr["single_role_country_exclusive_coarse_group"]+=1
                retained[key]=next(iter(merged[key]))
        if not retained:
            continue
        country=next(iter(countries))
        categories=set(retained.values())
        if len(categories)!=1:
            mixed[country]+=1
            continue
        role=next(iter(categories))
        pure[(country,role)][fam]=set(retained)
    need(sum(attr.values())==len(merged),"ATTRITION_CONSERVATION")
    # Commitment over the primary sampling universe; only one aggregate SHA is exported.
    # Never export per-group keys, hashes, data or selection identifiers.
    commitment=hashlib.sha256()
    counts=[]
    for country in COUNTRIES:
        for role in role_names:
            groups=pure[(country,role)]
            counts.append({"archive_country":country,"reported_role":role,
                           "pure_retained_coarse_groups":len(groups),
                           "retained_exact_members_in_pure_groups":sum(len(v) for v in groups.values())})
            if role in PILOT_ROLES:
                for fam,keys in sorted(groups.items(),key=lambda x:json.dumps(x[0],ensure_ascii=True,sort_keys=True)):
                    payload=json.dumps([country,role,fam,[[k,sorted(owners[k])] for k in sorted(keys)]],
                        ensure_ascii=True,separators=(",",":"),sort_keys=True).encode("utf-8")
                    commitment.update(len(payload).to_bytes(8,"big"))
                    commitment.update(payload)
    bound_by={(x["archive_country"],x["reported_role"]):x for x in bounds}
    primary=[]
    for s in counts:
        k=(s["archive_country"],s["reported_role"])
        if k not in bound_by:
            continue
        b=bound_by[k]; n=s["pure_retained_coarse_groups"]
        need(b["pure_retained_coarse_support_lower_bound"]<=n<=b["pure_retained_coarse_support_upper_bound"],
             "FRAME_OUTSIDE_PRIOR_BOUNDS")
        need(b["proposed_group_quota"]==QUOTA and n>=QUOTA,"QUOTA_NOT_FEASIBLE")
        primary.append({**s,"proposed_quota":QUOTA,
                        "group_selection_probability_if_approved":f"{QUOTA}/{n}"})
    need(len(primary)==len(bound_by)==6 and set(bound_by)=={(c,r) for c in COUNTRIES for r in PILOT_ROLES},
         "PRIMARY_STRATUM_COVERAGE")
    return {"global_exact_groups":len(merged),"global_coarse_groups":len(coarse_exact),
            "cross_country_coarse_groups":cross,"exclusive_attrition_exact_groups":dict(attr),
            "mixed_retained_coarse_groups_by_country":{c:mixed[c] for c in COUNTRIES},
            "pure_retained_support_all_roles":counts,"primary_strata":primary,
            "primary_frame_sha256":commitment.hexdigest()}

def run(root,prior,out,auth,reference_root,holdout,capacity,confirm):
    need(confirm,"CONFIRM_AGGREGATE_FRAME_SCOPE_REQUIRED")
    here=Path(__file__).resolve().parent
    parent=here.parent
    b=pinned(parent/"Actual_Label_Role_Results_Supplement"/"audit_country_holdout_feasibility.py",B_SCRIPT_SHA)
    c=pinned(parent/"Actual_Country_Holdout_Results_Supplement"/"build_country_review_feasibility.py",C_SCRIPT_SHA)
    ra=b.load_pinned(parent/"Actual_Global_Union_Results_Supplement"/"audit_source_label_harmonization.py")
    base=ra.load_base(parent/"audit_cross_country_lineage.py")
    out=base.output_dir(out)
    prior_a=read_json(parent/"Actual_Label_Role_Results_Supplement"/"Phase_28_4A_Actual_Console_Summary.json")
    prior_h=read_json(parent/"Actual_Seven_Source_Results_Supplement"/"Phase_28_3H_Actual_Console_Summary.json")
    actual_b=read_json(holdout)
    actual_c=read_json(capacity)
    expected_c=read_json(here/"Phase_28_4C_Actual_Console_Summary.json")
    expected_c={k:v for k,v in expected_c.items() if k not in ("evidence","prior_capacity_projection_sha256")}
    need(actual_c==expected_c,"ACTUAL_CAPACITY_MISMATCH")
    need(hashlib.sha256(holdout.read_bytes()).hexdigest()==actual_c["local_28_4B_input_sha256"],
         "HOLDOUT_FINGERPRINT_MISMATCH")
    expected_plan=c.make_plan(actual_b)
    expected_plan["local_28_4B_input_sha256"]=actual_c["local_28_4B_input_sha256"]
    need(actual_c==expected_plan,"CAPACITY_RECONCILIATION_FAILED")
    specs=base.load_specs(prior); approved=base.local_authorization(auth)
    need(set(specs)==set(ra.IDS)==set(approved),"AUTHORIZATION_REQUIRED")
    profiles=[]; overlap={}; native={}; roles={}; fam={}; countries={}; cache={}
    for sid in ra.IDS:
        spec=specs[sid]
        need(set(spec["labels"])==set(ra.MAPPING[sid]),"ROLE_MAP_MISMATCH")
        raw=base.member_bytes(root,spec,cache)
        ext=Path(spec["member"]).suffix.lower()
        ref=reference_root/(sid+ext)
        if ref.is_file():
            need(base.sha_file(ref)==spec["member_sha"],"REFERENCE_MISMATCH")
        elif sid not in ("BD_BTTC","BD_FSD"):
            raise ValueError("REFERENCE_MISSING")
        fields,rows=base.table(raw,ext)
        summary,exact,coarse=base.profile_rows(fields,rows,base.schema(fields),spec,approved[sid])
        profiles.append(dict(source=sid,**summary))
        overlap[sid]=(exact,coarse);native[sid]=exact
        roles[sid]=ra.mapped_sets(sid,exact);fam[sid]=coarse;countries[sid]=spec["country"]
    need(profiles==prior_h["source_profiles"],"PROFILE_MISMATCH")
    pair_fields=("source_a","source_b","shared_exact_normalized_groups","shared_typed_coarse_groups",
                 "shared_typed_coarse_groups_without_shared_exact_key","shared_exact_groups_with_different_source_label_sets")
    pairs=[{k:r[k] for k in pair_fields} for r in base.pairwise(overlap,specs)]
    need(pairs==prior_h["pairwise_overlap"] and ra.compare_groups(native,roles)==prior_a["pairwise_role_set_diagnostics"]
         and ra.global_role_summary(roles)==prior_a["global_exact_role_summary"],"PRIOR_ROLE_MISMATCH")
    rec=b.feasibility(roles,fam,countries,ra.ROLES)
    need(all(actual_b[k]==v for k,v in rec.items()),"HOLDOUT_RECONCILIATION_FAILED")
    result=frame_counts(roles,fam,countries,actual_c["pilot_strata"],ra.ROLES)
    need(result["global_exact_groups"]==actual_b["all_exact_groups"] and
         result["global_coarse_groups"]==actual_b["all_coarse_groups"] and
         result["cross_country_coarse_groups"]==actual_b["cross_country_coarse_groups"] and
         result["exclusive_attrition_exact_groups"]==actual_b["exclusive_attrition_exact_groups"],
         "FRAME_COUNTS_RECONCILIATION_FAILED")
    for country in COUNTRIES:
        need(result["mixed_retained_coarse_groups_by_country"][country]==
             actual_b["country_exclusive_pool_by_archive_country"][country]["mixed_reported_role_coarse_groups"],
             "MIXED_FRAME_COUNT_MISMATCH")
    report={"phase":"D8.2D.28.4D","classification":"RESTRICTED_INTERNAL_AGGREGATE",
            "status":"PRIMARY_FRAME_COUNTS_RECONSTRUCTED_NO_DRAW",
            "previous_aggregates_reconciled":True,**result,"proposed_group_budget":120,
            "pilot_approved":False,"prior_pilot_overlap_verified":False,
            "independent_gold_labels":0,"samples_drawn":False,
            "reviewer_packets_created":False,"split_assignments_exported":False,
            "model_training":False,"metrics":0,"release_authorized":False}
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_28_4D_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report

def main():
    ap=argparse.ArgumentParser()
    for n in ("root","prior","out","authorization","reference-root","holdout","capacity"):
        ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--confirm-aggregate-frame-scope",action="store_true")
    a=ap.parse_args()
    try:
        result=run(a.root,a.prior,a.out,a.authorization,a.reference_root,a.holdout,a.capacity,
                   a.confirm_aggregate_frame_scope)
    except Exception:
        print("BLOCKED: LOCAL_AUTHORIZATION_OR_FRAME_RECONCILIATION_FAILED")
        return 2
    print(json.dumps(result,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
