"""Create artificial metadata-only fixtures, with no message or customer content."""
import hashlib
import json
from pathlib import Path

def t(m, s=0):
    return f"2020-01-01T12:{m:02d}:{s:02d}Z"

def instant(m, s=0):
    return [t(m,s),t(m,s)]

def build():
    eps, obs = [], []
    def episode(n, mech="MESSAGE_PAYMENT", part="DEVELOPMENT", role="SYN_UNPAIRED",
                pair=None, accept=True, uncertain=False, template=None, provenance=None):
        ep = {"episode_id": f"SYN_EP_{n:02d}", "mechanism": mech,
              "channel": "SYN_MESSAGE" if mech == "MESSAGE_PAYMENT" else "SYN_IN_PERSON",
              "language": "SYN_LANG_A", "start_utc":t(0),
              "endpoints":{"PAYER_AUTHORIZATION":[t(10),t(11)] if uncertain else instant(10)},
              "provenance_group":provenance or f"SYN_PROV_{n:02d}",
              "template_group":template or f"SYN_TEMPLATE_{n:02d}",
              "exact_group":f"SYN_EXACT_{n:02d}","partition":part,
              "fixture_role":role,"pair_id":pair}
        if accept:
            ep["endpoints"]["RECIPIENT_ACCEPTANCE"] = instant(20)
        eps.append(ep)
        return ep
    def record(ep, signal, endpoint="PAYER_AUTHORIZATION",actor="USER", **changes):
        art = f"SYN_ART_{len(obs)+1:03d}"
        row = {"episode_id":ep["episode_id"], "endpoint":endpoint,"actor":actor,
               "signal":signal,"artifact_id":art,"artifact_sha256":hashlib.sha256(art.encode()).hexdigest(),
               "artifact_type":"MOCK_ORIGINAL_MESSAGE" if signal=="ORIGINAL_MESSAGE" else "MOCK_AUTHORIZED_RECORD",
               "observation":"PRESENT","provenance_verified":True,"integrity_verified":True,
               "episode_match_verified":True,"review_status":"SIMULATED_VERIFIED",
               "access_basis":"SIMULATED_AUTHORIZED","access_window":[t(0),t(40)],
               "evidence_time":instant(1),"availability_time":instant(2),
               "capture_utc":t(3),"acquired_utc":t(30),
               "historical_availability_verified":True,"first_availability_verified":False,
               "precommit_order_verified":False,"coverage_window":None,"coverage_verified":False}
        row.update(changes)
        obs.append(row)
        return row
    def absence(ep,signal,**kwargs):
        end=kwargs.get("endpoint","PAYER_AUTHORIZATION")
        d=20 if end=="RECIPIENT_ACCEPTANCE" else 10
        return record(ep,signal,observation="ABSENT",artifact_type="MOCK_SCOPE_RECORD",evidence_time=instant(d),
                      availability_time=instant(d+1),capture_utc=t(d+1),
                      coverage_window=[t(0),t(d)],coverage_verified=True,**kwargs)
    e1=episode(1,role="SYN_CASE",pair="SYN_PAIR_A")
    record(e1,"ORIGINAL_MESSAGE")
    record(e1,"REQUEST_CONTEXT")
    record(e1,"AUTHORIZATION_CONTEXT",availability_time=instant(12),first_availability_verified=True)
    record(e1,"REQUEST_CONTEXT",actor="PROVIDER",access_basis="UNKNOWN")
    record(e1,"AUTHORIZATION_CONTEXT",actor="PROVIDER",availability_time=None)
    record(e1,"CONFIRMATION_CONTEXT",endpoint="RECIPIENT_ACCEPTANCE",actor="MERCHANT",
           evidence_time=instant(14),availability_time=instant(16),capture_utc=t(17))
    e2=episode(2,role="SYN_CONTROL",pair="SYN_PAIR_A")
    record(e2,"ORIGINAL_MESSAGE")
    absence(e2,"REQUEST_CONTEXT")
    record(e2,"AUTHORIZATION_CONTEXT",review_status="UNREVIEWED")
    record(e2,"CONFIRMATION_CONTEXT",endpoint="RECIPIENT_ACCEPTANCE",actor="MERCHANT",
           evidence_time=instant(15),availability_time=instant(21),capture_utc=t(21),
           first_availability_verified=True)
    e3=episode(3,part="TEST",role="SYN_CASE",pair="SYN_PAIR_B",accept=False)
    record(e3,"ORIGINAL_MESSAGE",availability_time=instant(10),precommit_order_verified=True)
    record(e3,"AUTHORIZATION_CONTEXT",availability_time=instant(10))
    record(e3,"REQUEST_CONTEXT")
    absence(e3,"REQUEST_CONTEXT")
    e4=episode(4,part="TEST",role="SYN_CONTROL",pair="SYN_PAIR_B",accept=False)
    record(e4,"ORIGINAL_MESSAGE",availability_time=instant(5),historical_availability_verified=False)
    record(e4,"REQUEST_CONTEXT",access_window=[t(0),t(4)])
    record(e4,"AUTHORIZATION_CONTEXT",availability_time=instant(11))
    e5=episode(5,mech="IN_PERSON_PAYMENT",role="SYN_CASE",pair="SYN_PAIR_C")
    absence(e5,"REQUEST_CONTEXT")
    record(e5,"AUTHORIZATION_CONTEXT",availability_time=instant(12),first_availability_verified=True)
    record(e5,"CONFIRMATION_CONTEXT",endpoint="RECIPIENT_ACCEPTANCE",actor="MERCHANT",
           evidence_time=instant(15),availability_time=instant(19),capture_utc=t(20))
    e6=episode(6,mech="IN_PERSON_PAYMENT",role="SYN_CONTROL",pair="SYN_PAIR_C")
    record(e6,"REQUEST_CONTEXT",provenance_verified=False)
    record(e6,"AUTHORIZATION_CONTEXT",episode_match_verified=False)
    absence(e6,"CONFIRMATION_CONTEXT",endpoint="RECIPIENT_ACCEPTANCE",actor="MERCHANT")
    e7=episode(7,uncertain=True,accept=False,template="SYN_SHARED_TEMPLATE")
    record(e7,"ORIGINAL_MESSAGE",availability_time=[t(9),t(11)],precommit_order_verified=True)
    record(e7,"AUTHORIZATION_CONTEXT",actor="PROVIDER",review_status="CONFLICT")
    record(e7,"REQUEST_CONTEXT",actor="MESSAGING_PLATFORM",integrity_verified=False)
    e8=episode(8,accept=False,template="SYN_SHARED_TEMPLATE")
    record(e8,"ORIGINAL_MESSAGE",actor="MESSAGING_PLATFORM")
    record(e8,"REQUEST_CONTEXT",access_basis="SIMULATED_DENIED")
    record(e8,"AUTHORIZATION_CONTEXT",capture_utc=None)
    e9=episode(9,accept=False,part="TEST")
    absence(e9,"REQUEST_CONTEXT")
    absence(e9,"AUTHORIZATION_CONTEXT")
    absence(e9,"ORIGINAL_MESSAGE")
    e10=episode(10,accept=False,part="TEST")
    record(e10,"ORIGINAL_MESSAGE",availability_time=instant(11),first_availability_verified=True)
    record(e10,"REQUEST_CONTEXT",availability_time=instant(13),first_availability_verified=True)
    record(e10,"AUTHORIZATION_CONTEXT",availability_time=instant(12),first_availability_verified=True)
    return {"schema_version":"29.3.1","classification":"SYNTHETIC_ONLY","episodes":eps,"observations":obs}

if __name__ == "__main__":
    data = build()
    path = Path(__file__).resolve().parent/"Synthetic_Evidence_Fixture.json"
    if path.exists():
        raise SystemExit("Fixture already exists; do not overwrite the frozen package.")
    path.write_text(json.dumps(data,indent=2)+"\n", encoding="utf-8")
