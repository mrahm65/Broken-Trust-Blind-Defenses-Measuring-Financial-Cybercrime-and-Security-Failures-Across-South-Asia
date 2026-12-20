# Phase 29.4B actual results and Phase 29.4C candidate discovery

The previously reported twenty publisher HTML files are byte-for-byte matched. They are not yet original scam/payment artifacts. Read the actual integrity report first.

Python 3.9+ standard library. Run:

```powershell
python verify_package.py
python -m unittest -v test_locate_case_artifact_candidates
```

Expect 22 tests passing. Run the next local metadata inventory over approved existing research holdings (do not use unapproved or public Git folders):

```powershell
$corpus = "$env:USERPROFILE\Phase11_5_20_Full_Corpus"
$evidence = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\Phase11_5_10_Evidence"
$out = Join-Path (Get-Location) ("Actual_Case_Artifact_Discovery_" + [guid]::NewGuid().ToString("N"))
$scanArgs = @("--root", $corpus, "--out", $out)
if (Test-Path $evidence -PathType Container) { $scanArgs += @("--root", $evidence) }
if (Test-Path "$evidence.zip" -PathType Leaf) { $scanArgs += @("--zip", "$evidence.zip") }
$confirm = Read-Host "Confirm selected holdings are approved for local filename and metadata inventory only. Type YES"
if ($confirm -eq "YES") {
    python .\locate_case_artifact_candidates.py @scanArgs --confirm-local-inventory-scope --private-index
}
```

The private index is for local review only, not for ChatGPT/GitHub. Omit --private-index if the local storage policy does not allow it; you still obtain aggregate counts. The script considers known case filename/directory hints and format extensions only; it never reads artifact content or ZIP member bytes. Unlinked and ambiguous files must not be auto-assigned. A format count is not a verified original artifact. Scope is bounded, generated D8 annotation and provider-snapshot subtrees are excluded under the broader root, and nested ZIP files are not traversed. Confirm file availability separately and only share the reviewed JSON aggregate console output. No pilot or release is authorized by this script.
