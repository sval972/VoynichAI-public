_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Divisions and leaves | 22 December 2026

All three exploratory measurements are spent. Nothing is awaiting review. Recheck the completed batch in PowerShell from the project root. These commands exercise inventions, verify stored tables and decision gates and recompute conditional reference probabilities. They do not reopen the corpus or repeat a measurement.

```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE){throw 'guard'}
python -I -B tools/dl_scope.py
if ($LASTEXITCODE) {throw 'scope fixtures'}
foreach ($k in 'offers','leaves','margins','A','checkA','B','checkB','C','checkC') {
    python -I -B "tools/dl_$k.py" test
    if ($LASTEXITCODE) {throw 'fixture hold'}
}
python -I -B tools/dl_verify.py check
if ($LASTEXITCODE) {throw 'receipt hold'}
```


|Study|Registration|Method|Controls|Evidence|
|---|---|---|---|---|
|[E2438](../E2438_SPACE_DECISION.md)|c14a8b22b7|a55e4a4555|1dee85a7d8|[tables](A.md)|
|[E2439](../E2439_TURNS_DECISION.md)|e7ecc786d7|852d05293b|e7f1db148d|[tables](B.md)|
|[E2440](../E2440_MOBILE_DECISION.md)|18272aea4e|7bd20f8f35|8c3fef2b06|[tables](C.md)|

