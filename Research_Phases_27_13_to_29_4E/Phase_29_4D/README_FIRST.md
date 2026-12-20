# Phase 29.4D actual checkpoint + Phase 29.4E metadata-only triage

The package preserves the reported 29.4D aggregate and implements a focused re-inventory of the 14 unlinked web-format occurrences. It uses the exact prior metadata rules with a narrower private index. It does not parse any candidate file contents. Use Python 3.9+.

From the extracted folder:
```powershell
python verify_package.py
python -m unittest -v test_triage_unlinked_web
```

Expected: 12 synthetic tests pass. Use the same corpus root, evidence directory and explicit ZIP as in the successful 29.4C inventory. These commands assume the same Windows holdings layout previously used:
```powershell
$corpus = "$env:USERPROFILE\Phase11_5_20_Full_Corpus"
$evidence = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\Phase11_5_10_Evidence"
$webOut = Join-Path $corpus ("W_" + [guid]::NewGuid().ToString("N").Substring(0,8))

if ((Test-Path $corpus -PathType Container) -and
    (Test-Path $evidence -PathType Container) -and
    (Test-Path "$evidence.zip" -PathType Leaf)) {
    python .\triage_unlinked_web.py --root "$corpus" --root "$evidence" --zip "$evidence.zip" --out "$webOut" --confirm-same-local-metadata-scope
} else {
    Write-Host "Previous inventory scope unavailable; do not substitute other holdings."
}
```
Run only with continuing permission for the same metadata-only scope. The short unused output directory avoids Windows path length issues. Do not manually create the output directory. A gate failure is not a zero count; do not bypass it. The 14-count match does not verify occurrence identity.

For each local prompt:
1 = research-generated or derivative; 2 = publisher or other secondary document; 3 = potential original record (unverified); 4 = other known nonoriginal; 5 (or Enter) = unresolved. Use known provenance, not filename guesses. Do not open suspicious content.

After completion, review and share only:
```powershell
Get-Content (Join-Path $webOut "Phase_29_4E_Triage_Aggregate.json")
```

Do not share private prompts, filenames, paths or PRIVATE_Unlinked_Web_Triage.json. A potential lead is not verified original evidence. No sampling, reviewing, training or release is enabled.
