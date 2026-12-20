# Read first: Phase D8.2D.28.1

Python 3.10+ standard library. No downloads, data extraction or uploads performed by this code. The ZIP package was tested with synthetic archives; the real audit runs on your laptop.

Source archive directory:
C:\Users\saidu\Downloads\MFS Research\All dataset for financila reserach\All dataset

Destination:
C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_28_1_South_Asian_Dataset_Integrity_and_Eligibility_Audit

After extracting the package, verify and run:

    python verify_package.py
    python -m unittest -v test_audit_south_asia_datasets

PowerShell, after Set-Location to the extracted folder:

    $root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
    $out = Join-Path (Get-Location).Path ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
    python .\audit_south_asia_datasets.py --root "$root" --out "$out"

Only run if the offline inspection is within your approved research and data-use conditions. Output must be a new restricted local directory outside Git and the source directory. Review the console and Phase_28_1_Aggregate.json first. Share the console output (or the reviewed aggregate JSON if necessary) for the next research step. Keep Phase_28_1_Member_Inventory_PRIVATE.json, original archives and any raw records local. Do not publish any output by default.

The script inventories eight comparison archives. Bangladesh's 124-item pilot is independent; Myanmar is an optional comparison. Failed/missing/unsupported members are not absence of data. Format-specific follow-up and actual provenance/rights verification remain necessary.
