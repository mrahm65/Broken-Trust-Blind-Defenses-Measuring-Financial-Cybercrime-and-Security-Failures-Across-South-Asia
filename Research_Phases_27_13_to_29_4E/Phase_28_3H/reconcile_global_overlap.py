"""Restricted offline aggregate reconciliation; never export raw messages or keys."""
import argparse
import hashlib
import itertools
import json
import types
from pathlib import Path

BASE_SHA256 = "073212ad2e9c2dceb5485e2ea117ad7316bd27fb3e3a9bfc86d9fd92864a2e3c"
SOURCE_IDS = ("BD_BTTC", "BD_FSD", "IN01", "IN02", "IN03", "IN04", "PK01")


def load_base(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASE_SHA256:
        raise ValueError("BASE_AUDIT_HASH_MISMATCH")
    mod = types.ModuleType("pinned_phase28_3")
    mod.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), mod.__dict__)
    return mod


def reconcile_key_sets(key_sets):
    """Return counts only; keys are held in memory."""
    ids = sorted(key_sets)
    membership = {}
    for sid in ids:
        for key in key_sets[sid]:
            membership.setdefault(key, set()).add(sid)
    multiplicity = {str(i): 0 for i in range(1, len(ids) + 1)}
    for owners in membership.values():
        multiplicity[str(len(owners))] += 1
    triples = []
    for a, b, c in itertools.combinations(ids, 3):
        count = len(key_sets[a] & key_sets[b] & key_sets[c])
        if count:
            triples.append({"sources": [a, b, c], "shared_groups": count})
    total = sum(len(keys) for keys in key_sets.values())
    if sum(int(n)*v for n,v in multiplicity.items()) != total:
        raise ValueError("MULTIPLICITY_CONSERVATION_FAILED")
    return {"distinct_keys": len(membership), "sum_per_source_keys": total,
            "source_multiplicity_counts": multiplicity,
            "nonzero_triple_intersections": triples}


def validate_expected(profiles, pairs, expected):
    observed = {sid: dict({"source": sid}, **profile) for sid, profile in profiles.items()}
    wanted = {p["source"]: p for p in expected["source_profiles"]}
    if observed != wanted:
        raise ValueError("SOURCE_PROFILE_RECONCILIATION_FAILED")
    # The supplement contains counts and source IDs rather than raw membership.
    fields = ("source_a", "source_b", "shared_exact_normalized_groups",
              "shared_typed_coarse_groups", "shared_typed_coarse_groups_without_shared_exact_key",
              "shared_exact_groups_with_different_source_label_sets")
    reduced = [{k: r[k] for k in fields} for r in pairs]
    if reduced != expected["pairwise_overlap"]:
        raise ValueError("PAIRWISE_RECONCILIATION_FAILED")


def run(root, prior, out, auth, reference_root):
    here = Path(__file__).resolve().parent
    base = load_base(here.parent / "audit_cross_country_lineage.py")
    out = base.output_dir(out)
    expected = json.loads((here / "Phase_28_3H_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    specs = base.load_specs(prior)
    approved = base.local_authorization(auth)
    base.need(set(specs) == set(SOURCE_IDS) and set(approved) == set(SOURCE_IDS),
              "ALL_SEVEN_AUTHORIZATIONS_REQUIRED")
    profiles, groups, cache = {}, {}, {}
    for sid in SOURCE_IDS:
        spec = specs[sid]
        raw = base.member_bytes(root, spec, cache)
        ext = Path(spec["member"]).suffix.lower()
        ref = reference_root / (sid + ext)
        # Bangladesh matches were previously retained in separate 27.13F records.
        # If supplied for any source, reference must match; India/Pakistan required here.
        if ref.is_file():
            base.need(base.sha_file(ref) == spec["member_sha"], "REFERENCE_BYTE_MISMATCH")
        elif sid not in ("BD_BTTC", "BD_FSD"):
            raise ValueError("REQUIRED_REFERENCE_MISSING")
        fields, rows = base.table(raw, ext)
        sc = base.schema(fields)
        summary, exact, coarse = base.profile_rows(fields, rows, sc, spec, approved[sid])
        profiles[sid] = summary
        groups[sid] = (exact, coarse)
    pairs = base.pairwise(groups, specs)
    validate_expected(profiles, pairs, expected)
    exact = reconcile_key_sets({s: set(groups[s][0]) for s in SOURCE_IDS})
    coarse = reconcile_key_sets({s: set(groups[s][1]) for s in SOURCE_IDS})
    nonempty = sum(p["nonempty_rows"] for p in profiles.values())
    bounds = expected["derived_totals"]
    for observed, key in [(exact["distinct_keys"], "distinct_exact_normalized_groups_across_seven_range"),
                          (coarse["distinct_keys"], "distinct_typed_coarse_groups_across_seven_range")]:
        low, high = bounds[key]
        if not low <= observed <= high:
            raise ValueError("UNION_BOUND_RECONCILIATION_FAILED")
    report = {"phase": "D8.2D.28.3I", "classification": "RESTRICTED_INTERNAL_AGGREGATE",
              "status": "SEVEN_SOURCE_AGGREGATE_UNION_RECONCILED",
              "source_count": len(profiles), "pair_count": len(pairs),
              "source_profiles_and_pairs_match_28_3H": True,
              "source_records": sum(p["rows"] for p in profiles.values()),
              "nonempty_records": nonempty, "exact": exact, "typed_coarse": coarse,
              "global_nonempty_duplicate_excess": nonempty - exact["distinct_keys"],
              "independent_gold_labels": 0, "samples_drawn": False,
              "model_training": False, "metrics": 0, "release_authorized": False}
    out.mkdir(parents=True, exist_ok=False)
    (out / "Phase_28_3I_Global_Union_Aggregate.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    for name in ("root", "prior", "out", "authorization", "reference-root"):
        ap.add_argument("--" + name, type=Path, required=True)
    a = ap.parse_args()
    try:
        report = run(a.root, a.prior, a.out, a.authorization, a.reference_root)
    except Exception:
        # Do not echo exceptions that might contain private content or paths.
        print("BLOCKED: LOCAL_VALIDATION_OR_RECONCILIATION_FAILED")
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
