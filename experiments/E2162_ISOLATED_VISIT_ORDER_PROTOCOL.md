# E2162. Exact inventory and serial order at isolated visits to a shape

## Source and admission

One producer and one auditor pass of the strict E008
derived TRAIN file `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Preserve physical folds, separate ZL and IT, all original
typed word slots and roles, 5,000 and 12,676 respectively.
Use literal pages. Keep related earlier passes closed,
including E2064, E2092, E2094, E2158, E2159, E2160
and E2161. The source history
index miss lacks independence or access implications.
No old score payload, raw, protected, image, historical
or external source access.

## Fixed layout and forecasts

Shape is typed width, initial q and terminal y. Reconstruct
each original page and role stream. A singleton is a
one-word maximal run of that exact shape in that stream,
including the first or last slot under the recorded boundary.
Positions inside all multiword runs and their spellings stay
fixed. For any singleton shape with at least three slots on
that page and role, keep its entire exact spelling multiset.
The selection of slots and triples depends on the shape
path alone. Use every consecutive triple in the resulting
singleton subsequence of its shape, with overlapping windows.
They can be separated by unselected multiword runs of that
shape. Keep only triples with three distinct original line
loci in the layout companion.

For each triple (u, v, w), record the exact repeat and
one-sign variant indicator on (u,v), (v,w) and (u,w).
A variant means unequal typed strings differing at exactly
one codepoint. Our contrast is the mean of the first two
indicators minus the third. This compares both closer pairs
to the outside pair on the same slots. No baseline fit,
actual future information supplied to a complete forecast
or choice of observed repeats enters eligibility.

Under a stable page and role preference for any exact
shape, independent singleton spellings are exchangeable
after conditioning on their full shape-specific multiset.
This remains true if multiword runs use local retention
that resets whenever the shape changes. A pair from two
distinct fixed slots has the common finite-inventory
probability (count of ordered qualifying pairs divided by
m(m−1)), at every edge of each triple. Record both the
exact and the one-sign probabilities as accounting
companions. The primary differences cancel them.

A stationary retain-or-redraw spelling process indexed by
visits to a shape can cross all intervening shapes. Its
pair law at two specific visits is a fresh stationary
pair plus an exact-copy term with cumulative copy
probability c, the product of nonnegative retention rates
between visits. A longer interval has product c12*c23,
at most each closer interval's product. Thus on the
same shape path the exact repeat contrast is nonnegative,
and the distinct one-sign contrast is nonpositive, before
conditioning on spelling counts. This directional claim
allows other shape visits between singletons and fixed
mixtures of such laws. It concerns this exact-copy model
with a common stationary spelling marginal at each shape,
not arbitrary variation of preference inside a page.

## Support and interpretation

Keep both endpoints in both witnesses and original group
weights. Report all three edge probabilities, all counts,
numbers of exact and variant variable triples, and expected
inventory pair rates. For each primary endpoint require
500 triples, 20 physical groups, 40 variable triples and 12
variable groups. For the distinct-lines companion use 300,
20, 30 and 10 respectively, without promotion into the
primary decision. A variable triple has unequal indicators
on its three edges. Use .005 and the usual paired equal-
group interval and every-deletion rules. Use 2,000 group
resamples at seed 2162000 plus 1,000 per witness, 100 per
panel and 0/1 for exact and one-sign.

If both exact effects are positive, the exchangeable
singleton model at fixed page inventory fails in this
scope. If both positives extend to the one-sign effects,
also reject pure serial exact retention as sufficient for
both signs. Record exact-positive and variant-direction-
compatible separately when each one-sign effect is
negative or practically equivalent. Equivalent near-zero
is not evidence for the theoretical direction. Open,
negative exact, and insufficient support dispositions are
retained. Results omit refitting and selection uncertainty
and concern related adaptive TRAIN views. Position- or
subgroup-specific preferences remain possible and similar
spelling gives no meaning.

Qualify exact finite permutations, conditional pair laws,
both full invented paths with opposite planted directions,
independent output verification and 84 regressions.
Local 240 seconds and 768 MiB, 8 MiB encoded results plus
1 MiB progress per phase. Preserve checkpoints per group.
No native retry or backfill. Consume and close only the
named exact phases, retiring unused scopes on failure.
