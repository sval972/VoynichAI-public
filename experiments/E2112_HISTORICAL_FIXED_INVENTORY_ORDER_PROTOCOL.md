_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2112 — A readable manuscript control for the sign-order score

## Question

E2111 shows a smaller longer-choice gain when we hold
documented Voynich chunks intact. That result concerns
model scores given a particular grouping. Use the
as a paired comparison with known written and expanded
letters. E2099 finds a drop in the next-sign part of a
whole-word longer-history score when a marked expansion
preserves width. Does a paired change survive after the
exact sign inventory, word edges and shared position
preferences are supplied? A continued decrease supports
an ordering effect of the recorded intervention in this
edition. Practical equivalence supports the tested
explanation that the earlier drop is compatible with
differences in the information supplied here. A
reversal and uncertainty remain possible.

## Frozen historical witness and intervention

records, Karl Gunnar Johansson, Menota v0.9.9,
CC BY-SA 4.0. Follow E2099's original complete-line
selection, noninitial role, unresolved exclusions,
combining codepoints, page and line event paths and
offsets. Apply only documented equal-codepoint-width
expansions. Other words remain identical in the pair.
The primary requires the same exact outer two
codepoints at each edge in both versions, width at
least six, and both version-specific free inventories
admitting multiple orders. This retains original
width and ends across the intervention, while the
middle sign inventories may change. Treat each
unchanged pair as a zero change. Keep short, immobile,
capped and changed-edge counts and all source labels.

Assign eligible page events to the E2099 hash-sorted
five rotations. Fit on the other four folds, never
using letters from held pages in a fit. Count written
and intervention versions with equal weight at every
outside slot. Use E2099's role-based short and long
literal smoothing, its common strictly positive Unicode
and STOP support, and 20 count mass per transition
context. Use the E2108 factor split in this sparse
alphabet. Both models share the long continuation
chance while short or long history selects the next
sign given continuation. Start and terminal halt cancel
within each class. Keep the transitions into the
known suffix. Give both laws the same independent
middle sign odds at exact width, free position and
line role, with 20 pseudocounts spread over the role
free-sign frequencies plus one uniformly spread
pseudo-observation over Unicode scalars. A width
absent from fitting uses the role's overall odds.

## Candidate set and decision

Every alternative retains the observed outer pairs and
whole inventory of interior codepoints of its version.
At most 4,096 unique orders per version, checked
before enumeration. Codepoints in combining sequences
are retained without resegmentation. Some candidate
orders may detach a combining mark from its recorded
base sign. The resulting literal support is a formal
comparison and does not model feasible historical glyphs.
Normalize both fitted weights across every distinct
middle ordering for the primary. It does not condition
on stock membership. Preserve an exact-membership
companion restricted to stable-edge pairs with the
same status on both sides and at least two candidates
in that membership class on both sides. This allows
the main decision to use the full combinatorial
ordering support. ALL_EDGES also assesses the same
unrestricted inventory model on pairs with changed
outer signs.

For each treated pair the gain in each version is
the longer-choice log2 score minus the shorter-choice
score. The paired difference is expanded gain minus
written gain. Primary STABLE_ENDS requires 150 pairs in
15 original page events. STABLE_MEMBERSHIP has the same
gate. ALL_EDGES requires 200 pairs in 25 events. Count
pages equally and retain 2,000 paired group-bootstrap
draws, every single-event deletion, the .02-bit
practical point/deletion guard and the usual numerical
tolerance. Seeds 2112000 to 2112002 in order for
STABLE_ENDS, ALL_EDGES and STABLE_MEMBERSHIP. Keep
positive, negative, equivalent, open and support
failure distinct. Neither companion rescues the
primary. This is a calibration of a score in a
readable edition with a recorded intervention.

## Reproduction and scope

Run one new producer and auditor pass of the exact
E013 derived aligned source only. Its literal SHA lookup
is unknown in the bounded index, and E013, E2083 and
E2099 records reconcile identity and previous evaluation.
Prior passes stay closed. No raw edition, conservative
run archive, other witness, Voynich input, protected data,
images or outside source. Check both permutation paths
against exhaustive owned support, full normalized
positive and negative controls and the exact archive
schema with >60,000 invented records, preserving closed
line gaps and untouched width-changing edits. Caps per
phase 240 seconds, 768 MiB, 1 MiB progress and 4 MiB
encoded results. Checkpoint at each admitted page.
Preserve original failures and retire unopened phases.
