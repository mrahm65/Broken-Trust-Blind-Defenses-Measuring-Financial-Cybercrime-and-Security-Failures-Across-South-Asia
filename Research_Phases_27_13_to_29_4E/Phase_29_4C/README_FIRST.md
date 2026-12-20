# Phase 29.4C actual results and Phase 29.4D private holdings triage

Use the previously generated PRIVATE_Case_Filename_Hints.csv, not the Python report listing or an unrelated index. Review local provenance/ownership information only within approved scope. Do not execute, render or visit potentially malicious content. If you cannot identify a record's origin from knowledge/permitted provenance, choose 5 (unresolved). The index and interactive output are restricted; share only the aggregate JSON file after privacy review.

Python 3.9+ standard library:

```powershell
python verify_package.py
python -m unittest -v test_triage_case_filename_hints
```

Expected 14 tests passing. Keep the existing scan directory path in $discoveryOut from the successful earlier run. If you no longer have that variable, locate the output directory locally first and set $discoveryOut to the exact successful C_... folder containing the 6-row private index (do not guess or share the private index). Use a new short output path:

```powershell
$index = Join-Path $discoveryOut "PRIVATE_Case_Filename_Hints.csv"
$triageOut = Join-Path "$env:USERPROFILE\Phase11_5_20_Full_Corpus" ("T_" + [guid]::NewGuid().ToString("N").Substring(0,8))
$confirm = Read-Host "Confirm permission for local holdings-identity triage of the six filename hints only. Type YES"
if ($confirm -eq "YES") {
    python .\triage_case_filename_hints.py --index "$index" --out "$triageOut" --confirm-private-inventory-triage-scope
}
```

Answer 1–5 for each occurrence, using local knowledge rather than guessing. Enter defaults to unresolved. After successful execution, share ONLY:

```powershell
Get-Content (Join-Path $triageOut "Phase_29_4D_Triage_Aggregate.json")
```

Do not share the interactive prompts, filenames, private locator, or private decisions file. No actual evidence authentication, review approval, gold label or new sample is produced.
