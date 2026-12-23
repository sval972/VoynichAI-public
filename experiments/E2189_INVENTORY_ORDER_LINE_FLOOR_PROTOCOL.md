# E2189. Exact lower unfamiliar ordering gain over coherent intact line readings

## Fixed law and two-reading intervention

Read one producer and one auditor pass of exact strict
E008 TRAIN only, `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Keep original witness, literal page and folio group, E1711
roles, original same-line word slots and development folds.
Fit E2110's shared continuation/position and short/long
next-sign models separately in each view on the other
four folds. Its recorded fitting stocks and rows do not
change with the reading intervention. Never use the other
view's query fold in a fit. No protected material, raw,
image, uncertain splitting, historical source or old numeric
result payload.

For every original complete line, allow the alternative
intact recorded spelling sequence only when its original
indexed slots, role, physical group and fold correspond,
as in E2170.alternatives. Missing, mismatched-count or
different-role lines stay original. Typed widths, marks,
mobility and stock membership may differ in a legal
alternative. No per-position mixing. The entire original
line is the binary choice. Both independent original role
tapes remain their own scope. Preserve full alignment
counts and both original and all-alternative corners.

For each allowed reading score E2110's original exact
inventory/stock-class conditional predictions. Original
word width below six, invariant inventory, pre-stock
4,096-order cap and within-membership singletons keep
their dispositions. For every mobile word keep the
paired longer-minus-shorter ALL, BAG and ORDER increments
with ALL=BAG+ORDER. Primary is ORDER among unfamiliar
mobile words. FULL ORDER and UNFAMILIAR BAG and ALL are
companions. Each uses its own exact count under a coherent
complete-line assignment. No averaging between candidate
lists or changing the model for a favorable reading.

## Exact varying-denominator bound

Within a physical group aggregate per original line and
two choices the eligible word count and summed score.
For each target component, dynamic program over possible
total counts. At each attainable count keep the smallest
and largest total score and their attainable count.
Every complete assignment has one count, so min(score/count)
over these extrema is exact up to the unchanged arithmetic
guard. The auditor processes lines in reverse order and
rebuilds the complete union of reachable count states. Keep zero counts as possible support failures.
A group contributes if at least one choice has a target.
Require its minimum count positive for robust scoring.
Log maximum frontier size and cap at 30,000 per group.
Check ratio certificates with an independent fixed-slope
sum of per-line minima and maxima.

Support for the primary and unfamiliar companions requires
at least 150 coherent-minimum eligible words and 15 groups
with strictly positive minima. FULL uses 300 and 20. Also
require at least 12 admitted changed lines touching the
panel and eight physical groups with such changes. A failure
of these checks is unassessable. Same roster must include
every group with any original-or-alternate eligible word.
The maximum count and both original corners are diagnostics.

Infer mean lower and upper bounds across physical groups.
Use 2,000 fixed group resamples and all group deletions with
.02-bit point/deletion margin. Primary positive in both
fixed view libraries requires positive lower bounds, with
positive 95% lower resampling endpoint, passing support and
worst deletion beyond the same margin. Negative and
equivalent classes require the full upper/lower enclosure
to establish those states. Companions cannot rescue ORDER.
A positive original but open lower stays an open reading
constraint. Shared fit/selection error and unknown manuscript
readings remain outside the interval.

Qualify exact count frontiers against brute force on invented
signed scores, zero support, changing class membership and
nontrivial corner choices. Run both complete invented schema
paths and an independent emitted result/inference audit plus
the 84 shared tests. Cap 240 seconds/768 MiB each phase,
8 MiB decoded output and 32 MiB total. Checkpoint each
original physical group, preserve original failures and
retire unopened exact passes. No actual retry or new scope.
