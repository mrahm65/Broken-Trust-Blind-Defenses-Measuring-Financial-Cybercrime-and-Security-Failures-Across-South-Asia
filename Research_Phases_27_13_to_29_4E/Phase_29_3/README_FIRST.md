# Phase 29.3 — Decision-Point Evidence Schema and Synthetic Validation

**Synthetic-only offline package.** Read Phase_29_3_Implementation_and_Validation_Report.md first. Prior Phase 29.2 protocol and summary included as frozen inputs. No actual sample, reviewer packet, gold label, training, detector performance or public release.

Use Python 3.9 or newer (standard library only). From the extracted directory:

```powershell
python verify_package.py
python -m unittest -v test_decision_evidence
if ($LASTEXITCODE -eq 0) {
    $out = Join-Path (Get-Location) ("Synthetic_Run_" + [guid]::NewGuid().ToString("N"))
    python .\decision_evidence.py --out "$out"
    Get-ChildItem $out
}
```

Expect 57 passing tests, 10 synthetic episodes, 35 observations, 36 episode-actor-endpoint views and 144 signal slots. The runner uses only the included mock fixture, verifies the distributed files and refuses existing or Git output directories. It does not accept real data. The manifest is an integrity check, not third-party signature or empirical validation.

The generator is for inspection/reproduction in a separate scratch folder, not overwriting delivered files. Do not put real data into this package. Confirm actual study approval separately before proceeding with real annotation, evaluation or public sharing.
