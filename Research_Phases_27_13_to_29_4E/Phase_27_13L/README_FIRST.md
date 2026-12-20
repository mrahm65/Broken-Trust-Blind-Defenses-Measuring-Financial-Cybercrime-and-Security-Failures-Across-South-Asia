# Phase 27.13L — verified technical freeze, approval pending

Extract to C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13L_Sampling_Plan_Freeze_and_Independent_Adjudication_Readiness

Run:
```powershell
$phaseL = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13L_Sampling_Plan_Freeze_and_Independent_Adjudication_Readiness"
$zip = "$env:USERPROFILE\Downloads\D8_Phase_27_13L_Sampling_Plan_Freeze_and_Independent_Adjudication_Readiness_All_Files.zip"
if (Test-Path $zip) {
    New-Item -ItemType Directory -Force -Path $phaseL
    Expand-Archive -Path $zip -DestinationPath $phaseL -Force
    Set-Location $phaseL
    python -m unittest -v test_verify_frozen_plan test_check_independent_review
    if ($LASTEXITCODE -eq 0) {
        python .\verify_frozen_plan.py
    }
} else {
    Write-Host "Download the Phase 27.13L ZIP first."
}
```

The verifier checks the pinned original Phase K aggregate, all 19 allocations, their rational probabilities and weights and frozen CSV. It does not open source datasets or draw any sample. The tests include checks based on the actual aggregate, modified-copy negative tests and previously written synthetic reviewer-schema tests. Expected status is TECHNICAL_PLAN_VERIFIED_NOT_AUTHORIZED_TO_DRAW. Review Phase_27_13L_Sampling_Plan_and_Adjudication_Protocol.md and privately complete Phase_27_13L_Approval_Checklist_BLANK.csv with real supporting record references. Do not upload those records or reviewer identities. Report only whether each gate is satisfied or pending. No actual independent labels, sample selection or release is authorized. The prior reviewer CSVs are blank for future authorized work and must not be filled from source labels or invented data.
