# Phase D8.2D.27.13C — Source Provenance, Leakage Prevention and Independent MFS Candidate Review

Research: **Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia**

## 1. Extract this package

`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13C_Provenance_and_Leakage_Audit`

This is a restricted local research phase. Never put original messages, user identifiers, review locators, or private data into the public repository.

## 2. Run the real aggregate audit

Before executing, confirm the archives are permitted for local research use. Open PowerShell 5.1 and run:

```powershell
$phase = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13C_Provenance_and_Leakage_Audit"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
$out = Join-Path $phase ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))

Set-Location $phase
python .\audit_mfs_provenance.py --root "$root" --out "$out"
```

This checks exact archive hashes against the six Phase 27.13B digests, validates ZIP CRC, audits named canonical and split CSVs, and prints aggregate results only. It writes a detailed JSON file to the new private output directory. If a hash differs, the archive is not parsed. A directory name that already exists is refused. Exit 3 indicates that one or more archive checks did not pass; review the output rather than bypassing the checks.

The script never connects to the Internet or prints message text. It rejects output in Git checkout directories; verify OS permissions and cloud-sync settings separately.

**Send only the console aggregate output back to ChatGPT.** Keep the raw archives, local digest groups, and review locator mapping private. Documentation member names and available metadata are aids to manual provenance verification, not clearance by themselves.

## 3. Review source documentation

Use the JSON's possible documentation member inventory and source-field counts to locate permitted source documentation locally. Record the actual source URL/version, license or terms, original versus translated/synthetic construction, label process, splits and reviewer access rights in `Provenance_Review_Blank.csv`. Do not infer authenticity or permission from a filename or a source field.

## 4. Optional private candidate queue — only after actual permission verification

Default execution produces no reviewer queue. Once source rights and the review protocol have been confirmed, the following optional command creates a deterministic feasibility pilot of up to ten exact-group representatives per source-label × brand-match stratum (BengaliSMS only, up to six strata, maximum 60). Each template family is represented at most once across the selected queue; exact groups with conflicting source labels are excluded. Quotas and family constraints mean this is not a probability sample or a prevalence estimate.

```powershell
$reviewOut = Join-Path $phase ("Private_Review_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
$rights = Read-Host "Actual non-secret local authorization record reference"
python .\audit_mfs_provenance.py --root "$root" --out "$reviewOut" --create-review-queue --rights-ref "$rights" --attest-authorized
```

Use the flag only if the access authorization really exists. The output contains custodian-only data-row ordinals, source labels and opaque review IDs, plus two blank reviewer forms. The custodian must prepare rights-cleared privacy-minimized evidence separately, blind the source labels and lexical shortlist indicators, and securely distribute permitted material. Do not send the custodian index to reviewers.

## 5. Software tests

```powershell
python -m unittest -v test_audit_mfs_provenance
```

All fixtures are synthetic. Passing tests establishes software behavior under those fixtures, not validity of the real dataset.
