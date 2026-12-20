# Phase D8.2D.27.13K — local allocation planning

Extract to C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13K_Group_Aware_Annotation_Sampling_and_Evidence_Readiness

Run Python 3.10+ locally. The package includes the exact Phase J aggregate and the unchanged upstream scripts. No additional downloads of datasets are required.

```powershell
$phaseK = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13K_Group_Aware_Annotation_Sampling_and_Evidence_Readiness"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
$zip = "$env:USERPROFILE\Downloads\D8_Phase_27_13K_Group_Aware_Annotation_Sampling_and_Evidence_Readiness_All_Files.zip"
if (Test-Path $zip) {
    New-Item -ItemType Directory -Force -Path $phaseK
    Expand-Archive -Path $zip -DestinationPath $phaseK -Force
    Set-Location $phaseK
    python -m unittest -v test_plan_group_aware_annotation
    if ($LASTEXITCODE -eq 0) {
        $out = Join-Path $phaseK ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
        python .\plan_group_aware_annotation.py --root "$root" --out "$out"
    }
} else {
    Write-Host "Download the Phase 27.13K ZIP first."
}
```

Return the aggregate JSON: Phase_27_13K_Aggregate.json. If a gate blocks, preserve and investigate the result. No actual group sampling or annotation is authorized or performed. Do not upload restricted outputs to public GitHub.
