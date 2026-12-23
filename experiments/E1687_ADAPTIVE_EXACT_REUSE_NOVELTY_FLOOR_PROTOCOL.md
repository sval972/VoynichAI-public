_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1687 — How little novelty can exact reuse produce?

## Bounded decision

1. Select a sharp lower envelope at fixed fresh spelling law. E1683
   exact memory barely changes excess off-fold novelty. E1554 bounds
   an upper rate for never-before-seen edited neighbors, and E1551
   bounds recurrence for a different set of fresh laws. Neither
   gives the least external-stock novelty attainable from the E1683
   fresh law with arbitrary exact donor selection. A low page floor
   leaves the choice of copying policy open. A high page floor but
   low group floor makes broader memory a material relaxation. A
   high group floor points to a change beyond exact local copying
   with this fresh law.
2. Park narrow repeat order and singleton allocation after the
   audited support nonpasses E1685–86.
3. Park further physical or source access at current scope.

## Input, law and proof

Use pinned E008 derived TRAIN once per phase. SHA history UNKNOWN
within coverage, manually reconciled against E008, E1588, E1620,
E1670–74 and E1683. Reproduce 3,047/7,704 admitted positions and
816/1,850 off-fold novel occurrences. Preserve both witnesses,
role, length, literal edges, exact physical group/page and source
offsets. No actual first word, previous payload, protected roles,

Q is E1683's same positive SPLICE spelling law at each observed
slot. Compute its novel mass q by summing Q over the off-fold
literal stock and taking the complement. A generated word is
unfamiliar when absent from this stock even if generated earlier.
The full same-shape history includes earlier admitted words across
roles. Order by source offset, then locus and retained slot.
For a page scope, never use donors from another page. The group
scope allows earlier words on other pages of the same physical
group. Neither order is authenticated historical chronology.

The first slot of any such shape history must draw Q. Subsequently
an arbitrary nonanticipating policy can draw Q or copy any earlier
compatible word. Before a known spelling exists in its memory,
copying yields novelty with certainty, so drawing Q is optimal.
After a known spelling exists, copying it whenever allowed is
optimal. This policy minimizes novelty pathwise by coupling
conditional Bernoulli draws on the same independent uniforms.
It therefore gives a sharp expectation and lower-tail reference
within the declared family, including adaptive donor and weight
choices based on earlier generated words.

Assess PAGE_FREE, GROUP_FREE, and PAGE_FIXED with a compulsory
Q weight at least 7/(7+n) as in E1683, where n counts prior
same-shape positions. A PAGE_IDEAL relaxation may emit any known
word whenever such a position has any history, including histories
made only of unfamiliar words. It pays only for the first Q draw.
If f is the probability all earlier forced trials in this history
failed to find a known word, a sharp novel probability is
q[f+(1-f)w], where w is the required Q share. Update f by q.
For PAGE_IDEAL, subsequent novelty is zero. Derive fixed-fit
lower-tail Chernoff bounds from independent cell probability
generating functions, verified by an independent first-success sum.

## Frozen assessment

Require 1,000 positions, 20 groups and 300 slots with earlier
same-shape page history in each view. Equal-group expected rates
per 1,000 and observed rates share the same denominator. Report
2,000 paired whole-group draws at 1687000 plus view index.
A material floor violation requires gap >5 per 1,000 and positive
lower endpoint in both views, and fixed-fit lower-tail upper bound
<.01 in each. The Chernoff grid for the sum of group proportions is
0, .5, 1, 2, 4, 8, 16, 32, 64, 128, 256. Optimization over this
fixed grid preserves the bound. These are conditional fixed-frame
model probabilities, with no calibration for fitted uncertainty or
adaptive evidence selection. A floor below observed does not
establish complete process adequacy or any historical mechanism.

Qualify exact finite policy enumeration, nested scope order and
lower-tail recurrence, full-size owned input/gzip and complete
independent audit. Exercise the same layout loader used by the
native entry point. Expected under a minute per phase. Hard 180 s,
512 MiB, 16 MiB final and 4 MiB progress. No native retry. Preserve
original failures and retire unused passes.
