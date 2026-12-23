# E2043 — The IT edge templates miss the joint repeat constraint

## In plain language

Words on different Voynich lines often share most of their spelling.
We asked whether two rules that share beginnings or endings can
explain how often the words differ only at the edge while keeping
the number of exact repeats low enough. In IT, the rules must
underpredict edge pairs or overpredict exact repeats. This happens
with both ways of counting written units. ZL leaves the same
comparison uncertain. A construction that pairs words one at a
time has room on both conditions in all four comparisons.
The next test checks whether exact repeats and edge variants share
a third word more than any independent pairing can explain.

## Frozen results

The table gives the minimum joint discrepancy per thousand eligible
pairs. A positive value means the model must underpredict the edge
rate or overpredict exact repeats by at least that amount. A negative
value gives room on both one-sided conditions. Compute the statistic
with each physical group weighted equally and with separate mixtures
in every held part. The brackets are fixed-fit group resampling ranges.

| Witness and units | Exact / edge events | Shared templates [95% range] | Fixed disjoint construction [95% range] |
|---|---:|---:|---:|
| ZL typed | 264 / 614 | +1.95 [−7.05, +10.80] | −11.14 [−22.88, −3.64] |
| ZL canonical | 264 / 864 | +1.60 [−7.47, +10.19] | −11.14 [−22.53, −3.60] |
| IT typed | 1,426 / 4,144 | +4.89 [+0.80, +10.86] | −6.01 [−8.86, −3.56] |
| IT canonical | 1,426 / 5,644 | +6.54 [+1.70, +13.43] | −6.00 [−8.70, −2.11] |

All support gates pass. ZL has 30,633 opportunities, 30 groups,
99 parts and 716 geometrically matched links. IT has 220,169
opportunities, 42 groups, 150 parts and 2,086 links. The
exact-repeat lifts above the packed independent reference are
+10.93 and +5.89 per thousand, respectively, in both maps.
The edge lifts are +13.27 and +16.72 in ZL, and +15.52 and
+22.76 in IT. These reconcile with the published antecedents.

The minimum IT template effects across deletions are +2.65
and +3.98, respectively. Both clear the registered +1 margin
with positive lower ranges. ZL's ranges cross zero and its
lowest deletions are −0.92 and −0.79. Both remain open. The
specified disjoint construction meets ROOM in all four
panels. The overall registered outcome is **OPEN / ROOM**.

The disjoint construction can stay below the allowed exact
rate while reaching the required edge rate. It can undershoot
exact repeats, and equality calibration, predictive scores and
actual partner placement remain unresolved. The rates supply
original line and role geometry, familiar slots and the packed
marginals estimated from other folds and opposite-parity donor
lines. The models share all of these conditions.

## Verification and limits

Both output archives are byte-identical at
`fd7c630a7ec98a835c8c76452607caa48dcfa512981f4e32f9e61b84c6721012` under freeze
`502501c303ec5137ebb2370064aa588bccb8a4e5`. Independent integer formulations agree for every
packed shift. The audit certifies all hull optima against the
original unsimplified alternatives. Output-only verification
reconstructs every group, exact dual optimum, deletion and
seeded resample from the new rate ledger. Production took 419.33 s
and the audit 677.72 s. Both used under 151 MiB and finished
within the 1,080-second cap.

Both new strict derived E008 TRAIN passes consumed and closed.
E2042 retains its original audit timeout. No protected data,
raw or earlier result body, image or outside source was read.
These are conditional constraints on reused TRAIN and related
transcriptions. Language, historical writing process, and
independent intermediate-breakthrough confirmation remain open.

[Protocol](../experiments/E2043_JOINT_EDGE_EXACT_PROTOCOL.md) |
Closure
