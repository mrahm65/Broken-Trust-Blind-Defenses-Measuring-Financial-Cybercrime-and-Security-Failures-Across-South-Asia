# Phase D8.2D.27.13 — Prospective Phishing Intelligence Collection and Human-Reviewed Pilot

**Research:** Broken Trust, Blind Defenses: Measuring Financial Cybercrime and Security Failures Across South Asia

**Classification: RESTRICTED INTERNAL. No public release of this package or any resulting snapshots.**

## The next real milestone: register one authorized provider snapshot

Do not generate fictional observations or fill reviewer decisions using AI. This package enables local evidence capture and structural QA; it contains zero real provider samples and zero human labels.

### 1. Extract locally

Windows destination:
`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Human_Annotation\D8_Phase_27_13_Prospective_Collection_and_Human_Pilot`

Use a separate protected local archive folder outside the Git checkout, for example:
`C:\Users\saidu\Phase11_5_20_Full_Corpus\D8_Private_Provider_Snapshots`

Do not use a shared/synced folder or public repository; filesystem access controls and institutional storage requirements must be verified separately. The script rejects Git working-tree ancestors but cannot audit cloud sync or file permissions.

### 2. Confirm rights, then acquire the file

Use the official PhishTank developer instructions at https://www.phishtank.org/developer_info.php to obtain an authorized current CSV (CSV or CSV.GZ format). Use an account or app key where required; do not send keys through chat, include them in command lines, or add them to source control. Download only the provider file, never the URLs inside it.

Record the actual UTC time immediately after the transfer completes, the provider identity, the local evidence of access authorization/terms, and any sanitized response metadata (see `Private_Capture_Log_TEMPLATE.csv`). Do not use a historical publication date as an acquisition timestamp.

### 3. Run intake locally with the real file

In PowerShell 5.1, from this phase's extracted folder, run the following **only after obtaining an authorized file and actually recording transfer completion** (the timestamp is not automatically inferred from now):

```powershell
$privateRoot = "$env:USERPROFILE\Phase11_5_20_Full_Corpus\D8_Private_Provider_Snapshots"
$file = Read-Host "Full local path of authorized PhishTank CSV or CSV.GZ"
$captured = Read-Host "Actual completed-transfer UTC (YYYY-MM-DDTHH:MM:SSZ)"
$rights = Read-Host "Non-secret local rights record ID"
python .\register_snapshot.py --source phishtank --file "$file" --private-root "$privateRoot" --captured-at "$captured" --rights-ref "$rights" --attest-authorized
```

Set `--attest-authorized` only when the recorded rights are genuine. The flag is your attestation, not an authorization granted by the software. Exit 0 means structural QA passed and provenance review is pending; 2 means refused; 3 means quarantined pending review. A structural pass never establishes maliciousness or provider authenticity. Receipt JSON is private; share only aggregate status counts and non-sensitive operational error codes, not raw files or URLs.

For the dated Tranco ranking, obtain the official permanent list ID and corresponding list date at https://tranco-list.eu/; extract the CSV locally if it is inside a ZIP. Record its actual download completion time independently. Use the analogous command:

```powershell
$file = Read-Host "Full local path of authorized Tranco CSV"
$captured = Read-Host "Actual completed-transfer UTC (YYYY-MM-DDTHH:MM:SSZ)"
$rights = Read-Host "Non-secret local rights record ID"
$listId = Read-Host "Official permanent Tranco list ID"
$listDate = Read-Host "Official list date (YYYY-MM-DD)"
python .\register_snapshot.py --source tranco --file "$file" --private-root "$privateRoot" --captured-at "$captured" --rights-ref "$rights" --list-id "$listId" --list-date "$listDate" --attest-authorized
```

Tranco establishes a reproducible popularity frame, not a benign verdict. Do not count its entries as true negatives.

### 4. Synthetic software checks (optional)

```powershell
python -m unittest -v test_register_snapshot
```

The tests use reserved fake domains and do not connect to the network.

### 5. Start the pilot only after an actual capture

- Read `Phase_27_13_Protocol_and_Status.md` and obtain advisor/appropriate data-access confirmation before collecting or sharing data.
- Complete real local provenance review, record actual collection start, and keep failed/missed captures.
- Keep the two human review assignments separate and blind; distribute source data only if the relevant providers and institutional rules allow that access. Do not upload review evidence to ChatGPT or public GitHub.
- Complete `Phase_27_13_Gate_Register.csv` using real evidence. Do not compute accuracy, false-positive rate, time-to-detection or prevented harm until gates are satisfied.
