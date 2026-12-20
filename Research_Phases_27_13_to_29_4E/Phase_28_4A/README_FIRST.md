# Phase 28.4A results and Phase 28.4B feasibility preparation

This supplement contains the supplied actual aggregate summary, reconciled count tables,
research report, quality and review registers, and a new aggregate-only feasibility script
with synthetic regression tests. The raw source data is not included.

Extract into:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_28_3_Cross_Country_Verification_Label_Harmonization_and_Leakage\Actual_Label_Role_Results_Supplement

Keep the pre-existing Phase 28.3 parent scripts and Actual_Seven_Source_Results_Supplement,
Actual_Global_Union_Results_Supplement, Publisher_Reference_Files and private authorization
file in their original locations. Do not move this supplement into Git.

From the Phase 28.3 parent folder, verify tests in this supplement:

```powershell
$dest = Join-Path (Get-Location) "Actual_Label_Role_Results_Supplement"
Push-Location $dest
python -m unittest -v test_audit_country_holdout_feasibility
Pop-Location
```

If the previous shell variables root, run and ref still point to the original dataset root,
Phase 28.1 actual audit directory and publisher reference folder, respectively, and your
institutional and data-use authorization permits this specific aggregate feasibility
analysis, you may run the following from the Phase 28.3 parent directory:

```powershell
$holdoutOut = Join-Path (Get-Location) ("Actual_Country_Holdout_" + [guid]::NewGuid().ToString("N"))
python "$dest\audit_country_holdout_feasibility.py" --root "$root" --prior "$($run.FullName)" --out "$holdoutOut" --authorization ".\Local_Overlap_Authorization_PRIVATE.json" --reference-root "$ref" --confirm-aggregate-feasibility-scope
```

Do not create the output directory in advance. Only aggregate counts are written. The
result is hypothetical support, not a saved experimental split, actual sample, or gold
dataset. Review the aggregate before sharing. The supplied 28.4A result reports no release
authorization. No public GitHub publication is included.
