# Phase 27.13F package
Extract into the existing Phase 27.13F directory (keep Publisher_Reference_Files intact). The document records actual researcher-reported publisher-copy comparison and prepares only a protocol for independent review.

**Required next action:** finish Rights_and_Privacy_Checklist_BLANK.csv with actual local records. If the specific work is already authorized and the data-handling plan is approved, generate custodian-only locators using the established Phase 27.13E script. Otherwise stop at protocol preparation. Do not make up authorization, reviewer decisions, UTC timestamps or provenance.

Approved private staging only (not a reviewer-packet generator):
```powershell
$phaseE = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13E_Source_Aware_Candidate_Construction"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
$private = Join-Path $phaseF ("Private_Staging_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
$rights = Read-Host "Actual local authorization-record reference"
python "$phaseE\stage_mfs_candidates.py" --root "$root" --out "$private" --stage-private --attest-authorized --rights-ref "$rights"
```
Use this command ONLY when the authorization really exists. The map exposes original labels and source row ordinals; do not share it with reviewers or upload it. Stage outside Git and cloud sync; inspect local permissions separately. This is not evidence preparation: approved, privacy-minimized evidence must be prepared separately. Only share aggregate output with ChatGPT.

The blank ID register and reviewer CSV templates intentionally have headers only. The custodian fills the register with selected opaque IDs from authorized staging and issues separately copied forms for A and B. The QA operates only on completed paired forms, with no raw evidence, identifiers of people, or source labels.

To test the QA software:
```powershell
Set-Location $phaseF
python -m unittest -v test_check_independent_review
```
The tests are synthetic. Only after real independent paired review, run:
```powershell
python .\check_independent_review.py --ids .\Approved_Candidate_IDs.csv --reviewer-a .\Reviewer_A_Completed.csv --reviewer-b .\Reviewer_B_Completed.csv
```
No public GitHub upload or experimental claim is authorized by these artifacts.
