# Local restart | Sequential development comparisons

Only recheck completed evidence. Use PowerShell at the project root. These commands run invented inputs and read saved development receipts, without starting another measurement. For the checkpoint before the B measurement replace the last argument with A.

```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE) { throw 'scope' }
foreach ($k in 'frame','A','A_audit','join','B','B_audit','diagnostics') {
    python -I -B "tools/rf_$k.py" test
    if ($LASTEXITCODE) { throw 'test' }
}
python -I -B tools/rf_bench.py
if ($LASTEXITCODE) { throw 'independent fixture' }
python -I -B tools/rf_final.py both
if ($LASTEXITCODE) { throw 'receipt' }
```

The scopes pin the applicable readers and assignment. The locks bind the masks, code, protocol and relevant exposure logs. The pre files bind control evidence. A reuses the E2431 exposure inventory after verification. B has its own exposure file, with source locations, quality, both eligibility and loss reasons, and a separate outcome vector. The order in maskB determines the indices of the feature, answer and forecast arrays. All actual probabilities are saved in supplement, with the linear predictors, held-set coefficients and permutation certificates in outBIT and outBZL. The outside run suppresses gathering 20 throughout. Omitted rows there are placeholders. The other omissions hold forecasts fixed. Use A.md and B.md for tables. Keep all keyed files local.

The original measurement commands in the two protocols document provenance only. Preserve every start marker. A missing or conflicting receipt stops interpretation. Never restore a start or regenerate native scores to fix a report.
