# Phase 28.4B actual results + proposed 28.4C pilot capacity

Extract into the Phase 28.3 parent folder under:
Actual_Country_Holdout_Results_Supplement

The actual result tables come from the supplied laptop console report, reconciled with upstream totals. The new script only reads the local aggregate JSON and compares it to the transcribed report; no source records or private identifiers are accessed. It checks the proposed review quotas by conservative lower bounds and writes only counts. Tests use synthetic data.

From the Phase 28.3 parent folder:
```powershell
$destB = Join-Path (Get-Location) "Actual_Country_Holdout_Results_Supplement"
Push-Location $destB
python -m unittest -v test_build_country_review_feasibility
Pop-Location
```

Once tests pass, if the previous $holdoutOut variable still identifies the actual
Phase 28.4B output directory:
```powershell
$planOut = Join-Path (Get-Location) ("Actual_Pilot_Capacity_" + [guid]::NewGuid().ToString("N"))
python "$destB\build_country_review_feasibility.py" --input "$holdoutOut\Phase_28_4B_Aggregate.json" --out "$planOut"
```

Do not create the output folder beforehand. If $holdoutOut was lost, identify the exact completed audit folder first; do not select a different run by guesswork. This is a proposed capacity check, not an approval or sample draw. The researcher must approve the annotation protocol, confirm appropriate resources/permissions, and explicitly authorize any future actual sample. The supplied local run reports no release authorization; keep files out of public Git.
