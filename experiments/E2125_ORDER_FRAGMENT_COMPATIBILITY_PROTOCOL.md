# E2125 — Minimum-fragment compatibility under matched exchanges of whole words

## Inputs and competing predictions

Use exact strict E008 noninitial line tails and
both original transcription views. The first
retained and last word stay in their original
positions. Candidate exchanges involve only two
INTERIOR words from the same original line.
Their typed sign counts and canonical grouped
counts must match. Enumerate all unordered pairs
of positions in each such slot class. An identical
literal word pair has no effect and is counted
before scoring distinct-word pairs. All words,
the cut mask, the complete typed and grouped
width vectors, and layout stay fixed within
each actual versus exchanged comparison. The
concatenated sign order changes.

Fit exactly E2121's fragment palette on strict
INTERIOR words from the other four physical
folds. Include the same single-sign support.
Calculate the minimum count for each complete
candidate's unspaced tape. The sum of the per-word
minimum counts is invariant under the exchange
because the word inventory is unchanged. The
excess of that sum over the unspaced minimum
measures whether the complete reported cut mask
can fit a minimum-size cover. Use both candidates'
actual per-slot lengths, not an independently
optimized word split. Preserve exact extra totals
and impossible-mask counts.

If the rule is active at the level of ordering
words, some same-length exchanges should reduce
joint compatibility. A rule whose constraint
follows from the individual words alone predicts
practical equality. Under placement exchangeability
within the given stratum, the expected signed
difference between the two supplied assignments
is zero regardless of any actual line inventory.
A positive contrast rejects this symmetry for
the tested compatibility property. A negative
contrast favors the exchanged assignment by
that property. No separate probability model
for the original inventory is assumed.

## Frozen analysis

Primary JOINT_WIDTH includes all distinct-literal
matched pairs. Use 150 pairs and 20 physical groups
per view. QY_MATCHED also keeps initial q and final
y flags fixed at each affected slot. END_MATCHED
keeps the exact first and last sign equal across
the two words, which preserves all immediate
seam sign pairs. Both companions need 100 pairs
and 15 groups. A companion never rescues the
primary. These cuts and widths are supplied,
while E2122 scored unknown internal cuts.

Calculate exchanged-mask incompatibility minus
recorded-mask incompatibility per pair. Use an
equal physical group mean, all group deletions
and 2,000 paired resamples at fixed fit. Require
at least .02 at the point and all deletions in
the supporting direction, with a signed range
under the established numerical guard. Equivalence
requires both views pass that branch. Keep
unassessable, mixed and directional outcomes
distinct. Seeds 2125000 plus 1000 per view and
100 per panel, in primary then companion order.
Report how many line identities are mobile,
pairs with each orientation incompatible,
both or neither incompatible, and exact total
extra fragment costs. Assess all overlaps by
physical group. No retuning or smaller favorable
screen after native results.

## Verification and stop

One new producer pass and independent auditor
pass on the exact eligible strict-derived E008
file. Keep literal SHA history and earlier
closures. No external, raw, images, historical
or protected inputs. Independently reconstruct
the changed order and its shortest cover in both
phases. Check complete held and alternate word
bags, typed lengths, original roles and canonical
width equality, exact order-sensitive invented
counterexamples, parity, no support and both
full invented executions. Verify contemporaneous
actual strict-tail compatibility against E2122's
authored output. Keep time, memory and progress
limits at 240 s, 768 MiB, 1 MiB checkpoints and
8 MiB result per phase. Checkpoint by physical
group. Preserve original failed partials and
retire unused passes on failure.
