# Read first: Phase 27.14.2

This is the synthetic-only implementation and validation package. No real source dataset is needed for the following commands. The source adapter is provided for future approved integration and must not be called with real data during this phase. Prior-phase code copies are imported dependencies, not instructions to rerun older staging commands.

Requires Python 3.10 or newer; no third-party packages or network calls.

From the extracted folder:
    python verify_package.py
    python -m unittest -v test_controlled_sampling test_verify_frozen_plan
    python verify_frozen_plan.py

Optional reproducible synthetic demos (use new output directories outside a Git checkout; these contain aggregates only):
    python controlled_sampling.py --out Synthetic_Sampling_Local
    python reviewer_workflow.py --out Synthetic_Review_Local

Do not use the demonstration seeds or IDs for actual selection. No real sampling CLI exists in this phase. Neither public license screening nor the investigator's report of clearance constitutes complete local operational authorization. Record all actual approvals privately, confirm the permitted scope, finalize roles/calibration and privacy, and obtain specific authorization for actual execution.

See the main technical implementation report for results and limitations. The blank reviewer forms must remain blank until real review is authorized. Do not upload private evidence, live URLs, reviewer identities, source mappings or approval records to public GitHub.

Windows destination:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_14_2_Controlled_Sampling_and_Synthetic_Validation
