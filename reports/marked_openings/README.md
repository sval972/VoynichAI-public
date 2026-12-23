_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Recorded openings | Closed local checkpoint, 22 December 2026


```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE) {throw 'scope hold'}
foreach ($k in 'rank','capacity','A','A_audit','extent','B','B_audit') {
  python -I -B "tools/mo_$k.py" test
  if ($LASTEXITCODE) {throw 'fixture hold'}
}
python -I -B tools/mo_final.py
```


* A. Admission f72984b7fb and c6da645f4d (use scopeA and supportA for byte checks), registration dfc9afa8ce, methods 2fbc1bc5a0, controls 46948659c4, closure 0ae36c06c8. [Decision](../E2431_RANK_DECISION.md), [tables](tablesA.md). In outA, forms and signed weights index the flattened ordered sites of maskA. Edges reconstruct from mo_rank.edges. Flip arrays give minimum units, sites grouped by unit, and attained gain. The audit used separate pair and incident calculations and checked every permutation by moving indices. Tutte barriers and matching lists are in capacity. 
* B. Support 6598d830c8, registration e89b6a3e80, methods 52955071c5, controls 91f7a5f145. [Decision](../E2432_EXTENT_DECISION.md), [tables](extent.md). maskB stores rows in prediction order. outBIT and outBZL preserve full and outside logits, coefficients and evaluation indices. Ignore placeholders outside the latter indices. auditBIT and auditBZL give full paired probabilities in baseline/added order for every observed and censored opening. A second solver recomputed both fits and all 199 added-model disruptions per reading. The final check rebuilds gains and bounds without fitting. Case files simB encode edition, condition 0–2 and replication 00–19. Control checks count each failed condition separately.
