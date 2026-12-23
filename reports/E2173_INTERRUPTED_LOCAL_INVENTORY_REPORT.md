# E2173. Interrupted word returns at supplied local spelling inventories

## Plain-language summary

The earlier training tests found more exact and near-spelling
returns than a model that draws from one fitted spelling
distribution predicted. Here we gave a shuffle model every
spelling actually recorded on a page or in a four-line block.
It could move spellings among slots with the same role and
shape. We asked whether the recorded order still put similar
words close together more often than that shuffle would.

The one-symbol excess did not clear the decision threshold after
giving the model those inventories. The four-line comparisons
left room for an effect in both transcriptions. IT still had a
clear exact-repeat excess when only the page inventory was fixed,
and that exact result was open with the four-line inventory.
A model that already knows the local vocabulary can come closer
to the observations. The next step is to find out whether a model
using only earlier words can do so without being given later ones.

## Frozen evidence

Keep all E2172 original same-role windows, with exact marker
and width shape path fixed. A return has one intervening
different shape. Include all original windows in denominators.
In the page, four-line or line stratum, supply the complete
word multiplicities by role and exact shape. Expected pair
counts use ordered draws of distinct occurrences within one
cell and independent draws across two separate cells. These
predictions condition on the actual recorded spelling
inventories, including the compared positions.

| Case | ZL excess per 1,000 [group interval] | IT excess per 1,000 [group interval] |
| --- | --- | --- |
| Distinct, page | 2.141 [0.205, 4.237], open | −0.212 [−2.773, 2.171], open |
| Distinct, four lines | 1.509 [0.004, 3.332], open | −0.430 [−2.644, 1.701], open |
| Distinct, one-line inventory | 2.612 [−0.170, 6.960], open | 0.322 [−0.695, 1.368], equivalent |
| Exact, page | −0.928 [−3.505, 0.937], open | 3.036 [0.497, 5.792], positive |
| Exact, four lines | −0.218 [−1.366, 0.787], equivalent | 1.052 [−0.439, 2.748], open |
| Exact, one-line inventory | 0.103, insufficient support | −0.246 [−0.896, 0.429], equivalent |

The two primary distinct comparisons include 4,514/12,121
denominator windows, 315/936 returns and 129/437 returns with
a nondeterministic outcome under the four-line reference in
24/38 groups. ZL's lowest four-line deletion is 0.957 per 1,000,
short of the frozen 2 per 1,000 margin. ZL's page result has
a positive point estimate of 2.141 and a deletion minimum of
1.604. Both within-line and crossing-line distinct companions
under the four-line reference stay open. The totals are equal
physical group means, so simple sums of raw observed and
expected counts can differ in sign.

## Inference and custody

Classify OPEN_OR_MIXED. The fixed fresh Q and its exact-copy
mixtures remain challenged under E2172. The current result
leaves static local spelling heterogeneity as a plausible
component. The local inventories include words that a
forward predictor would not have seen. The findings give no
joint equivalence, causal identification or established reading.

Integer counts and independently enumerated pairs produced
byte-identical results. The independent output verification
reconstructed eligibility support, group estimates and
resampling. The producer and auditor completed in 3.12 and
4.16 seconds under one exact strict TRAIN pass each. Both
pass scopes are closed. This and the six-block review do not
meet an intermediate-breakthrough standard.

[Protocol](../experiments/E2173_INTERRUPTED_LOCAL_INVENTORY_PROTOCOL.md) ·
Closure
