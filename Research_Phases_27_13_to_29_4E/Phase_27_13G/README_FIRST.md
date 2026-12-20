# Phase 27.13G — Aggregate-only sensitivity and leakage audit

Extract to:
`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13G_Candidate_Sensitivity_and_Leakage`

No additional datasets are needed. The pinned Phase 27.13E source script is included unchanged for input-integrity validation; run only the new aggregate-only script in this phase. No human labels, classifier evaluation or release is authorized. Proceed only under applicable existing data-use conditions for local aggregate analysis.

## Windows PowerShell
```powershell
$phaseG = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13G_Candidate_Sensitivity_and_Leakage"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
Set-Location $phaseG
python -m unittest -v test_audit_candidate_sensitivity
if ($LASTEXITCODE -eq 0) {
    $out = Join-Path $phaseG ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
    python .\audit_candidate_sensitivity.py --root "$root" --out "$out"
}
```

Send the aggregate output back to ChatGPT, or attach only the generated `Phase_27_13G_Aggregate.json`. Keep original archives, row locators and sensitive details private. Do not run the copied previous-phase staging CLI or create review evidence in this phase. The script will stop on hash/count or locked-candidate-frame mismatch. It creates no trained model, raw message or per-row fold/ID export. All comparisons are descriptive, not validation metrics.

The simulated exact/coarse group schemes use the same full data and fixed seed. Their realized class ratios may vary. Do not interpret zero group overlap under a particular grouping rule as proof of zero semantic/campaign leakage. No actual temporal or final evaluation split is assigned.
