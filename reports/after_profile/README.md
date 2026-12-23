_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2430 | Completed local checkpoint


```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE) {throw 'scope hold'}
foreach ($p in 'frame','verify','mixture','moves','certify','exact') {
  python -I -B "tools/ap_$p.py" test
  if ($LASTEXITCODE) {throw 'fixture hold'}
}
python -I -B tools/ap_final.py
```

The final command uses the authorized saved starts only. It verifies locks, recounts calls and failed gates, checks exact mixture certificates with alternate weighted vectors, checks published anchors and compares the rendered tables. The terminal marker measure.start must remain in place.

## Evidence chain

* Primary lock 9ef7703d1c, see lock.json for byte identities. Each cN_RR file records both views. [Calibration](calibration.json) and cal_lock.json at d8327385d3 precede measurement. Every refit checked at production by [alternate differences and cosine calculation](../../tools/ap_verify.py), inclusive comparisons exact. Gap order E then I. Sheet and gathering omissions rebuild the training set. Synthetic draws use the same counts and a shared seed per address. No grading of prior closed trials.
* Supplementary checks and [tables](tables.md). Original extras.json at 78f4ce5157 retained. [Reported split-label assertion](../../experiments/E2430_SPLIT_NOTE.md) corrected in the two diagnostic files only, split_fix.json at 49db569779. Geometry includes the initial valid, sometimes loose, floating solver bounds verified with rational arithmetic. Exact sparse pivots on the identical LP give matching primal and dual values in IT and ZL. Coefficients follow sorted sheets or sorted sheet and numeric length among retained cells. Each letter score is in alphabet order. Moves retains all margins, optimal selections, row and sheet minimum costs, protection order and miss probabilities. A separate audit reconstructed the changed means and minimum crossing. One final display check initially compared against twice-rounded percentages. Corrected to compare directly to the original five-place proportions. No threshold or outcome changes.
