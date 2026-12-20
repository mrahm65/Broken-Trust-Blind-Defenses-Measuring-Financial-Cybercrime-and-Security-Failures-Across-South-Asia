# Phase 28.3I actual union supplement and Phase 28.4A technical preparation
Extract under the existing Phase 28.3 folder as Actual_Global_Union_Results_Supplement. Preserve the actual union run and earlier supplements. The 28.3I report, tables and summary are based on actual user-supplied console output. The 28.4A crosswalk maps source claims into broad provisional roles, not gold labels; its row counts are derived from existing source label totals.

The next script requires the original pinned phase-28.3 audit and the Actual_Seven_Source_Results_Supplement sibling folder. Run only if the existing approved research scope covers offline aggregate label-role analysis. From original Phase 28.3 folder in PowerShell:
    $labelOut = Join-Path (Get-Location) ("Actual_Label_Role_Audit_" + [guid]::NewGuid().ToString("N"))
    python "$dest\audit_source_label_harmonization.py" --root "$root" --prior "$($run.FullName)" --out "$labelOut" --authorization ".\Local_Overlap_Authorization_PRIVATE.json" --reference-root "$ref" --confirm-aggregate-label-scope
Eight synthetic function-level tests passed; actual execution pending. No raw messages or keys exported, gold labels, samples, training, metrics or release. Review aggregate before sharing.
