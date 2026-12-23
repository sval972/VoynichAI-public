# E1939 - Same-page midpoint counts do not improve on the other-group law

## In plain language

We divided each eligible manuscript page into its
odd- and even-numbered lines. For each half, we tried
to predict how its supplied word halves would fit
together. One model learned the matching signs from
the other half of the page. A second used the same
counts of the individual signs without their pairings.
A third used only the pairing information from other
groups. Using actual pairs on the same page scored
better than using the signs separately. The gains over
the other-group model were all small enough to meet the
frozen equivalence rule. The exact-repeat gap remained.

## Frozen comparison

| Witness and orientation | Local joint minus separate | Local joint minus other-group |
|---|---:|---:|
| ZL, heads fixed | +.02198 [.01401,.03043] | +.00305 [−.00031,.00611] |
| ZL, tails fixed | +.02401 [.01527,.03343] | +.00298 [−.00093,.00700] |
| IT, heads fixed | +.04155 [.02842,.05553] | −.00130 [−.00654,.00449] |
| IT, tails fixed | +.04409 [.03104,.05926] | +.00164 [−.00098,.00414] |

Units are bits per slot. Three local-joint versus
local-separate contrasts clear the directional rule.
The ZL heads-fixed deletion minimum is .01996, just
below .02. Each local-joint versus other-group interval,
point and deletion lies within ±.02. Table errors are
lower for local-joint in all four comparisons, with small
improvements over the other-group model (.003–.007).
The local-joint model underpredicts exact recurrence
by 1.37–1.68 per thousand. Near-repeat points range
from .236 above to 5.458 below. None meets the joint
calibration rule. Frozen result LOCAL_MIDPOINT_PAIRING_OPEN.

50 ZL pages and 76 IT pages have at least two retained
lines in each split. Significant weight changes are
possible at 2,564/2,607 slots in 28 ZL groups and
9,123/9,342 slots in 42 IT groups. All original roster
decisions remain. The counted held pairs exclude cross-
partition pairs. All reciprocal donor and target sets
are disjoint and original ordinal parities are verified.
The within-panel observed counts are bounded by the
corresponding full-page counts in E1938.

## Verification, limits and next step

Freeze e3f78f781f54a35de8a866496bbc94772c4f8e0e.
Both original invented phases used a fixture that
placed every line on a page in the same parity.
Their support failure and source are preserved.
The corrected invented lines expose both parities
and recover the known scoring contrast. Native audit
agrees on 28,728 generated page-panel identities,
with maximum delta 2.28e-13. Both phases take under
73 seconds and use under 137 MiB. Both exact E008
TRAIN passes closed. No raw, protected, image, outside
or other-witness access and no retry.

The parity split is a scoring device, and every model
receives actual half inventories, widths, roles and fixed
half locations. It does not certify a historical order,
linguistic unit or mechanism. Adaptive TRAIN and related
views limit confirmation. No certified intermediate
breakthrough. Park the named page-local snapshots.
Use a paired known historical abbreviation control to
check whether aggregate midpoint counts have a similar
effect in another writing system.
[Protocol](../experiments/E1939_LOCAL_MIDPOINT_PAIRING_PROTOCOL.md) |
Closure.
