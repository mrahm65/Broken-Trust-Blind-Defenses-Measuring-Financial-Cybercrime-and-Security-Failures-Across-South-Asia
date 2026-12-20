# Phase 28.3H actual seven-source supplement
Extract into Actual_Seven_Source_Results_Supplement under the existing Phase 28.3 directory. Retain all earlier audit folders. Source and pair tables, symmetric matrices (diagonal is each dataset's group count), bounds, leakage assessment, report and manifest contain aggregate observations only. Do not publish without release clearance.

Next (28.3I): from the original Phase 28.3 directory in PowerShell, using existing root/prior/ref variables:
    $nextOut = Join-Path (Get-Location) ("Actual_Global_Union_" + [guid]::NewGuid().ToString("N"))
    python "$desteconcile_global_overlap.py" --root "$root" --prior "$($run.FullName)" --out "$nextOut" --authorization ".\Local_Overlap_Authorization_PRIVATE.json" --reference-root "$ref"
The script expects to be extracted one directory below the original hash-pinned audit script, with all seven source authorizations intact. The reference directory must contain all five India/Pakistan reference files. Bangladesh reference matches were documented in Phase 27.13F; supplied Bangladesh references are checked. Seven synthetic tests passed; real execution pending. Review the aggregate before sharing. No sampling or training.
