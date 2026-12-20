# Phase 27.13J — Local execution

Extract to:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13J_Dominant_Template_Group_and_Normalization_Sensitivity

Use existing archives in your MFS Research folder. The program is offline and uses Python 3.10+ and the standard library only. Comply with the applicable data-use permissions. The two upstream scripts are unchanged from Phase H; do not modify the inputs.

```powershell
$phaseJ = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13J_Dominant_Template_Group_and_Normalization_Sensitivity"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
$zip = "$env:USERPROFILE\Downloads\D8_Phase_27_13J_Dominant_Template_Group_and_Normalization_Sensitivity_All_Files.zip"
if (Test-Path $zip) {
    New-Item -ItemType Directory -Force -Path $phaseJ
    Expand-Archive -Path $zip -DestinationPath $phaseJ -Force
    Set-Location $phaseJ
    python -m unittest -v test_audit_template_group_sensitivity
    if ($LASTEXITCODE -eq 0) {
        $out = Join-Path $phaseJ ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
        python .\audit_template_group_sensitivity.py --root "$root" --out "$out"
    }
} else {
    Write-Host "Download the Phase 27.13J ZIP first."
}
```

On success, the console prints the dominant group size, distinct exact-key count and summaries of the six rules under the three analysis views. The JSON also includes detailed support and crossing counts. Send only Phase_27_13J_Aggregate.json (or paste the aggregate console output). Do not share raw messages, source archives or private data. If a gate blocks, preserve its output and investigate; do not change expected values to force success. The JSON and all local results are restricted internal and not authorized for public release.
