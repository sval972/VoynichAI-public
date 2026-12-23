# E2023 — Does the linked onset signal extend beyond two signs?

## Sources and eligibility

Use the strict derived E008 TRAIN stream
SHA256 b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
Use the two exact E1108 EVA conservative link ledgers, ZL
SHA256 3af43aa9af5f12f5ca2611231292930cd92af6f89715e604277bf11d8dcaca30
and IT SHA256 5029b62c5fefc9bbe003c1f3f3be78e14fd224b632c1d5e48d3c5ae7f1bc582f.
One new producer and one auditor per file. Literal histories
UNKNOWN_IN_INDEX_COVERAGE; reconcile E008, E1108, E1842,
E1848, E1930, E1931 and E1995. No earlier result body,
original transcription, protected, image, historical or
outside input. Prior scopes stay closed. Preserve separate
witnesses and the existing fold and line identities.

Recover the exact 226 ZL and 1,213 IT conservative links.
Only the later line contributes word candidates. Its actual
first word meets a minimum of three units in both maps.
Compare that occurrence with every original noninitial
nonfinal word on its line whose full typed count and full
archived canonical-unit count both equal the first word's.
Retain all eligible comparisons and original indexes.
Keep witness and unit projections separate. Use the same
line and candidate indexes for both unit maps and projections.
The earlier word is not supplied as a spelling predictor.
Never change word cuts or merge two recorded unit maps.

## Conditional predictions

For a given active unit map, PREFIX contains exactly the
first two observed units. REMAINDER is the entire rest.
Either projection alone can be presented to a held model.
Use positive off-fold role probabilities by full paired
width and projected form. Each role count law shrinks
with fixed mass 20 to the pooled add-one categorical
base with one unseen bucket. Fit the role of each first
occurrence and of each matching interior occurrence on
eligible lines in the other physical folds. Preserve unseen
fallbacks with equal odds where the fit gives no difference.

For the two projected slot forms F and B, evaluate the
probability w(F)/(w(F)+w(B)) of the actual assignment, where
w(z)=P(z given first)/P(z given interior) at the paired width.
Both assignments remain possible. The comparator gives
one-half probability. The gain is
log2(2*w(F)/(w(F)+w(B))). A role-neutral remainder law
at these widths and line conditions gives equal remainder
marginals for F and the averaged interior comparator B.
Even if they depend on each other, the gain is at most
one-half of log2(w(F))-log2(w(B)) by the arithmetic and
geometric mean inequality. Equal marginals imply expected
gain at most zero for any held positive weight function.
Rewriting confined to the first two observed units can
retain that role-neutral remainder. A positive held gain
rejects that stated restriction. It can result from
different retained spelling stocks, role-specific
production or another distinction in recorded forms.

## Decision

Require 100 matched starts in at least 20 physical groups
in each assessed witness. This roster is identical across
the two maps. Pool gains across matched interior occurrences
within line, lines within physical group, and then weight
groups equally. Use 2,000 fixed group draws and all group
deletions, base seeds 2023000 and 2023100 by witness, plus
a distinct offset by unit and projection. The practical
margin is .02 bits. A positive gain needs the point and
all deletions above .02 with the whole interval positive.
Equivalence requires point, intervals and deletions
strictly inside ±.02.

REMAINDER_GAIN requires positive held remainder gains in both
unit maps of a witness. PREFIX_ONLY_COMPATIBLE requires
positive prefix gains and equivalent remainder gains in
both. Otherwise the supported comparison stays OPEN.
Low coverage is UNASSESSABLE. Preserve prefix results,
counts, score intervals and exact paired probabilities
for both maps whether or not the two-map decision passes.
An informative prefix alone does not establish the sole
rewrite mechanism. Recorded line links, labels and paired
typed widths are given. No language, intended sign mapping,
physical writing order or causal transformation follows.

## Audit and resources

Producer uses the canceled common role denominator and
auditor computes both normalized distributions separately.
Audit paired width admission, exact odds, withheld physical
folds, unseen bucket behavior and all score aggregation.
Qualify a pure two-sign rewrite, a distributed effect and
two full invented three-input flows. CPU only. Hard cap
180 seconds, 512 MiB and 4 MiB decoded output, per phase,
with 1 MiB of flushed group checkpoints. Preserve original
failure records and retire unopened passes. No native retry.
Final verification uses only new outputs and receipts.
