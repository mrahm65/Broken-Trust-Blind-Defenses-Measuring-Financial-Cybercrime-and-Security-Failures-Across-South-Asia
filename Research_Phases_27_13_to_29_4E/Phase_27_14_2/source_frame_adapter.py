"""Future integration adapter, not executed in this phase.
No command-line interface; no sampling or exports. Call only in a future
authorized local execution workflow after verifying the delivered manifest.
"""
import json
from pathlib import Path
from stage_mfs_candidates import CATALOG,audit
from audit_candidate_sensitivity import summarize
from audit_template_group_sensitivity import CSV_SHA,FRAME,DOMINANT,dominant_group,profile_dominant
from plan_group_aware_annotation import J_SHA,construct
from controlled_sampling import HERE,require,digest,plan,prepare

def reconstitute(root):
    """Return validated in-memory eligible groups, NOT a drawn sample."""
    allocation=plan()
    jpath=HERE/"Phase_27_13J_Input_Aggregate.json"
    require(digest(jpath)==J_SHA,"Phase J aggregate hash mismatch")
    j=json.loads(jpath.read_text(encoding="utf-8-sig"))
    prior=json.loads((HERE/"Phase_27_13K_Input_Aggregate.json").read_text(encoding="utf-8-sig"))
    records=[]
    for name,spec in CATALOG.items():
        rep,rr=audit(Path(root),name,spec)
        require(rep["status"]=="LOCAL_PHASE_27_13C_COUNTS_MATCH" and
                rep.get("canonical_csv_sha256")==CSV_SHA[name],"Pinned source gate failed")
        records.extend(rr)
    items,sens,_,_=summarize(records)
    frame=(len(items),len({r["exact"] for r in items}),len({r["coarse"] for r in items}),
           sens["locked"]["rows"],sens["locked"]["exact_groups"],sens["locked"]["coarse_groups"],
           sens["expanded"]["rows"],sens["expanded"]["exact_groups"],sens["expanded"]["coarse_groups"])
    require(frame==FRAME and list(frame)==j["observed_frame_counts"],"Frozen frame mismatch")
    info,rr=dominant_group(items,*DOMINANT[:2])
    require(bool(rr) and info==j["dominant_reference_gate"] and
            info["tied_maxima"]==1 and info["maximum_reference_key_stratum_rows"]==DOMINANT[2] and
            profile_dominant(rr)==j["analysis"]["dominant_group"],"Dominant group mismatch")
    require(construct(items,rr[0]["coarse"])==prior["plan"],"Phase K reconstructed plan differs")
    return prepare(items,rr[0]["coarse"],allocation),allocation
