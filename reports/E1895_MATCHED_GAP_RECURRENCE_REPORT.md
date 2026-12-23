# E1895 - Matched pairs leave a recurrence change at unfamiliar words unresolved

## In plain language

Words across an unfamiliar word may occur at different distances
or in different positions from words that have no unfamiliar word
between them. We matched the two kinds of pair on the same page,
word widths, line roles and distance, then compared exact and
one-edit matches. Under the page vocabulary reference, the matched
comparison has expected difference zero.

Neither event reliably changes across the gap. Both readings had
enough matches to run the comparison. The range of results still
allows effects of practical size. This leaves a familiarity-based
reset unresolved. The next comparison will leave this branch and
test whether an earlier direction result can identify deliberately
removed spaces in a historical control with known answers.

## Frozen evidence

Both support gates pass. ZL has 591 matched strata across 22
groups, with 1,085 uninterrupted and 804 interrupted pairs.
The smaller side of each stratum provides 700 units of matched
weight in total. IT has 2,576 strata, 41 groups, 6,549
uninterrupted pairs, 3,883 interrupted pairs and 3,403 matched
weight. All eligible counts and geometry reconcile to E1894.

| Witness and event | Uninterrupted | Interrupted | Observed difference [group interval] | PAGE upper tail | Observed minus LINE contrast |
|---|---:|---:|---:|---:|---:|
| ZL one edit | .05703 | .04548 | +.01156 [-.00646,.03449] | .398 | +.00661 |
| IT one edit | .05677 | .05567 | +.00110 [-.02887,.02958] | .488 | -.00699 |
| ZL exact | .02185 | .01121 | +.01063 [-.00689,.03836] | .196 | +.00980 |
| IT exact | .01562 | .01858 | -.00296 [-.03340,.01775] | .564 | +.00599 |

The four PAGE comparisons fail the frozen rule. Every
observed-minus-LINE interval crosses zero and extends outside
the .005 equivalence band. LINE coverage was conditional on a
PAGE pass. The study decision is **MATCHED_GAP_RECURRENCE_OPEN**.

The two transcriptions share the manuscript. Both inventory
references receive the actual familiar words, and this is
conditional on the original widths, positions and familiarity
labels. Matching controls pair geometry but cannot identify a
cause for any association.

## Audit and closure

Byte-identical AUDIT_PASS. Producer 12.7 seconds and auditor
13.0, both below 96 MiB. Verified both exact TRAIN journals,
receipts and output hashes. Both passes closed. No protected
data entered.
[Protocol](../experiments/E1895_MATCHED_GAP_RECURRENCE_PROTOCOL.md)
and closure.
