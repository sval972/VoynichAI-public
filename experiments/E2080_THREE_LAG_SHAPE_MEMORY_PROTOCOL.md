# E2080 — A shape-memory contrast with unknown page marginals

## Source and null

Use one producer and one auditor pass on the frozen
strict E008 derived TRAIN archive. Use E1716's
literal noninitial role streams, in original byte-offset
order, separately on each literal page and witness.
Match original role at every lag. Use the same scored
target positions for all three lags. All require the
three preceding observations in the page-role stream.
Each original target therefore contributes exactly one
joint series of three equality indicators. Neither a
physical lag nor a writing direction is established.

Fit E1716's exact original eta procedure using all
eligible rows outside the assessment physical fold, as
in E1740/E2079. Keep that fitted scalar eta for each
assessment group. No data from the held group update it.
E2079's copy and either mutation preserve width and
the literal initial-q and final-y flags on every retained
state step. A scalar retain-or-refresh process acting
on one role stream gives agreement at lag k of

`a + (1-a) * eta ** k`,

where a is the chance of equality under two independent
fresh draws. This formula allows any stationary fresh
shape distribution within a literal page and role. Each
stream starts from its own fresh law; any refresh makes
the endpoint independent of the earlier value. Different
page and role marginals and an unknown mixture of
those pages can change a without changing the result
below. A different stationary rate h generally changes
the contrast by `(1-a) * h * (1-h) * (h-eta)`.
A variable composition or a nonstationary process can
also violate the scalar law. The equality contrast
cannot distinguish all such explanations.

## Comparisons and support

For each target keep three separate projections:
typed width, the pair of literal q/y flags, and both
together. Record three exact equality counts per
view and physical group, and how often the indicator
changes across lags. Define EARLY as lag-one minus
lag-two, LATE as lag-two minus lag-three, and CURVE as
LATE minus fitted eta times EARLY. The scalar rule
predicts CURVE exactly zero for any fresh shape law
per page and role. A stable independent page law also
predicts zero and has both EARLY and LATE zero. Under
nondegenerate positive scalar retention, both
increments are nonnegative. Keep both as diagnostics.

Pool the same target opportunities within each
physical group and weight groups equally. Main result
uses JOINT CURVE in the two typed witnesses. Require
at least 500 complete lag targets in 20 groups and
100 targets with changing equalities across 12 groups
for each projection. Use 2,000 paired physical-group
draws, all single-group deletions and .005 as the
practical margin. Eta grid values are exact decimal
rationals in effect calculations. A positive/negative
joint contrast clears the prescribed rule in both
witnesses, or a joint equivalence bounds the
departure. Preserve all mixed and short cases.
Fitted-parameter and adaptive source-selection
uncertainty are outside these descriptive ranges.

## Verification and resources

Qualify an exact finite law under at least two
different fresh shape distributions, known faster and
slower rate alternatives, and a non-geometric planted
stream. Audit direct positional indexing versus a
rolling three-slot lookup. Verify exact roster and
integer counts, fixed outside-fold rate fits, all
contrasts and result receipts. Run source-free owned
qualification before freeze. Local CPU limit 220 s
and 768 MiB, one MiB progress and four MiB encoded
result per phase. One source pass per phase. Preserve
original partials and retire any unstarted phase on
failure. No retry, threshold changes, E2079 result
body, raw, image, external or protected records.
