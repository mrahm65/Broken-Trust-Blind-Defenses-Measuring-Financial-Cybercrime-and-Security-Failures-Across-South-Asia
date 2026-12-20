# Phase D8.2D.27.13E — Source-aware MFS candidate staging and version verification

Project: Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

## 1. Extract locally
Destination:
`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13E_Source_Aware_Candidate_Construction`

The package contains software and blank process records, not original data. Data archives stay where they are. Respect the data-use and institutional conditions that apply to the local archives. Do not publish full outputs or locators.

## 2. Run the software tests and local aggregate audit
In Windows PowerShell:

```powershell
$phase = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13E_Source_Aware_Candidate_Construction"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
Set-Location $phase
python -m unittest -v test_stage_mfs_candidates
$out = Join-Path $phase ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
python .\stage_mfs_candidates.py --root "$root" --out "$out"
```

Send the aggregate console output, not raw messages or private locators. Default output is a single aggregate JSON. A new directory is required for every run. It may not be in a Git checkout. Check Windows permissions and cloud-sync settings independently.

This verifies identity against the Phase 27.13C local archive hashes, not against the publishers. The previous aggregate expected 10 FSD and 431 BTTC brand-keyword rows. These are provisional rows rather than verified MFS incidents. The new run determines the number of distinct normalized candidate groups and coarse sensitivity groups, the channel / annotation breakdown, and whether conflicting labels or cross-source overlap require quarantine. The coarse grouping is not confirmed campaign or paraphrase linkage.

## 3. Optional publisher-byte comparison
Do not download suspicious links or visit URLs contained in messages. If you obtain the published CSV member through an authorized official repository, record the exact version, download completion date/time, provenance, permissions, and original reference in the blank source-version register. Supply the locally saved reference files, not a link, using `--fsd-publisher-csv` and/or `--bttc-publisher-csv` with a fresh output directory. A match proves matching file bytes to the supplied copy; it does not certify that the copy truly came from the publisher. A mismatch may reflect format/encoding or a modified release; resolve lineage, never overwrite archives. No reference comparison is required to run the local audit.

## 4. Optional private locator staging
Only if the local authorization and privacy-minimization plan are documented, the custodian may add `--stage-private --attest-authorized --rights-ref "ACTUAL_LOCAL_RECORD_REFERENCE"` in a fresh output directory. Both flags and a real authorization reference are mandatory for this action. The script will fail closed on count/hash failures; unverified publisher lineage is still recorded. The locator CSV is restricted to the custodian, contains original labels and row ordinals, and must not be disclosed as a blinded reviewer packet. IDs are random per run and stable within that run. Preserve the run and its private mapping if staging was authorized. There is no original text, message hash, URL, reviewer decision, or gold label in it. Do not send authorization references or locator files to a public repository.

## 5. Before independent review or experiments
Verify publisher version and permitted use, screen privacy, and approve independent evidence preparation. Securely supply each reviewer only the same approved, minimized evidence and opaque ID, not source labels, dataset names, candidate keywords or each other's decisions. Record brand relevance, intent and uncertainty separately. No human review, gold freeze, model training, temporal split, H01 URL-domain metrics, or public release is claimed here.
