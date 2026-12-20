"""Provisional role aggregation only. No gold labels, raw export, or training."""
import argparse
import hashlib
import itertools
import json
import types
from collections import Counter, defaultdict
from pathlib import Path

BASE_SHA256 = "073212ad2e9c2dceb5485e2ea117ad7316bd27fb3e3a9bfc86d9fd92864a2e3c"
IDS = ("BD_BTTC", "BD_FSD", "IN01", "IN02", "IN03", "IN04", "PK01")
NORMAL = "REPORTED_NONSPAM_OR_NORMAL"
PROMO = "REPORTED_PROMOTION"
SPAM = "REPORTED_GENERIC_SPAM"
FRAUD = "REPORTED_FRAUD_OR_SMISHING_CANDIDATE"
MIXED = "REPORTED_MIXED_SPAM_SCAM_CANDIDATE"
ROLES = (NORMAL, PROMO, SPAM, FRAUD, MIXED)
MAPPING = {
    "BD_BTTC": {"ham": NORMAL, "promo": PROMO, "spam": SPAM},
    "BD_FSD": {"ham": NORMAL, "scam": FRAUD},
    "IN01": {"0": NORMAL, "1": MIXED},
    "IN02": {"ham": NORMAL, "spam": SPAM},
    "IN03": {"ham": NORMAL, "smishing": FRAUD, "spam": SPAM},
    "IN04": {"ham": NORMAL, "spam": SPAM},
    "PK01": {"fraud": FRAUD, "promotional": PROMO, "normal": NORMAL},
}


def load_base(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASE_SHA256:
        raise ValueError("BASE_HASH_MISMATCH")
    base = types.ModuleType("pinned_phase28_3")
    base.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), base.__dict__)
    return base


def mapped_sets(source, native_groups):
    # Exact normalized keys are held only in local memory.
    return {key: frozenset(MAPPING[source][label] for label in labels)
            for key, labels in native_groups.items()}


def bucket_relation(a, b):
    if a == b:
        return "equal_role_sets"
    if a.isdisjoint(b):
        return "disjoint_role_sets"
    return "intersecting_unequal_role_sets"


def normal_vs_explicit_candidate(a, b):
    # Broad reported-role contrast only; not an independently verified contradiction.
    return (NORMAL in a and FRAUD in b) or (FRAUD in a and NORMAL in b)


def compare_groups(native, roles):
    out = []
    for a, b in itertools.combinations(sorted(native), 2):
        keys = set(native[a]) & set(native[b])
        c = Counter({"equal_role_sets": 0, "disjoint_role_sets": 0,
                     "intersecting_unequal_role_sets": 0})
        raw_mismatch = same_role_raw_mismatch = contrast = 0
        for key in keys:
            x, y = roles[a][key], roles[b][key]
            relation = bucket_relation(x, y)
            c[relation] += 1
            diff = native[a][key] != native[b][key]
            raw_mismatch += diff
            same_role_raw_mismatch += diff and relation == "equal_role_sets"
            contrast += normal_vs_explicit_candidate(x, y)
        if sum(c.values()) != len(keys):
            raise ValueError("PAIR_CONSERVATION")
        out.append(dict(source_a=a, source_b=b, shared_exact_groups=len(keys),
                        literal_label_set_mismatch=raw_mismatch,
                        literal_mismatch_equal_role_sets=same_role_raw_mismatch,
                        reported_normal_vs_explicit_candidate=contrast, **c))
    return out


def global_role_summary(role_sets):
    merged = defaultdict(set)
    owners = defaultdict(set)
    source_multirole = set()
    for sid, groups in role_sets.items():
        for key, labels in groups.items():
            merged[key].update(labels)
            owners[key].add(sid)
            if len(labels) > 1:
                source_multirole.add(key)
    counts = Counter({role: 0 for role in ROLES})
    multi = cross_multi = both = 0
    for key, v in merged.items():
        if len(v) == 1:
            counts[next(iter(v))] += 1
        else:
            multi += 1
            cross_multi += len(owners[key]) > 1
            both += NORMAL in v and FRAUD in v
    if sum(counts.values()) + multi != len(merged):
        raise ValueError("GLOBAL_CONSERVATION")
    return {"exact_groups": len(merged), "single_role_group_counts": dict(counts),
            "multiple_reported_role_groups": multi,
            "multiple_reported_role_groups_seen_in_multiple_sources": cross_multi,
            "multiple_reported_role_groups_with_within_source_multiplicity": len(source_multirole),
            "groups_containing_reported_normal_and_explicit_candidate": both}


def run(root, prior, out, auth, reference_root, confirm):
    if not confirm:
        raise ValueError("CONFIRM_AGGREGATE_LABEL_SCOPE_REQUIRED")
    here = Path(__file__).resolve().parent
    base = load_base(here.parent / "audit_cross_country_lineage.py")
    out = base.output_dir(out)
    h = json.loads((here.parent / "Actual_Seven_Source_Results_Supplement" /
                    "Phase_28_3H_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    prev = json.loads((here / "Phase_28_3I_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    specs = base.load_specs(prior)
    approved = base.local_authorization(auth)
    base.need(set(specs) == set(IDS) == set(approved), "SEVEN_SOURCE_AUTHORIZATION_REQUIRED")
    profiles, overlap, native, roles, cache, per_source = {}, {}, {}, {}, {}, []
    row_total = Counter({r: 0 for r in ROLES})
    for sid in IDS:
        spec = specs[sid]
        base.need(set(spec["labels"]) == set(MAPPING[sid]), "ROLE_MAP_NOT_EXHAUSTIVE")
        raw = base.member_bytes(root, spec, cache)
        ext = Path(spec["member"]).suffix.lower()
        ref = reference_root / (sid + ext)
        if ref.is_file():
            base.need(base.sha_file(ref) == spec["member_sha"], "REFERENCE_BYTE_MISMATCH")
        elif sid not in ("BD_BTTC", "BD_FSD"):
            raise ValueError("REQUIRED_REFERENCE_MISSING")
        fields, rows = base.table(raw, ext)
        sc = base.schema(fields)
        summary, exact, coarse = base.profile_rows(fields, rows, sc, spec, approved[sid])
        profiles[sid] = dict(source=sid, **summary)
        overlap[sid] = (exact, coarse)
        native[sid] = exact
        roles[sid] = mapped_sets(sid, exact)
        rc = Counter({r: 0 for r in ROLES})
        for raw_label, count in summary["source_label_counts"].items():
            rc[MAPPING[sid][raw_label]] += count
        row_total.update(rc)
        per_source.append({"source": sid, "rows_including_blanks": summary["rows"],
                           "blank_text_rows": summary["blank_text_rows"],
                           "reported_role_row_counts": dict(rc),
                           "exact_groups": len(exact),
                           "exact_groups_with_multiple_reported_roles": sum(len(v)>1 for v in roles[sid].values())})
    if list(profiles.values()) != h["source_profiles"]:
        raise ValueError("PROFILE_RECONCILIATION_FAILED")
    fields = ("source_a", "source_b", "shared_exact_normalized_groups",
              "shared_typed_coarse_groups", "shared_typed_coarse_groups_without_shared_exact_key",
              "shared_exact_groups_with_different_source_label_sets")
    pairs = [{k: r[k] for k in fields} for r in base.pairwise(overlap, specs)]
    if pairs != h["pairwise_overlap"]:
        raise ValueError("PAIR_RECONCILIATION_FAILED")
    glob = global_role_summary(roles)
    if glob["exact_groups"] != prev["exact"]["distinct_keys"]:
        raise ValueError("GLOBAL_EXACT_RECONCILIATION_FAILED")
    coarse_count = len(set().union(*(set(v[1]) for v in overlap.values())))
    if coarse_count != prev["typed_coarse"]["distinct_keys"]:
        raise ValueError("GLOBAL_COARSE_RECONCILIATION_FAILED")
    if sum(row_total.values()) != prev["source_records"]:
        raise ValueError("ROW_CONSERVATION_FAILED")
    diagnostics = compare_groups(native, roles)
    if sum(x["literal_label_set_mismatch"] for x in diagnostics) != 3742:
        raise ValueError("RAW_LABEL_MISMATCH_RECONCILIATION_FAILED")
    report = {"phase": "D8.2D.28.4A", "classification": "RESTRICTED_INTERNAL_AGGREGATE",
              "status": "PROVISIONAL_SOURCE_ROLE_HARMONIZATION_AUDIT_COMPLETE",
              "source_count": len(profiles), "pair_count": len(pairs),
              "profiles_pairs_and_global_counts_reconciled": True,
              "mapping_version": "28.4A-v1-provisional-source-claims",
              "role_map": MAPPING, "reported_role_row_counts_including_blank": dict(row_total),
              "per_source": per_source, "pairwise_role_set_diagnostics": diagnostics,
              "global_exact_role_summary": glob,
              "interpretation": "Provisional categories of source claims, not independent truth; mismatches are review flags, not adjudicated errors.",
              "independent_gold_labels": 0, "samples_drawn": False,
              "model_training": False, "metrics": 0, "release_authorized": False}
    out.mkdir(parents=True, exist_ok=False)
    (out / "Phase_28_4A_Aggregate.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    for name in ("root", "prior", "out", "authorization", "reference-root"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--confirm-aggregate-label-scope", action="store_true")
    a = ap.parse_args()
    try:
        report = run(a.root, a.prior, a.out, a.authorization, a.reference_root, a.confirm_aggregate_label_scope)
    except Exception:
        print("BLOCKED: LOCAL_AUTHORIZATION_OR_RECONCILIATION_FAILED")
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
