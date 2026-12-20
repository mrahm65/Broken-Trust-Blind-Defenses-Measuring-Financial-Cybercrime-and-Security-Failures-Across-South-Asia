"""Phase 29.3: offline synthetic-only decision-evidence feasibility checks.
No detector, real input adapter, network operation, or sampling implementation.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATES = ("PRESENT_VERIFIED_PREDECISION", "ABSENT_VERIFIED_WITH_COVERAGE",
          "PRESENT_ONLY_RETROSPECTIVELY", "UNKNOWN_TIME", "UNKNOWN_ACCESS",
          "UNKNOWN_ARTIFACT", "NOT_APPLICABLE")
PRESENT, ABSENT, LATE, UTIME, UACCESS, UART, NA = STATES
RESOLVED = {PRESENT, ABSENT, LATE}
SIGNALS = ("ORIGINAL_MESSAGE", "REQUEST_CONTEXT", "AUTHORIZATION_CONTEXT",
           "CONFIRMATION_CONTEXT")
MECHANISMS = {"MESSAGE_PAYMENT", "IN_PERSON_PAYMENT"}
ENDPOINT_ACTORS = {
    "PAYER_AUTHORIZATION": {"USER", "PROVIDER", "MESSAGING_PLATFORM"},
    "RECIPIENT_ACCEPTANCE": {"MERCHANT", "PROVIDER"},
}
PARTITIONS = {"DEVELOPMENT", "TEST"}
ID = re.compile(r"^SYN_[A-Z0-9_]{1,64}$")
HEX = re.compile(r"^[a-f0-9]{64}$")
UTC = re.compile(r"^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
EP_KEYS = {"episode_id", "mechanism", "channel", "language", "start_utc",
           "endpoints", "provenance_group", "template_group", "exact_group",
           "partition", "fixture_role", "pair_id"}
OBS_KEYS = {"episode_id", "endpoint", "actor", "signal", "artifact_id",
            "artifact_sha256", "artifact_type", "observation",
            "provenance_verified", "integrity_verified", "episode_match_verified",
            "review_status", "access_basis", "access_window", "evidence_time",
            "availability_time", "capture_utc", "acquired_utc",
            "historical_availability_verified", "first_availability_verified",
            "precommit_order_verified", "coverage_window", "coverage_verified"}
FLAGS = {"provenance_verified", "integrity_verified", "episode_match_verified",
         "historical_availability_verified", "first_availability_verified",
         "precommit_order_verified", "coverage_verified"}

class GateError(ValueError):
    pass

def check(ok, code):
    if not ok:
        raise GateError(code)

def obj_keys(obj, keys, code):
    check(isinstance(obj, dict) and set(obj) == keys, code)

def syn_id(v):
    check(isinstance(v, str) and ID.fullmatch(v) is not None, "SYNTHETIC_ID_REQUIRED")

def one(v, choices, code):
    check(isinstance(v, str) and v in choices, code)

def timestamp(v):
    check(isinstance(v, str) and UTC.fullmatch(v) is not None, "INVALID_UTC")
    try:
        return datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise GateError("INVALID_UTC") from None

def interval(v):
    if v is None:
        return None
    check(isinstance(v, list) and len(v) == 2, "INVALID_INTERVAL")
    a, b = map(timestamp, v)
    check(a <= b, "REVERSED_INTERVAL")
    return a, b

def before(a, b, ordered=False):
    """Equality is allowed only at a documented exact, precommit instant."""
    return a[1] < b[0] or (ordered and a[0] == a[1] == b[0] == b[1])

def includes(outer, inner):
    return outer is not None and outer[0] <= inner[0] and outer[1] >= inner[1]

def valid_view(ep, endpoint, actor):
    return (endpoint in ep["endpoints"] and actor in ENDPOINT_ACTORS[endpoint]
            and not (actor == "MESSAGING_PLATFORM" and ep["mechanism"] != "MESSAGE_PAYMENT"))

def applicable(ep, endpoint, signal):
    if signal == "ORIGINAL_MESSAGE":
        return ep["mechanism"] == "MESSAGE_PAYMENT"
    if signal == "AUTHORIZATION_CONTEXT":
        return endpoint == "PAYER_AUTHORIZATION"
    if signal == "CONFIRMATION_CONTEXT":
        return endpoint == "RECIPIENT_ACCEPTANCE"
    return signal == "REQUEST_CONTEXT"

def unique_json(pairs):
    d = {}
    for k, v in pairs:
        check(k not in d, "DUPLICATE_JSON_KEY")
        d[k] = v
    return d

def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json,
                      parse_constant=lambda _: (_ for _ in ()).throw(GateError("NONFINITE_JSON")))

def validate(data):
    obj_keys(data, {"schema_version", "classification", "episodes", "observations"}, "SCHEMA_FIELDS")
    check(data["schema_version"] == "29.3.1", "SCHEMA_VERSION")
    check(data["classification"] == "SYNTHETIC_ONLY", "SYNTHETIC_ONLY")
    check(isinstance(data["episodes"], list) and 0 < len(data["episodes"]) <= 1000, "EPISODE_COUNT")
    check(isinstance(data["observations"], list) and len(data["observations"]) <= 100000, "OBSERVATION_COUNT")
    episodes = {}
    group_partitions = defaultdict(set)
    pairs = defaultdict(list)
    for ep in data["episodes"]:
        obj_keys(ep, EP_KEYS, "EPISODE_FIELDS")
        for k in ("episode_id", "provenance_group", "template_group", "exact_group"):
            syn_id(ep[k])
        check(ep["episode_id"] not in episodes, "DUPLICATE_EPISODE")
        one(ep["mechanism"], MECHANISMS, "MECHANISM")
        one(ep["channel"], {"SYN_MESSAGE", "SYN_IN_PERSON"}, "CHANNEL")
        check(ep["channel"] == ("SYN_MESSAGE" if ep["mechanism"] == "MESSAGE_PAYMENT" else "SYN_IN_PERSON"), "CHANNEL_MECHANISM")
        one(ep["language"], {"SYN_LANG_A", "SYN_LANG_B"}, "LANGUAGE")
        one(ep["partition"], PARTITIONS, "PARTITION")
        one(ep["fixture_role"], {"SYN_CASE", "SYN_CONTROL", "SYN_UNPAIRED"}, "FIXTURE_ROLE")
        start = timestamp(ep["start_utc"])
        ends = ep["endpoints"]
        check(isinstance(ends, dict) and bool(ends) and set(ends) <= set(ENDPOINT_ACTORS), "ENDPOINTS")
        for v in ends.values():
            iv = interval(v)
            check(iv is not None and start < iv[0], "ENDPOINT_BEFORE_START")
        if set(ends) == set(ENDPOINT_ACTORS):
            check(before(interval(ends["PAYER_AUTHORIZATION"]), interval(ends["RECIPIENT_ACCEPTANCE"])), "ENDPOINT_ORDER_UNRESOLVED")
        for k in ("provenance_group", "template_group", "exact_group"):
            group_partitions[k, ep[k]].add(ep["partition"])
        if ep["pair_id"] is not None:
            syn_id(ep["pair_id"])
            pairs[ep["pair_id"]].append(ep)
        else:
            check(ep["fixture_role"] == "SYN_UNPAIRED", "PAIR_REQUIRED")
        episodes[ep["episode_id"]] = ep
    check(all(len(p) == 1 for p in group_partitions.values()), "GROUP_PARTITION_CROSSING")
    for ps in pairs.values():
        check(len(ps) == 2 and {p["fixture_role"] for p in ps} == {"SYN_CASE", "SYN_CONTROL"}, "PAIR_STRUCTURE")
        for field in ("mechanism", "channel", "language", "partition"):
            check(len({p[field] for p in ps}) == 1, "PAIR_INCOMPATIBLE")
        check(set(ps[0]["endpoints"]) == set(ps[1]["endpoints"]), "PAIR_ENDPOINTS")
    observations = defaultdict(list)
    seen = set()
    artifact_hashes = {}
    digest_partitions = defaultdict(set)
    for o in data["observations"]:
        obj_keys(o, OBS_KEYS, "OBSERVATION_FIELDS")
        syn_id(o["episode_id"])
        syn_id(o["artifact_id"])
        check(isinstance(o["artifact_sha256"], str) and HEX.fullmatch(o["artifact_sha256"]) is not None, "HASH_FORMAT")
        # The mock digest binds a synthetic token, not real artifact bytes.
        check(o["artifact_sha256"] == hashlib.sha256(o["artifact_id"].encode("ascii")).hexdigest(), "MOCK_HASH_MISMATCH")
        check(o["episode_id"] in episodes, "UNKNOWN_EPISODE")
        ep = episodes[o["episode_id"]]
        one(o["endpoint"], set(ENDPOINT_ACTORS), "ENDPOINT")
        one(o["actor"], ENDPOINT_ACTORS[o["endpoint"]], "ACTOR_ENDPOINT")
        check(valid_view(ep, o["endpoint"], o["actor"]), "VIEW_NOT_ELIGIBLE")
        one(o["signal"], set(SIGNALS), "SIGNAL")
        check(applicable(ep, o["endpoint"], o["signal"]), "INAPPLICABLE_OBSERVATION")
        one(o["observation"], {"PRESENT", "ABSENT"}, "OBSERVATION")
        expected_type = ("MOCK_SCOPE_RECORD" if o["observation"] == "ABSENT" else
                         "MOCK_ORIGINAL_MESSAGE" if o["signal"] == "ORIGINAL_MESSAGE" else
                         "MOCK_AUTHORIZED_RECORD")
        check(o["artifact_type"] == expected_type, "ARTIFACT_SIGNAL")
        for k in FLAGS:
            check(type(o[k]) is bool, "BOOLEAN_REQUIRED")
        one(o["review_status"], {"SIMULATED_VERIFIED", "UNREVIEWED", "CONFLICT"}, "REVIEW_STATUS")
        one(o["access_basis"], {"SIMULATED_AUTHORIZED", "UNKNOWN", "SIMULATED_DENIED"}, "ACCESS_BASIS")
        for k in ("access_window", "evidence_time", "availability_time", "coverage_window"):
            interval(o[k])
        for k in ("capture_utc", "acquired_utc"):
            if o[k] is not None:
                timestamp(o[k])
        if o["capture_utc"] is not None and o["acquired_utc"] is not None:
            check(timestamp(o["capture_utc"]) <= timestamp(o["acquired_utc"]), "CAPTURE_ACQUISITION_ORDER")
        ev = interval(o["evidence_time"])
        if ev is not None:
            check(ev[0] >= timestamp(ep["start_utc"]), "EVIDENCE_BEFORE_EPISODE")
            if o["capture_utc"] is not None:
                check(ev[1] <= timestamp(o["capture_utc"]), "CAPTURE_BEFORE_EVIDENCE")
        check(not (o["observation"] == "PRESENT" and (o["coverage_verified"] or o["coverage_window"] is not None)),
              "PRESENT_CANNOT_CLAIM_ABSENCE_COVERAGE")
        check(not (o["observation"] == "ABSENT" and o["first_availability_verified"]), "ABSENCE_FIRST_AVAILABILITY")
        key = (o["episode_id"], o["endpoint"], o["actor"], o["signal"])
        recordkey = (*key, o["artifact_id"])
        check(recordkey not in seen, "DUPLICATE_OBSERVATION")
        seen.add(recordkey)
        identity = (o["episode_id"], o["artifact_type"], o["evidence_time"],
                    o["capture_utc"], o["acquired_utc"])
        check(artifact_hashes.setdefault(o["artifact_id"], identity) == identity, "ARTIFACT_ID_REUSED")
        digest_partitions[o["artifact_sha256"]].add(ep["partition"])
        observations[key].append(o)
    check(all(len(p) == 1 for p in digest_partitions.values()), "ARTIFACT_PARTITION_CROSSING")
    return episodes, observations, pairs

def classify_item(ep, endpoint, o):
    """Single mock observation. Return state and a fixed reason code."""
    if (not all(o[k] for k in ("provenance_verified", "integrity_verified", "episode_match_verified"))
            or o["review_status"] != "SIMULATED_VERIFIED"
            or o["capture_utc"] is None or o["acquired_utc"] is None):
        return UART, "UNVERIFIED_PROVENANCE_OR_REVIEW"
    if o["access_basis"] != "SIMULATED_AUTHORIZED" or o["access_window"] is None:
        return UACCESS, "LEGITIMATE_ACCESS_NOT_ESTABLISHED"
    dec = interval(ep["endpoints"][endpoint])
    access = interval(o["access_window"])
    event = interval(o["evidence_time"])
    avail = interval(o["availability_time"])
    if event is None or avail is None or not o["historical_availability_verified"]:
        return UTIME, "HISTORICAL_TIMING_UNESTABLISHED"
    if event[1] > avail[0]:
        return UTIME, "EVIDENCE_AVAILABILITY_ORDER_UNRESOLVED"
    if not includes(access, avail):
        return UACCESS, "AVAILABILITY_OUTSIDE_ACCESS_WINDOW"
    if o["observation"] == "ABSENT":
        # Absence measures the covered decision window, not evidence usable by a predictor.
        covered = interval(o["coverage_window"])
        target = (timestamp(ep["start_utc"]), dec[1])
        if not o["coverage_verified"] or not includes(covered, target):
            return UART, "ABSENCE_COVERAGE_INCOMPLETE"
        if not includes(access, target):
            return UACCESS, "ABSENCE_ACCESS_WINDOW_INCOMPLETE"
        if event[1] < dec[1] or covered[1] > event[1]:
            return UTIME, "ABSENCE_RECORD_DOES_NOT_COVER_WINDOW"
        return ABSENT, "FULL_SCOPE_VERIFIED_ABSENCE"
    if before(avail, dec, o["precommit_order_verified"]):
        if not includes(access, (avail[0], dec[1])):
            return UACCESS, "ACCESS_AT_DECISION_UNESTABLISHED"
        return PRESENT, "VERIFIED_AVAILABLE_AT_DECISION"
    if avail[0] > dec[1]:
        if not o["first_availability_verified"]:
            return UTIME, "LATE_CAPTURE_NOT_PROOF_OF_FIRST_AVAILABILITY"
        return LATE, "VERIFIED_FIRST_AVAILABLE_AFTER_DECISION"
    return UTIME, "DECISION_ORDER_UNRESOLVED"

def classify_signal(ep, endpoint, signal, obs):
    if not applicable(ep, endpoint, signal):
        return NA, "OUTSIDE_FROZEN_SIGNAL_SET"
    if not obs:
        return UART, "NO_TRUSTWORTHY_OBSERVATION"
    if any(o["review_status"] == "CONFLICT" for o in obs):
        return UART, "UNRESOLVED_REVIEW_CONFLICT"
    results = [classify_item(ep, endpoint, o) for o in obs]
    states = {s for s, _ in results}
    if PRESENT in states and (ABSENT in states or LATE in states):
        return UART, "CONTRADICTORY_VERIFIED_OBSERVATIONS"
    if PRESENT in states:
        return PRESENT, "VERIFIED_AVAILABLE_AT_DECISION"
    # Negatives do not establish resolved absence when another observation is uncertain.
    unknown = states - RESOLVED
    if unknown:
        for st in (UART, UACCESS, UTIME):
            if st in unknown:
                return st, "OBSERVATION_UNRESOLVED" if len(results) > 1 else results[0][1]
    if ABSENT in states:
        return ABSENT, "FULL_SCOPE_VERIFIED_ABSENCE"
    return LATE, "VERIFIED_FIRST_AVAILABLE_AFTER_DECISION"

def predecision_signal_set(states):
    """Only synthetic verified pre-decision presence is eligible, not absence or unknowns."""
    return frozenset(s for s, state in states.items() if state == PRESENT)

def evaluate(data):
    episodes, observations, pairs = validate(data)
    counts = Counter()
    reason_counts = Counter()
    strata = defaultdict(Counter)
    snapshots = {}
    for eid, ep in sorted(episodes.items()):
        for endpoint in sorted(ep["endpoints"]):
            for actor in sorted(ENDPOINT_ACTORS[endpoint]):
                if not valid_view(ep, endpoint, actor):
                    continue
                states = {}
                for signal in SIGNALS:
                    st, reason = classify_signal(ep, endpoint, signal,
                        observations.get((eid, endpoint, actor, signal), []))
                    states[signal] = st
                    counts[st] += 1
                    reason_counts[reason] += 1
                key = (ep["mechanism"], endpoint, actor)
                c = strata[key]
                active = [s for s in states.values() if s != NA]
                c["N_target"] += 1
                if PRESENT in active:
                    c["V"] += 1
                elif all(s in RESOLVED for s in active):
                    c["all_resolved_no_present"] += 1
                else:
                    c["U"] += 1
                if all(s in RESOLVED for s in active):
                    c["K"] += 1
                available = predecision_signal_set(states)
                if "ORIGINAL_MESSAGE" in available:
                    c["text_base_eligible"] += 1
                    if available - {"ORIGINAL_MESSAGE"}:
                        c["text_base_with_verified_additional_context"] += 1
                snapshots[(eid, endpoint, actor)] = states
    report_rows = []
    for (mech, end, actor), c in sorted(strata.items()):
        n = c["N_target"]
        assert c["V"] + c["U"] + c["all_resolved_no_present"] == n
        assert c["K"] <= n
        row = {"mechanism": mech, "endpoint": end, "actor": actor}
        row.update({k: c[k] for k in ("N_target", "V", "K", "U", "all_resolved_no_present",
            "text_base_eligible", "text_base_with_verified_additional_context")})
        row["presence_lower_bound"] = round(c["V"]/n, 6)
        row["presence_upper_bound"] = round((c["V"]+c["U"])/n, 6)
        report_rows.append(row)
    # Paired common support is merely a mock feasibility count, not a performance metric.
    pair_views = 0
    paired_text_support = 0
    pairs_with_common_view = 0
    for ps in pairs.values():
        joined = 0
        for view in snapshots:
            eid, endpoint, actor = view
            if eid != ps[0]["episode_id"]:
                continue
            other = (ps[1]["episode_id"], endpoint, actor)
            if other not in snapshots:
                continue
            joined += 1
            pair_views += 1
            if snapshots[view]["ORIGINAL_MESSAGE"] == snapshots[other]["ORIGINAL_MESSAGE"] == PRESENT:
                paired_text_support += 1
        pairs_with_common_view += bool(joined)
    return {
        "phase": "D8.2D.29.3", "classification": "SYNTHETIC_ONLY",
        "status": "SYNTHETIC_EVIDENCE_FEASIBILITY_COMPLETE",
        "synthetic_episodes": len(episodes),
        "synthetic_observations": len(data["observations"]),
        "synthetic_episode_actor_endpoint_views": len(snapshots),
        "signal_state_counts": {s: counts[s] for s in STATES},
        "reason_counts": dict(sorted(reason_counts.items())),
        "strata": report_rows,
        "synthetic_matched_pairs": len(pairs),
        "synthetic_pairs_with_common_view": pairs_with_common_view,
        "synthetic_matched_pair_views": pair_views,
        "synthetic_matched_pair_views_text_support": paired_text_support,
        "declared_partition_groups_crossing": 0,
        "actual_samples_drawn": False, "real_episode_records_processed": 0,
        "independent_gold_labels": 0, "model_training": False, "detection_metrics": 0,
        "release_authorized": False,
    }

def write_report(result, out):
    out = Path(out).resolve()
    check(not out.exists(), "OUTPUT_ALREADY_EXISTS")
    check(not any((p / ".git").exists() or p.name.lower() == ".git" for p in (out, *out.parents)),
          "GIT_OUTPUT_BLOCKED")
    check(out.parent.is_dir(), "OUTPUT_PARENT_MISSING")
    out.mkdir()
    (out/"Phase_29_3_Synthetic_Aggregate.json").write_bytes(
        (json.dumps(result, indent=2, ensure_ascii=True)+"\n").encode("utf-8"))
    with (out/"Phase_29_3_Synthetic_Strata.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(result["strata"][0]))
        writer.writeheader()
        writer.writerows(result["strata"])

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", required=True, type=Path,
                    help="New local folder for synthetic aggregate results only")
    a = ap.parse_args()
    try:
        from verify_package import verify
        verify(quiet=True)
        data = load_json(ROOT/"Synthetic_Evidence_Fixture.json")
        result = evaluate(data)
        write_report(result, a.out)
        print(json.dumps(result, indent=2))
    except (GateError, ValueError, OSError, RuntimeError) as e:
        print("BLOCKED:", str(e) if isinstance(e, GateError) else "PACKAGE_OR_IO_VALIDATION")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
