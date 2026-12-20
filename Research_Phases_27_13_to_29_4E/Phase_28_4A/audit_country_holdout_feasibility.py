"""Aggregate feasibility only. No actual sample, stored split, model or gold labels."""
import argparse
import hashlib
import json
import types
from collections import Counter, defaultdict
from pathlib import Path

ROLE_AUDIT_SHA = "1d422bf230dc92c55b558d887e4680d34994351128b9743323ed7824aec56b2d"
COUNTRIES = ("Bangladesh", "India", "Pakistan")


def load_pinned(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ROLE_AUDIT_SHA:
        raise ValueError("ROLE_AUDIT_HASH_MISMATCH")
    mod = types.ModuleType("pinned_role_audit")
    mod.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), mod.__dict__)
    return mod


def feasibility(roles, families, country_map, role_names):
    # Key/role membership only in local memory; summary contains counts.
    combined = defaultdict(set)
    source_owners = defaultdict(set)
    exact_to_coarse = {}
    coarse_members = defaultdict(set)
    for sid in sorted(roles):
        for exact, labs in roles[sid].items():
            combined[exact].update(labs)
            source_owners[exact].add(sid)
        for coarse, keys in families[sid].items():
            for exact in keys:
                if exact in exact_to_coarse and exact_to_coarse[exact] != coarse:
                    raise ValueError("COARSE_MAPPING_NONDETERMINISTIC")
                exact_to_coarse[exact] = coarse
                coarse_members[coarse].add(exact)
    if set(exact_to_coarse) != set(combined):
        raise ValueError("EXACT_COARSE_COVERAGE_MISMATCH")
    # Country ownership computed BEFORE any role exclusion.
    coarse_countries = {coarse:{country_map[s] for e in keys for s in source_owners[e]}
                        for coarse,keys in coarse_members.items()}
    countries = sorted(set(country_map.values()))
    eligible = {c: defaultdict(set) for c in countries}
    exclusion = Counter({"multiple_reported_roles":0, "single_role_cross_country_coarse_group":0,
                         "single_role_country_exclusive_coarse_group":0})
    cross_country = {k for k,v in coarse_countries.items() if len(v)>1}
    for exact, labs in combined.items():
        coarse = exact_to_coarse[exact]
        if len(labs) != 1:
            exclusion["multiple_reported_roles"] += 1
        elif coarse in cross_country:
            exclusion["single_role_cross_country_coarse_group"] += 1
        else:
            exclusion["single_role_country_exclusive_coarse_group"] += 1
            country = next(iter(coarse_countries[coarse]))
            eligible[country][coarse].add(exact)
    if sum(exclusion.values()) != len(combined):
        raise ValueError("GLOBAL_ATTRITION_CONSERVATION_FAILED")
    def support(coarse_dict):
        rc = Counter({r:0 for r in role_names})
        gc = Counter({r:0 for r in role_names})
        mixed = 0
        for keys in coarse_dict.values():
            group_roles = set()
            for exact in keys:
                label = next(iter(combined[exact]))
                rc[label] += 1
                group_roles.add(label)
            gc.update(group_roles)
            mixed += len(group_roles)>1
        return {"eligible_exact_groups":sum(rc.values()),"eligible_coarse_groups":len(coarse_dict),
                "reported_role_exact_group_counts":dict(rc),
                "coarse_group_support_by_reported_role_nonexclusive":dict(gc),
                "mixed_reported_role_coarse_groups":mixed}
    folds=[]
    for c in countries:
        test=eligible[c]
        dev={coarse:keys for other in countries if other!=c for coarse,keys in eligible[other].items()}
        if set(test)&set(dev):
            raise ValueError("COUNTRY_COARSE_LEAKAGE")
        folds.append({"held_out_archive_country":c, "hypothetical_test":support(test),
                      "hypothetical_development":support(dev), "exact_key_crossings":0,"coarse_key_crossings":0})
    return {"all_exact_groups":len(combined),"all_coarse_groups":len(coarse_members),
            "cross_country_coarse_groups":len(cross_country),
            "all_exact_groups_in_cross_country_coarse_groups":sum(len(coarse_members[k]) for k in cross_country),
            "exclusive_attrition_exact_groups":dict(exclusion),
            "country_exclusive_pool_by_archive_country":{c:support(eligible[c]) for c in countries},
            "hypothetical_country_holdouts":folds,
            "note":"Single reported role is not gold. Coarse groups may contain multiple valid roles. Counts refer to archive-country designations, not verified origin."}


def run(root, prior, out, auth, reference_root, confirm):
    if not confirm:
        raise ValueError("CONFIRM_SCOPE_REQUIRED")
    here=Path(__file__).resolve().parent
    ra=load_pinned(here.parent/"Actual_Global_Union_Results_Supplement"/"audit_source_label_harmonization.py")
    base=ra.load_base(here.parent/"audit_cross_country_lineage.py")
    out=base.output_dir(out)
    expected=json.loads((here/"Phase_28_4A_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    h=json.loads((here.parent/"Actual_Seven_Source_Results_Supplement"/"Phase_28_3H_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    union=json.loads((here.parent/"Actual_Global_Union_Results_Supplement"/"Phase_28_3I_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    specs=base.load_specs(prior); approved=base.local_authorization(auth)
    base.need(set(specs)==set(ra.IDS)==set(approved),"AUTHORIZATION_REQUIRED")
    profiles=[]; overlap={}; native={}; roles={}; fam={}; countries={}; cache={}
    for sid in ra.IDS:
        spec=specs[sid]
        base.need(set(spec["labels"])==set(ra.MAPPING[sid]),"LABEL_MAP_MISMATCH")
        raw=base.member_bytes(root,spec,cache)
        ext=Path(spec["member"]).suffix.lower(); ref=reference_root/(sid+ext)
        if ref.is_file():
            base.need(base.sha_file(ref)==spec["member_sha"],"REFERENCE_MISMATCH")
        elif sid not in ("BD_BTTC","BD_FSD"):
            raise ValueError("REFERENCE_MISSING")
        fields,rows=base.table(raw,ext); sc=base.schema(fields)
        summary,exact,coarse=base.profile_rows(fields,rows,sc,spec,approved[sid])
        profiles.append(dict(source=sid,**summary));overlap[sid]=(exact,coarse)
        native[sid]=exact;roles[sid]=ra.mapped_sets(sid,exact);fam[sid]=coarse;countries[sid]=spec["country"]
    if profiles!=h["source_profiles"]:
        raise ValueError("PROFILE_MISMATCH")
    fields=("source_a","source_b","shared_exact_normalized_groups","shared_typed_coarse_groups",
            "shared_typed_coarse_groups_without_shared_exact_key","shared_exact_groups_with_different_source_label_sets")
    pairs=[{k:r[k] for k in fields} for r in base.pairwise(overlap,specs)]
    if pairs!=h["pairwise_overlap"] or ra.compare_groups(native,roles)!=expected["pairwise_role_set_diagnostics"] or ra.global_role_summary(roles)!=expected["global_exact_role_summary"]:
        raise ValueError("PRIOR_AGGREGATE_MISMATCH")
    if tuple(sorted(set(countries.values())))!=COUNTRIES:
        raise ValueError("COUNTRY_MAP_MISMATCH")
    result=feasibility(roles,fam,countries,ra.ROLES)
    if result["all_exact_groups"]!=union["exact"]["distinct_keys"] or result["all_coarse_groups"]!=union["typed_coarse"]["distinct_keys"]:
        raise ValueError("UNION_MISMATCH")
    if result["exclusive_attrition_exact_groups"]["multiple_reported_roles"]!=expected["global_exact_role_summary"]["multiple_reported_role_groups"]:
        raise ValueError("ROLE_ATTRITION_MISMATCH")
    report={"phase":"D8.2D.28.4B","classification":"RESTRICTED_INTERNAL_AGGREGATE",
            "status":"COUNTRY_HOLDOUT_SUPPORT_FEASIBILITY_COMPLETE",
            "previous_aggregates_reconciled":True,**result,
            "independent_gold_labels":0,"samples_drawn":False,"split_assignments_exported":False,
            "model_training":False,"metrics":0,"release_authorized":False}
    out.mkdir(parents=True,exist_ok=False)
    (out/"Phase_28_4B_Aggregate.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    return report


def main():
    ap=argparse.ArgumentParser()
    for name in ("root","prior","out","authorization","reference-root"):
        ap.add_argument("--"+name,type=Path,required=True)
    ap.add_argument("--confirm-aggregate-feasibility-scope",action="store_true")
    a=ap.parse_args()
    try:
        report=run(a.root,a.prior,a.out,a.authorization,a.reference_root,a.confirm_aggregate_feasibility_scope)
    except Exception:
        print("BLOCKED: LOCAL_AUTHORIZATION_OR_RECONCILIATION_FAILED")
        return 2
    print(json.dumps(report,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
