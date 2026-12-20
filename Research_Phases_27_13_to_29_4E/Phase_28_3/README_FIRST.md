# Phase 28.3 — Start here

Recommended local folder:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_28_3_Cross_Country_Verification_Label_Harmonization_and_Leakage

1. Extract the ZIP. Run `python verify_package.py`.
2. Run `python -m unittest -v test_audit_cross_country_lineage`.
3. Run the default schema audit offline. Use the original ZIP dataset directory as --root, and the actual Phase 28.1 audit output folder that contains both Phase_28_1_Aggregate.json and Phase_28_1_Member_Inventory_PRIVATE.json as --prior. Use a new output directory outside a Git checkout.

Example (PowerShell):
```powershell
$base = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
$prior = Join-Path $base "D8_Phase_28_1_South_Asian_Dataset_Integrity_and_Eligibility_Audit"
$run = Get-ChildItem $prior -Directory -Filter "Actual_Audit_*" |
    Where-Object { (Test-Path (Join-Path $_.FullName "Phase_28_1_Aggregate.json")) -and (Test-Path (Join-Path $_.FullName "Phase_28_1_Member_Inventory_PRIVATE.json")) } |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($run) {
    $out = Join-Path (Get-Location) ("Actual_Schema_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
    python .\audit_cross_country_lineage.py --root "$root" --prior "$($run.FullName)" --out "$out"
} else { Write-Host "Locate the exact Phase 28.1 actual audit folder first." }
```
If multiple Phase 28.1 audit runs exist and the latest mismatches pinned fingerprints, use the exact earlier upload-producing run. Do not change the pin or private inventory to bypass it.

## Optional authorized overlap
Only after source-specific rights, institutional scope and privacy conditions are documented locally, copy the authorization template to a separate private file and record actual approvals. Only mark sources that are authorized. If schema aliases are ambiguous, the authorized source entry can include `"column_indices": {"text": 0, "label": 1}` with the actual zero-based column positions determined by local inspection (the example is not a proposed mapping). Do not treat this as clearance or an authorization decision by the tool.

Run `python audit_cross_country_lineage.py --root "DATASET_DIRECTORY" --prior "PHASE_28_1_ACTUAL_AUDIT_DIRECTORY" --out "NEW_PRIVATE_OUTPUT" --mode overlap --authorization "LOCAL_APPROVAL_JSON"`.

Optional publisher bytes: supply --reference-root pointing to a private folder containing fresh, authorized, canonical source copies named IN01.json, IN02.csv, IN03.csv, IN04.csv, PK01.csv, BD_FSD.csv or BD_BTTC.csv. The tool only checks exact byte equality and blocks a supplied mismatch in overlap mode. It does not download any sources.

Share only the reviewed Phase_28_3_Aggregate.json or the console aggregate. No raw data, sample draw, training, detection metrics or public GitHub release. Do not share private inventories or approval records.
