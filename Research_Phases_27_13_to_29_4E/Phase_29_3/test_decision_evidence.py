"""Synthetic-only regression tests for Phase 29.3."""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from decision_evidence import (
    ABSENT, LATE, NA, PRESENT, UART, UACCESS, UTIME, STATES,
    GateError, classify_item, classify_signal, evaluate, interval, load_json,
    predecision_signal_set, validate, write_report)
from make_synthetic_fixture import build, t, instant

class Tests(unittest.TestCase):
    def setUp(self):
        self.data = build()
        self.ep = self.data["episodes"][0]
        self.obs = self.data["observations"][0]

    def gate(self, code):
        with self.assertRaisesRegex(GateError, code):
            validate(self.data)

    def state(self, **kw):
        return classify_item(self.ep, "PAYER_AUTHORIZATION", dict(self.obs, **kw))[0]

    def test_artifact_hash_mismatch(self):
        self.obs["artifact_sha256"] = "0"*64
        self.gate("MOCK_HASH_MISMATCH")

    def test_no_actual_inputs(self):
        self.data["classification"] = "REAL"
        self.gate("SYNTHETIC_ONLY")

    def test_unknown_fields(self):
        self.obs["raw_text"] = "SYN_NOT_ACCEPTED"
        self.gate("OBSERVATION_FIELDS")

    def test_id_rejected(self):
        self.ep["episode_id"] = "not_synthetic"
        self.gate("SYNTHETIC_ID_REQUIRED")

    def test_duplicate_episode(self):
        self.data["episodes"].append(copy.deepcopy(self.ep))
        self.gate("DUPLICATE_EPISODE")

    def test_duplicate_observation(self):
        self.data["observations"].append(copy.deepcopy(self.obs))
        self.gate("DUPLICATE_OBSERVATION")

    def test_nonboolean(self):
        self.obs["integrity_verified"] = 1
        self.gate("BOOLEAN_REQUIRED")

    def test_untrusted_hash(self):
        self.assertEqual(self.state(integrity_verified=False), UART)

    def test_unverified_provenance(self):
        self.assertEqual(self.state(provenance_verified=False), UART)

    def test_unverified_match(self):
        self.assertEqual(self.state(episode_match_verified=False), UART)

    def test_unreviewed(self):
        self.assertEqual(self.state(review_status="UNREVIEWED"), UART)

    def test_missing_capture(self):
        self.assertEqual(self.state(capture_utc=None), UART)

    def test_predecision(self):
        self.assertEqual(self.state(), PRESENT)

    def test_unknown_access(self):
        self.assertEqual(self.state(access_basis="UNKNOWN"), UACCESS)

    def test_denied_access(self):
        self.assertEqual(self.state(access_basis="SIMULATED_DENIED"), UACCESS)

    def test_actor_access_expired(self):
        self.assertEqual(self.state(access_window=[t(0),t(5)]), UACCESS)

    def test_access_starts_after_availability(self):
        self.assertEqual(self.state(access_window=[t(3),t(40)]), UACCESS)

    def test_missing_timing(self):
        self.assertEqual(self.state(availability_time=None), UTIME)

    def test_retro_capture_not_historical_proof(self):
        self.assertEqual(self.state(historical_availability_verified=False), UTIME)

    def test_available_after_commit(self):
        self.assertEqual(self.state(availability_time=instant(12), first_availability_verified=True), LATE)

    def test_late_without_first_proof(self):
        self.assertEqual(self.state(availability_time=instant(12)), UTIME)

    def test_same_instant_ambiguous(self):
        self.assertEqual(self.state(availability_time=instant(10)), UTIME)

    def test_same_instant_documented_order(self):
        self.assertEqual(self.state(availability_time=instant(10),precommit_order_verified=True), PRESENT)

    def test_uncertain_endpoint(self):
        self.ep["endpoints"]["PAYER_AUTHORIZATION"] = [t(10),t(11)]
        self.assertEqual(self.state(availability_time=instant(10),precommit_order_verified=True), UTIME)

    def test_overlap_interval(self):
        self.assertEqual(self.state(availability_time=[t(9),t(11)],precommit_order_verified=True), UTIME)

    def test_evidence_after_availability(self):
        self.assertEqual(self.state(evidence_time=instant(3)), UTIME)

    def test_reversed_interval(self):
        self.obs["availability_time"]=[t(5),t(1)]
        self.gate("REVERSED_INTERVAL")

    def test_naive_time(self):
        self.obs["acquired_utc"]="2020-01-01T12:30:00"
        self.gate("INVALID_UTC")

    def test_invalid_date(self):
        self.obs["acquired_utc"]="2020-02-31T12:30:00Z"
        self.gate("INVALID_UTC")

    def test_capture_acquisition_order(self):
        self.obs["acquired_utc"]=t(1)
        self.gate("CAPTURE_ACQUISITION_ORDER")

    def test_capture_before_evidence(self):
        self.obs["capture_utc"]=t(0)
        self.gate("CAPTURE_BEFORE_EVIDENCE")

    def test_absence_verified(self):
        o=next(o for o in self.data["observations"] if o["observation"]=="ABSENT")
        ep=next(e for e in self.data["episodes"] if e["episode_id"]==o["episode_id"])
        self.assertEqual(classify_item(ep,o["endpoint"],o)[0],ABSENT)

    def test_absence_partial_coverage(self):
        o=next(o for o in self.data["observations"] if o["observation"]=="ABSENT")
        ep=next(e for e in self.data["episodes"] if e["episode_id"]==o["episode_id"])
        o["coverage_window"]=[t(1),t(10)]
        self.assertEqual(classify_item(ep,o["endpoint"],o)[0],UART)

    def test_absence_without_coverage_proof(self):
        o=next(o for o in self.data["observations"] if o["observation"]=="ABSENT")
        ep=next(e for e in self.data["episodes"] if e["episode_id"]==o["episode_id"])
        o["coverage_verified"]=False
        self.assertEqual(classify_item(ep,o["endpoint"],o)[0],UART)

    def test_absence_access_incomplete(self):
        o=next(o for o in self.data["observations"] if o["observation"]=="ABSENT")
        ep=next(e for e in self.data["episodes"] if e["episode_id"]==o["episode_id"])
        o["access_window"]=[t(5),t(30)]
        self.assertEqual(classify_item(ep,o["endpoint"],o)[0],UACCESS)

    def test_conflicting_verified_observations(self):
        ep=self.data["episodes"][2]
        obs=[o for o in self.data["observations"] if o["episode_id"]==ep["episode_id"]
             and o["signal"]=="REQUEST_CONTEXT"]
        self.assertEqual(len(obs),2)
        self.assertEqual(classify_signal(ep,"PAYER_AUTHORIZATION","REQUEST_CONTEXT",obs)[0],UART)

    def test_review_conflict_veto(self):
        self.assertEqual(classify_signal(self.ep,"PAYER_AUTHORIZATION","ORIGINAL_MESSAGE",
            [self.obs,dict(self.obs,review_status="CONFLICT")])[0],UART)

    def test_missing_observation(self):
        self.assertEqual(classify_signal(self.ep,"PAYER_AUTHORIZATION","ORIGINAL_MESSAGE",[])[0],UART)

    def test_na_predefined_endpoint(self):
        self.assertEqual(classify_signal(self.ep,"PAYER_AUTHORIZATION","CONFIRMATION_CONTEXT",[])[0],NA)

    def test_not_match_endpoint(self):
        self.obs["actor"]="MERCHANT"
        self.gate("ACTOR_ENDPOINT")

    def test_endpoint_order(self):
        self.ep["endpoints"]["RECIPIENT_ACCEPTANCE"]=instant(10)
        self.gate("ENDPOINT_ORDER_UNRESOLVED")

    def test_group_crossing_template(self):
        self.data["episodes"][3]["template_group"]=self.ep["template_group"]
        self.gate("GROUP_PARTITION_CROSSING")

    def test_group_crossing_provenance(self):
        self.data["episodes"][3]["provenance_group"]=self.ep["provenance_group"]
        self.gate("GROUP_PARTITION_CROSSING")

    def test_group_crossing_exact(self):
        self.data["episodes"][3]["exact_group"]=self.ep["exact_group"]
        self.gate("GROUP_PARTITION_CROSSING")

    def test_pair_crossing(self):
        self.data["episodes"][1]["partition"]="TEST"
        self.gate("PAIR_INCOMPATIBLE")

    def test_pair_language(self):
        self.data["episodes"][1]["language"]="SYN_LANG_B"
        self.gate("PAIR_INCOMPATIBLE")

    def test_artifact_reuse_different_episode(self):
        o=copy.deepcopy(self.obs)
        o["episode_id"]=self.data["episodes"][1]["episode_id"]
        self.data["observations"].append(o)
        self.gate("ARTIFACT_ID_REUSED")

    def test_no_late_or_absence_in_predecision_set(self):
        self.assertEqual(predecision_signal_set({"A":PRESENT,"B":ABSENT,"C":LATE,
            "D":UTIME,"E":UACCESS,"F":UART,"G":NA}), {"A"})

    def test_fixture_serialized_matches(self):
        self.assertEqual(load_json(Path(__file__).with_name("Synthetic_Evidence_Fixture.json")), self.data)

    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"data.json"; p.write_text('{"a":1,"a":2}')
            with self.assertRaisesRegex(GateError,"DUPLICATE_JSON_KEY"):
                load_json(p)

    def test_no_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"data.json"; p.write_text('{"a":NaN}')
            with self.assertRaisesRegex(GateError,"NONFINITE_JSON"):
                load_json(p)

    def test_fixture_expected_counts(self):
        r=evaluate(self.data)
        self.assertEqual((r["synthetic_episodes"],r["synthetic_observations"],
                          r["synthetic_episode_actor_endpoint_views"]),(10,35,36))
        self.assertEqual(list(r["signal_state_counts"].values()),[7,6,6,5,3,73,44])
        self.assertEqual(r["synthetic_matched_pairs"],3)
        self.assertEqual(r["synthetic_matched_pair_views_text_support"],1)

    def test_all_strata_conserve_denominators(self):
        r=evaluate(self.data)
        self.assertEqual(sum(r["signal_state_counts"].values()),36*4)
        for s in r["strata"]:
            self.assertEqual(s["V"]+s["U"]+s["all_resolved_no_present"],s["N_target"])
            self.assertLessEqual(s["K"],s["N_target"])
            self.assertLessEqual(s["text_base_with_verified_additional_context"],s["text_base_eligible"])
            self.assertLessEqual(s["presence_lower_bound"],s["presence_upper_bound"])
            self.assertLessEqual(s["presence_upper_bound"],1)

    def test_deterministic_and_no_ids(self):
        a=evaluate(self.data)
        self.data["episodes"].reverse(); self.data["observations"].reverse()
        b=evaluate(self.data)
        self.assertEqual(a,b)
        content=json.dumps(a)
        self.assertNotIn("SYN_EP_",content)
        self.assertNotIn("SYN_ART_",content)
        self.assertNotIn("artifact_sha256",content)
        self.assertFalse(a["actual_samples_drawn"])
        self.assertEqual(a["detection_metrics"],0)

    def test_output_existing(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(GateError,"OUTPUT_ALREADY_EXISTS"):
                write_report(evaluate(self.data),Path(tmp))

    def test_output_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/".git").mkdir()
            with self.assertRaisesRegex(GateError,"GIT_OUTPUT_BLOCKED"):
                write_report(evaluate(self.data),p/"out")

    def test_output_new(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"out"; write_report(evaluate(self.data),p)
            self.assertEqual(len(list(p.iterdir())),2)
            self.assertEqual(load_json(p/"Phase_29_3_Synthetic_Aggregate.json"),evaluate(self.data))

if __name__ == "__main__":
    unittest.main()
