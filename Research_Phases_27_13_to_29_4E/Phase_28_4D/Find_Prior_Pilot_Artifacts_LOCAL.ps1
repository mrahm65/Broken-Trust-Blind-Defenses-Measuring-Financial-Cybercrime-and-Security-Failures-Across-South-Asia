# Read-only filename inventory for earlier sample/calibration evidence.
# No file contents are opened. Review candidate metadata locally.
param(
    [Parameter(Mandatory=$true)]
    [string] $AnnotationRoot
)
if (!(Test-Path -LiteralPath $AnnotationRoot -PathType Container)) {
    throw "AnnotationRoot does not exist."
}
$historical = Get-ChildItem -LiteralPath $AnnotationRoot -Directory |
    Where-Object { $_.Name -match '^D8_Phase_27[_\.]' }
$pattern = '(?i)(sample|sampl|draw|calibrat|reviewer|adjudicat|receipt|summary|manifest|protocol)'
$hits = @(
    foreach ($phase in $historical) {
        Get-ChildItem -LiteralPath $phase.FullName -File -Recurse -ErrorAction SilentlyContinue |
            Where-Object { $_.Name -match $pattern -and $_.Extension -in @('.json','.csv','.md','.txt','.xlsx') } |
            ForEach-Object {
                [PSCustomObject]@{
                    Phase = $phase.Name
                    File = $_.Name
                    Bytes = $_.Length
                }
            }
    }
)
$hits | Group-Object Phase | Select-Object Name, Count | Format-Table -AutoSize
$hits | Sort-Object Phase, File | Format-Table -AutoSize
Write-Host "Candidate files: $($hits.Count). Searched Phase 27 directories only."
Write-Host "Names do not prove a real sample was drawn; inspect applicable records locally."
Write-Host "Also check any separately stored calibration, reviewer, or earlier sample records."
Write-Host "Do not share private contents, record identifiers, or reviewer details."
