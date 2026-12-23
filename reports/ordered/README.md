# Ordered rows | Local checkpoint, 22 December 2026

All measurements are spent. No outstanding review. Only verify completed results or rerun invented tests. From the project root in PowerShell run

```powershell
python -I -B tools/check_development_groups_20261220.py
if ($LASTEXITCODE){throw 'guard'}
foreach ($k in 'scope','A','checkA','B','checkB','C','checkC') {
    python -I -B "tools/or_$k.py" test
    if ($LASTEXITCODE) { throw 'fixture hold' }
}
python -I -B tools/or_verify.py
if ($LASTEXITCODE) { throw 'evidence hold' }
```

These verify definitions, pins, fixtures, saved calibration and primary decisions, omission rules, disjoint interval certificates, common assignment paths and generated tables. They do not launch extraction, shuffles or measurement. Preserve every start file. A technical discrepancy holds the affected conclusion. No rebuilding a spent measurement.

## Provenance

* Initial freeze 2e62ac12ff. The scope manifest pins the assignment, plan and transitive reader sources. The intake manifest binds the width roster and the separate paired exposure logs. The E2414 indexed reader and E2418 quality filters went through the development and source checks under mo_scope and rf_join. All 2,135/1,283 junctions reconciled independently. For each reading exposure.json carries original numbers, source spans, order, quality, zone, label, sheet, status and losses for the inspected development projections. Raw holdings, earlier trial results and other witnesses were outside this batch. No image input. A checked the preexisting 115-page summary via the pinned mo_capacity reader.
* Each scoped support stage preceded registration. Study implementation and calibration commits respectively were a1b68e2f2d and 8f85e74860 (A), 1c9ffeaa45 and 4d5105c880 (B), 5088aa1026 and c7d200cf4f (C). Study locks bind methods and masks, pre files bind simulation receipts. Seed tags in the plan and scripts are sufficient to reconstruct draws. Shuffles omit rows that cannot affect any window. Interior permutations never move holes. B uses widths from the original projection. A and C separately verified the same masks and exposure before releasing exactly their spelling channels. Common cohorts reuse physical addresses. Different slots, windows, readings, split labels and studies confer no additional independent credit.
* [A](../E2435_DONORS_DECISION.md), [B](../E2436_LENGTHS_DECISION.md) and [C](../E2437_UNSPACED_DECISION.md) contain the decisions. The tables are computed only from saved evidence. Exact values in out files take precedence over rounded display values. The range tables list choices in binary order, IT zero and ZL one, first row most significant. Within B the shared-address diagnostic is conditional on eligibility for the eight-record intersection. The ordinary B table uses the edition’s own indices there. Fixed results in the range use the actual intersection.
* All keyed information stays local. No prior authorization grants another score or external action.
