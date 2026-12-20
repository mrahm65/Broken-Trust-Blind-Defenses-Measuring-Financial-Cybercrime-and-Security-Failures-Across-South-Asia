# Phase 29.4 — Documentary Artifact Inventory and Eligibility Feasibility

29.4A prior metadata reconciliation completed; 29.4B local scanner implemented and synthetically tested; real archive rescan pending. Python 3.9+ standard library only.

1. Read the report and scope checklist.
2. Verify package and run the tests.

```powershell
python verify_package.py
python -m unittest -v test_inventory_publisher_archives
```

Expect 29 tests (one may skip if the host forbids symlink creation). To run the local read-only source inventory, select approved research folders. Supply a new folder for aggregate output and explicitly confirm the inventory-only scope.

```powershell
$corpus = "$env:USERPROFILE\Phase11_5_20_Full_Corpus"
$evidence = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\Phase11_5_10_Evidence"
$evidenceZip = "$evidence.zip"
$out = Join-Path (Get-Location) ("Actual_Archive_Inventory_" + [guid]::NewGuid().ToString("N"))
$scanArgs = @("--root", $corpus, "--out", $out)
if (Test-Path $evidence -PathType Container) { $scanArgs += @("--root", $evidence) }
if (Test-Path $evidenceZip -PathType Leaf) { $scanArgs += @("--zip", $evidenceZip) }
$confirm = Read-Host "Confirm selected existing local holdings are authorized for offline inventory and hashing only. Type YES"
if ($confirm -eq "YES") {
    python .\inventory_publisher_archives.py @scanArgs --confirm-local-inventory-scope
}
```

Optional selected folder/ZIP paths may differ on your laptop. Do not scan unrelated or unapproved directories. It checks only registered publisher HTML filenames and expected bytes; it does not authenticate scam/payment artifacts, verify decision times, or draw samples. A missing match is not proof of global absence. Review the aggregate before sharing; never share real private originals or identifiers.
