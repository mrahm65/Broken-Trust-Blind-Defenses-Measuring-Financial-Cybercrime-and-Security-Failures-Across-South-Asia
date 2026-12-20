# Phase 28.4D actual primary frame results

Extract into the existing Phase 28.3 parent under:
Actual_Pilot_Frame_Results_Supplement

The supplied actual console and derived counts were reconciled against earlier
aggregate reports. The actual primary frame is technically ready, but the
investigator has not approved the proposed budget or resolved scope and earlier
pilot/calibration membership. No sample selection is included.

The next step is a local, read-only filename inventory to locate possible previous
sample or calibration records. From the Phase 28.3 parent:
```powershell
$destD = Join-Path (Get-Location) "Actual_Pilot_Frame_Results_Supplement"
$annotationRoot = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation"
& "$destD\Find_Prior_Pilot_Artifacts_LOCAL.ps1" -AnnotationRoot $annotationRoot
```
The script lists only candidate filenames and sizes from Phase 27 directories;
it does not open files. Inspect relevant evidence locally, including any material
stored elsewhere. Do not upload private records, raw messages or reviewer data.
A filename inventory is not proof that a sample does or does not exist.

Use Phase_28_4E_Operational_Readiness_Register.csv locally to track confirmed
evidence. Leave pending items pending. Keep this restricted supplement outside
the public Git repository. No samples, reviewer packets, training, metrics, or
release have been authorized.
