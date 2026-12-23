# E2082 — IT excludes a fixed-rate ending-only stationary update class

## In plain language

An earlier generator repeated too many words. We
asked how far we could remove that problem without
changing its overall word probabilities, its rate
of using memory, or which part of a word can change.
If one spelling accounts for most of an edit
family's probability, any update that stays inside
that family and keeps the same spelling probabilities
must sometimes repeat it. We allowed every possible
update within the family and counted unfamiliar
spellings conservatively.

For IT, even the lower bound for ending-only updates
is 2.17 exact repeats per hundred positions, compared
with 1.40 actually observed. The tested ending-only
class therefore fails in IT at the preset margin.
The beginning family and the larger group of updates
that keep width and q/y have no such exclusion.
ZL does not confirm the ending bound. Next check how
a documented fixed-width writing convention actually
changes this repeat measure in a readable manuscript.

## Frozen evidence

Units are repeats per 100 held same-role predecessor
opportunities. Effects are lower model bound minus
actual, with equal physical-group weights and the
same paired 2,000 draws for all family bounds.

| Witness and update restriction | Actual repeat | Model lower bound | Excess of bound [range] | Disposition |
| --- | ---: | ---: | ---: | --- |
| ZL shape | 1.792 | 0.391 | −1.400 [−2.053, −0.826] | No exclusion |
| ZL beginning | 1.792 | 1.102 | −0.690 [−1.397, −0.073] | No exclusion |
| ZL ending | 1.792 | 1.288 | −0.504 [−1.217, +0.112] | OPEN |
| IT shape | 1.404 | 0.431 | −0.973 [−1.329, −0.639] | No exclusion |
| IT beginning | 1.404 | 1.463 | +0.059 [−0.296, +0.393] | OPEN |
| IT ending | 1.404 | 2.172 | +0.768 [+0.404, +1.102] | POSITIVE |

IT ending's deletions range from +.732 to +.838
points, above the frozen .2-point margin. The
assessment has 4,741 ZL and 12,388 IT original
predecessor pairs, with 69 and 151 actual exact
repeats. This reproduces E2079's observed measure.
All six breadth checks pass. There are 480 resolved
finite edge families in each witness across the
outside-fold fits, three original roles and two
orientations. The unfamiliar mass outside those
enumerations is conservatively assigned. The
complete two-witness outcome is **OPEN**.

A negative difference shows a lower bound below
the observations. It does not construct an
acceptable generator. The IT result excludes every
update confined to the same tested ending family
under the common fitted complete marginals, rates
and same-role donor. A changed marginal, a different
rate or a move outside the family is another premise.
For page-specific stationary marginals with the
same appropriately weighted average Q within each
fold and role, the exact family diagonal bound and
the independent exact-repeat rate are convex in Q.
Their average cannot fall below the bound for Q.
This is a mathematical consequence of that extra
averaging assumption. No page-level law was measured
here. The results supply no historical word meaning,
language, physical unit or certified intermediate
breakthrough.

## Verification and closure

Freeze `4fbb3fc4d941c32cafdd2c8adac74eb6556d63fd`.
Producer SHA256 `ce43aee1fbbe494f03519f0da96623a6dc658f118879faea7fa73e5022728510`.
The independent finite enumeration agrees within
6.662e−16. Output-only verification rebuilds all
known/unfamiliar mass budgets, diagonal floors,
fold separations, comparisons and receipts. Producer
13.018 s and auditor 13.925 s, both below 111 MiB,
347,813 encoded bytes. Both exact strict E008
passes close. Both source-free rehearsal versions
remain available. No raw, image, external, prior
result payload, protected scope or retry entered.

[Protocol](../experiments/E2082_STATIONARY_REPEAT_FLOOR_PROTOCOL.md) |
Closure
