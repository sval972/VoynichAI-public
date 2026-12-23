# E1675 — Fold composition accounts for only part of the vocabulary gap

## In plain language

The previous coverage estimates predicted too few unfamiliar
spellings. We checked whether that was mainly because the actual
training folds withhold similar manuscript groups together. We
kept each physical group intact and preserved the number of large
and small groups in each fold. We compared the actual assignment
with the exact expectation under other assignments.

The actual folds increased the novelty rate by about five words
per 1,000 in ZL and 12 in IT. Those estimates fall short of the
declared materiality rule. Withholding whole folds gives more
novelty than withholding one physical group, but fold assignment
alone does not account for the much larger prediction gap.
We will next return to the copying result and test a documented
source of uncertainty in the available word inventory.

## Frozen evidence

UNRESOLVED_FOLD_COMPOSITION, AUDIT_PASS 1.066e−14. Freeze
dc609fa58d014692a49111cbb296a8b691600918. The fixed admission
roster is 3,047 ZL and 7,704 IT. Of those, 913/2,084 have
nonconstant novelty under the reference. Both support gates pass.

| Per 1,000 query words | ZL | IT |
|---|---:|---:|
| Actual folds | 329.435 | 301.847 |
| Exact size-stratified reference | 324.216 | 289.413 |
| Actual leave-one-group reference | 295.074 | 266.967 |
| Actual minus stratified reference | +5.219 [−8.662,+21.979] | +12.434 [+4.120,+21.608] |

Upper-tail counts 55/199 and 3/199. The material rule requires
both point estimates above 20, positive lower endpoints and zero
upper-tail assignments. The small rule requires both ranges within
±20. Neither passes. All 199 shared assignments and exact
availability incidences agree. Strata balance group-size bands
rather than exact token totals. Query admission remains fixed.
The alternative stocks are diagnostic and were never used to
fit or score spellings.

Two exact derived E008 TRAIN passes consumed and closed.
Both phases under 4.2 s and 162 MB. No raw, protected, images,
outside input, earlier payload or retry.
