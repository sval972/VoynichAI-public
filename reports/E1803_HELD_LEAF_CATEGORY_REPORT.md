# E1803 — Fitting pair counts does not resolve the three-word forecast

## In plain language

We compared two explanations for spelling relatives on
different lines. One gives words a shared spelling pattern
with one variable position. The other links two words at a
time and leaves the third word independent. Both learned
their weights from pair relationships on other TRAIN groups.
They then predicted which of four patterns would appear
around a center word on each held group.

Neither reliably beat independent drawing or reproduced the
held exact and one-edit pair rates. The shared pattern gained
more on one grouped-sign panel, but the uncertainty included
a loss and the other panels did not show the gain. This
limits these fitted versions. It leaves the more flexible
capacity results from earlier experiments intact.

The next test will ask a different question. When each of
two spelling relatives changes a different position, does
applying both changes make a fourth known word more often
than the existing mechanisms predict?

## Frozen evidence

**UNRESOLVED_LEAF_FORECAST**, **AUDIT_PASS**, freeze
`835f3d8a34e4be077a17108f4ca89316c346a718`.
Every panel meets support, with 36 physical groups and
4,485,435 center contexts. EVA has 33,246 double edits
(11,440 equal leaf pairs, 5,190 one-edit, 16,616 open).
STA1 has 36,903 (11,687 equal, 5,589 one-edit, 19,627 open).

| Witness and units | Static minus independent | Disjoint minus independent | Static minus disjoint |
| --- | ---: | ---: | ---: |
| ZL EVA | −.0000132 | −.0000026 | −.0000106 |
| ZL STA1 | +.0040390 | +.0008088 | +.0032301 |
| IT EVA | +.0000005 | +.0000007 | −.0000002 |
| IT STA1 | −.0000133 | −.0001002 | +.0000869 |

Values are equal-group bits per center. The largest gain
against independent drawing has a paired group range of
[−.0003222, +.0121715]. Every model underpredicts exact and
one-edit pairs beyond the .005 tolerance on every full
panel. Static exact misses range from .0094984 to .0103796,
and static one-edit misses from .0090991 to .0288131.
The open-category gaps are smaller than the double-edit gaps.
The closure includes calibration for every full and deletion
panel, including the independent reference.

These are adaptive TRAIN folds with related transcriptions
and supplied aligned slots, geometry and known stock. Pair
fitting is separate from scoring. The result establishes
neither an independent replication nor a linguistic reading.
Both exact E008 derived passes closed. Producer 72.88 s,
auditor 95.47 s, below 144 MB, maximum numeric audit delta
4.34e−19. [Protocol](../experiments/E1803_HELD_LEAF_CATEGORY_PROTOCOL.md)
and closure.
