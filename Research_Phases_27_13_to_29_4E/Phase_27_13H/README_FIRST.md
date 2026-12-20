# Phase 27.13H local execution

Extract to:
`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13H_Group_Constrained_Partition_Optimization`

No new downloads of datasets are needed. The previous Phase 27.13E/G scripts are included unchanged so they can serve as the pinned validation and selection implementation. Execute only the new aggregate-only Phase 27.13H script. Local analysis must comply with applicable data-use conditions. No real messages leave the laptop.

```powershell
$phaseH = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13H_Group_Constrained_Partition_Optimization"
$root = "$env:USERPROFILE\Downloads\MFS Research\All dataset for financila reserach\All dataset"
Set-Location $phaseH
python -m unittest -v test_optimize_group_partitions
if ($LASTEXITCODE -eq 0) {
    $out = Join-Path $phaseH ("Actual_Audit_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
    python .\optimize_group_partitions.py --root "$root" --out "$out"
}
```

Upload only the resulting `Phase_27_13H_Aggregate.json`, or paste the aggregate console output. The full JSON is preferred for per-stratum counts. The program reconciles the prior Phase 27.13G counts before simulating group-preserving assignments. It writes no per-row assignment or message content. A blocked gate must be investigated, not bypassed.

Compare baseline, greedy, and local refinement with the declared normalized objective, empty strata, and per-stratum count deviations. Report infeasible sparse strata honestly. A heuristic improvement does not establish global optimality, evaluation validity, or a true future-time holdout. Do not train a detector or publish restricted material.
