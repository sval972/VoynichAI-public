# E1890 - The centered link can reach the familiar-neighbor rate

## In plain language

Earlier models generated too few adjacent familiar words that differ
by one sign edit. We calculated the highest rate a rule linking
neighbors could produce after receiving the correct familiarity labels.
The rule had to preserve the spelling probabilities of each slot.

Both transcriptions' observed rates are within reach of the existing
rule. Even its former strength limit leaves plenty of room. A more
flexible pairing can go much further using the same spelling probabilities.
The earlier shortage therefore cannot be explained by a hard capacity
limit in this supplied-label comparison. The next test asks whether
choosing a strength from training groups can recover the rate on
held groups while improving the prediction of their actual spellings.

## Frozen comparison

All geometry, group counts and observed rates match E1889 exactly.
There are 2,560 eligible familiar pairs in 43 ZL groups and 7,481
in 45 IT groups. Physical groups receive equal weight.

| Witness and law | Observed | Independent | Centered at .95 | Legal centered upper | Arbitrary maximum interval |
|---|---:|---:|---:|---:|---:|
| ZL MIX | .06769 | .03569 | .11523 | .12362 | [.39971, .44159] |
| ZL BASE | .06769 | .03720 | .11644 | .12463 | [.39341, .43290] |
| IT MIX | .06268 | .03585 | .12119 | .12887 | [.43842, .49057] |
| IT BASE | .06268 | .03775 | .12354 | .13089 | [.43302, .48254] |

The intervals in the last column are feasible lower and valid upper
bounds on the best arbitrary coupling, calculated separately by
width and fold. They do not represent group sampling intervals.
The regularized centered family can reach the point rate using
a common strength per witness and spelling law by interpolation.
For MIX, the descriptive implied strengths are approximately
.38 ZL and .30 IT. They use the observed rate and are not held-out
fits. The gaps below the .95 rates survive every group deletion.
For MIX, the paired group intervals on observed minus .95 are
[-.06648, -.02951] ZL and [-.07180, -.04602] IT.

**FAMILIAR_EDIT_CAPACITY_OPEN.** None of the exclusion criteria
passes. The wider lower bound exceeds the observed rate in both
laws and witnesses by the frozen comparison. Use the study-level
decision fields for these screens. The generic per-gap metadata
also carries an older helper flag with a different numerical margin.

The calculation supplies the recorded familiarity, widths and
layout. It makes all representable familiar words eligible, including
outside-fold words seen only in openings. E1888 had to generate
its own familiarity labels and used noninitial link stock.
The capacity result concerns this expanded, conditional setup.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 1.78e-15.
Producer 28.1 seconds and auditor 35.2, each below 160 MiB.
Both journals and output hashes verified. The exact TRAIN passes
are closed. The two readings are of the same manuscript material.
No protected data was used.
[Protocol](../experiments/E1890_FAMILIAR_EDIT_CAPACITY_PROTOCOL.md)
and closure.
