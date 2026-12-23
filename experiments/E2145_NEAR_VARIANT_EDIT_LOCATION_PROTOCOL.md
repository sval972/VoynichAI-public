# E2145. Edge and interior changes around one earlier spelling

## Decision

E2101 finds that exact repeats gain more than
one-sign near spellings relative to two ordinary
spelling laws. Which near spellings gain remains open.
E1781's broader matched cross-line comparison allowed
both of its fitted location mixtures. E2072 compares
the static number of necessary new spellings under
beginning- or ending-only reachability. E2079 and E2082
constrain stationary models at particular reuse rates.

A known near spelling can differ from its earlier
anchor by one of the first or last two signs, or by
one other sign. Relative to a common whole-word law,
an extra edge-only mechanism can enrich the first
event relative to the second. An interior-only
mechanism can do the reverse. A common shape redraw
without restricted changes boosts or dilutes both
proportionately. Test the sign constraint without
estimating the amount of reuse or fixing it across
the manuscript.

## Derived source and observations

Use only `results/E008/v1/converted_loci.jsonl.gz`
with SHA256
`b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
One producer and one independent auditor pass use the
existing strict E008 TRAIN line, span and join policy and
original E005 physical folds separately by reading.
The complete strict populations have 5,000 ZL and
12,676 IT noninitial words. Original same-page and
same-role order remain unchanged. Only this TRAIN
derivative contributes to the comparison.

Literal E008 history.
The index miss adds no exposure information or scope.
Manual reconciliation binds E1781, E2072, E2079,
E2082, E2101, E2126 and E2144. Earlier exact passes
stay closed. No raw, markup, image, historical, external
or protected archive enters.

For each observed target check the preceding three
recorded words in the original same-page, same-role
tape, nearest first. An anchor qualifies if its
complete spelling is in the off-fold stock, width
at least five, and there is at least one fitting-known
one-sign variant in each site class. Every variant
must preserve exact typed width, initial-q and final-y
flags. EDGE changes one of the first or last two
positions. INTERIOR changes any other position. The
candidate sets are disjoint and retain every eligible
type. The selected anchor is the nearest qualifying
one. No property of the target's spelling, width,
familiarity or flags selects it. Skip targets with no
qualifying past anchor, retaining the census. A donor
at lag one receives a separate companion result.

## Opposite necessary inequalities

Use the original E2101 TYPED2 and GROUP2 complete
word probability fits with common calibrated width
and familiarity budgets. For each chosen anchor and
role, sum the fitting-known probabilities P_E and
P_I over each site class. Let r equal P_I divided by
P_I plus P_E. Score the realized target with
`z = 1_INTERIOR - r * (1_INTERIOR + 1_EDGE)`.
Exact repeats, other words and unfamiliar relatives
all contribute zero. The baselines remain whole-word
laws. Conditioning only on the comparison event would
be a different measure.

A fresh draw from Q, or a draw from Q conditional on
the anchor's full typed width and marker shape, gives
expectation zero because it scales both sets equally.
An exact copy and a component giving neither event
also give zero. A component that can emit EDGE
but never INTERIOR gives expectation at most zero.
The opposite selective constraint gives at least
zero. Any nonnegative mixture of the corresponding
components has the same inequality pointwise for
the selected history and anchor. The weights may
change with known history or position. Nothing in
the argument licenses choosing an anchor after
seeing the target. A law using other donors, arbitrary
changes to Q or extra channels for both site classes
is outside the necessary inequality.

## Frozen assessment

ALL requires at least 500 targets, 20 groups,
28 observed qualifying edits, 12 groups with edits
and at least eight edits of each class. IMMEDIATE
requires 350, 15, 20, 10 and six respectively.
Unassessable coverage is recorded before a signed
decision. Report the two conditional baseline sums,
observed counts and physical-group effects.
Use 2,000 paired group resamples and every group
deletion with a .002-per-target margin. Seed 2145000
plus 1,000 per view, 100 per panel and reference index.
A positive or negative sign must pass for both
references in both views to exclude the relevant
selective class. Joint practical equivalence is
PARITY_WITHIN_MARGIN. Otherwise use OPEN_OR_MIXED
or the support status. The immediate companion
cannot rescue ALL. These ranges measure sensitivity
of fixed held scores to groups, with adaptive TRAIN
and two correlated readings.

Qualify exact signed finite mixtures, complete edge
classification, unsupported cases and both full
invented paths with actual observed edits of both
classes. The producer holds a rolling role buffer.
The auditor constructs separate page-role tapes and
rebuilds fixed prior indices. Use the independently
qualified stock-variant builders. Verify the exact
source journals, output receipts and 84 regressions.
Hard cap per phase 240 seconds, 768 MiB memory,
1 MiB checkpoint and 8 MiB result. Checkpoint after
each group. Keep an original failure and retire the
other pass if needed after native start. Both exact
passes close. No retry or partial effect backfill.
