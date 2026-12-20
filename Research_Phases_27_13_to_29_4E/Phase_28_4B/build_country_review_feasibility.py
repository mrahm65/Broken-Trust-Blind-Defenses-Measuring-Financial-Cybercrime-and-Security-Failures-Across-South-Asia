"""Aggregate-only capacity check for a proposed independent-review pilot.

No raw dataset, sampled IDs, reviewer records, split assignments, or training.
"""
import argparse
import hashlib
import json
from pathlib import Path

COUNTRIES = ("Bangladesh", "India", "Pakistan")
NORMAL = "REPORTED_NONSPAM_OR_NORMAL"
PROMO = "REPORTED_PROMOTION"
SPAM = "REPORTED_GENERIC_SPAM"
FRAUD = "REPORTED_FRAUD_OR_SMISHING_CANDIDATE"
MIXED = "REPORTED_MIXED_SPAM_SCAM_CANDIDATE"
ROLES = (NORMAL, PROMO, SPAM, FRAUD, MIXED)
PILOT_ROLES = (NORMAL, FRAUD)
TARGET_PER_STRATUM = 20
SUPPORT_FIELDS = ("eligible_exact_groups", "eligible_coarse_groups",
                  "reported_role_exact_group_counts",
                  "coarse_group_support_by_reported_role_nonexclusive",
                  "mixed_reported_role_coarse_groups")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def count(value):
    check(type(value) is int and value >= 0, "INVALID_COUNT")
    return value


def validate_support(s):
    check(set(s) == set(SUPPORT_FIELDS), "UNEXPECTED_SUPPORT_FIELDS")
    n = count(s["eligible_exact_groups"])
    g = count(s["eligible_coarse_groups"])
    m = count(s["mixed_reported_role_coarse_groups"])
    r, c = s["reported_role_exact_group_counts"], s["coarse_group_support_by_reported_role_nonexclusive"]
    check(set(r) == set(c) == set(ROLES), "ROLE_UNIVERSE_MISMATCH")
    check(sum(map(count, r.values())) == n, "EXACT_ROLE_CONSERVATION")
    check(m <= g <= n, "COARSE_COUNT_INVALID")
    for role in ROLES:
        check(count(c[role]) <= min(count(r[role]), g), "ROLE_SUPPORT_INVALID")
        check(bool(c[role]) == bool(r[role]), "ROLE_SUPPORT_PRESENCE")
    check(g + m <= sum(c.values()) <= g + (len(ROLES)-1)*m,
          "COARSE_MEMBERSHIP_CONSERVATION")
    return s


def add_support(parts):
    return {
        k: (sum(p[k] for p in parts) if k not in SUPPORT_FIELDS[2:4]
            else {r: sum(p[k][r] for p in parts) for r in ROLES})
        for k in SUPPORT_FIELDS
    }


def make_plan(report):
    check(report["phase"] == "D8.2D.28.4B" and
          report["status"] == "COUNTRY_HOLDOUT_SUPPORT_FEASIBILITY_COMPLETE" and
          report["previous_aggregates_reconciled"] is True, "UPSTREAM_NOT_READY")
    check(all(report[k] is False for k in ("samples_drawn", "split_assignments_exported",
                                            "model_training", "release_authorized")) and
          count(report["independent_gold_labels"]) == count(report["metrics"]) == 0,
          "UNEXPECTED_UPSTREAM_ACTIVITY")
    pools = report["country_exclusive_pool_by_archive_country"]
    check(set(pools) == set(COUNTRIES), "COUNTRY_UNIVERSE_MISMATCH")
    for p in pools.values():
        validate_support(p)
    attr = report["exclusive_attrition_exact_groups"]
    check(set(attr) == {"multiple_reported_roles", "single_role_cross_country_coarse_group",
                        "single_role_country_exclusive_coarse_group"}, "ATTRITION_FIELDS")
    check(sum(map(count, attr.values())) == count(report["all_exact_groups"]),
          "ATTRITION_CONSERVATION")
    cross = count(report["cross_country_coarse_groups"])
    cross_exact = count(report["all_exact_groups_in_cross_country_coarse_groups"])
    check(cross <= cross_exact <= report["all_exact_groups"], "CROSS_COUNTRY_COUNTS")
    check(0 <= cross_exact-attr["single_role_cross_country_coarse_group"] <=
          attr["multiple_reported_roles"], "CROSS_COUNTRY_MULTIROLE_COUNTS")
    totals = add_support(list(pools.values()))
    check(totals["eligible_exact_groups"] == attr["single_role_country_exclusive_coarse_group"],
          "COUNTRY_SUM_MISMATCH")
    check(cross + totals["eligible_coarse_groups"] <= count(report["all_coarse_groups"]),
          "COARSE_SUM_MISMATCH")
    folds = report["hypothetical_country_holdouts"]
    check(len(folds) == 3 and {f["held_out_archive_country"] for f in folds} == set(COUNTRIES),
          "FOLD_COVERAGE")
    for f in folds:
        h = f["held_out_archive_country"]
        check(f["hypothetical_test"] == pools[h] and
              f["hypothetical_development"] == add_support([pools[c] for c in COUNTRIES if c != h]),
              "FOLD_RECONCILIATION")
        check(count(f["exact_key_crossings"]) == count(f["coarse_key_crossings"]) == 0,
              "FOLD_CROSSINGS")
    common = [r for r in ROLES if all(pools[c]["coarse_group_support_by_reported_role_nonexclusive"][r] > 0
                                       for c in COUNTRIES)]
    check(set(PILOT_ROLES) <= set(common), "NO_COMMON_PILOT_SUPPORT")
    strata = []
    for c in COUNTRIES:
        p = pools[c]
        for role in PILOT_ROLES:
            support = p["coarse_group_support_by_reported_role_nonexclusive"][role]
            # Any mixed retained coarse group could contribute to this role.
            # The subtraction is a guaranteed lower bound, not an exact count.
            lower = max(0, support - p["mixed_reported_role_coarse_groups"])
            strata.append({"archive_country": c, "reported_role": role,
                           "eligible_exact_groups": p["reported_role_exact_group_counts"][role],
                           "nonexclusive_coarse_support": support,
                           "pure_retained_coarse_support_lower_bound": lower,
                           "pure_retained_coarse_support_upper_bound": support,
                           "proposed_group_quota": TARGET_PER_STRATUM,
                           "quota_supported_by_lower_bound": lower >= TARGET_PER_STRATUM})
    return {
        "phase": "D8.2D.28.4C", "classification": "RESTRICTED_INTERNAL_AGGREGATE",
        "status": "PROPOSED_PILOT_CAPACITY_CHECK_COMPLETE",
        "common_reported_roles": common,
        "pilot_strata": strata,
        "proposed_primary_group_budget": len(strata)*TARGET_PER_STRATUM,
        "proposed_independent_rating_workload": 2*len(strata)*TARGET_PER_STRATUM,
        "all_quotas_supported_by_lower_bounds": all(s["quota_supported_by_lower_bound"] for s in strata),
        "interpretation": "Pure only among retained single-role exact members; original excluded members may have other roles. Bounds are not a sample or an exact pool enumeration.",
        "independent_gold_labels": 0, "samples_drawn": False,
        "split_assignments_exported": False, "reviewer_packets_created": False,
        "model_training": False, "metrics": 0, "release_authorized": False,
        "pilot_approved": False,
    }


def run(source, out):
    here = Path(__file__).resolve().parent
    expected = json.loads((here/"Phase_28_4B_Actual_Console_Summary.json").read_text(encoding="utf-8-sig"))
    local_bytes = source.read_bytes()
    actual = json.loads(local_bytes.decode("utf-8-sig"))
    # Match every original reported field; supplement metadata is excluded.
    original = {k: v for k, v in expected.items() if k not in
                {"evidence", "prior_summary_sha256", "derived_aggregate_checks"}}
    check(actual == original, "LOCAL_28_4B_AGGREGATE_MISMATCH")
    out = out.resolve()
    check(not out.exists() and not any((p/".git").exists() for p in (out,*out.parents)),
          "OUTPUT_EXISTS_OR_INSIDE_GIT")
    plan = make_plan(actual)
    plan["local_28_4B_input_sha256"] = hashlib.sha256(local_bytes).hexdigest()
    out.mkdir(parents=True, exist_ok=False)
    (out/"Phase_28_4C_Proposed_Pilot_Capacity.json").write_text(
        json.dumps(plan, indent=2)+"\n", encoding="utf-8")
    return plan


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--input", type=Path, required=True)
    a.add_argument("--out", type=Path, required=True)
    args = a.parse_args()
    try:
        plan = run(args.input,args.out)
    except (OSError, ValueError, KeyError, TypeError):
        print("BLOCKED: AGGREGATE_INPUT_OR_OUTPUT_VALIDATION_FAILED")
        return 2
    print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
