# E1759 — Disjoint copy blocks retain pair and triple capacity

## In plain language

An independent page anchor keeps favoring the same spelling
across many lines, which gave too many three-way matches.
This different mechanism allows each slot to be linked to
only one other slot across lines. The linked pair can share
a spelling, while other blocks draw independently. The
original probability of each spelling stays fixed.

The mathematical bounds leave room for the observed number
of pairs and triples in both transcriptions. The bounds give
each link favorable positions even when those choices could
conflict. Next check whether an actual randomized matching
of disjoint links can attain both rates.

## Conditional capacity

DISJOINT_COPY_BLOCK_CAPACITY_OPEN. The roster reproduces
68,569 same-role familiar pairs and 1,495,145 triples across
36 groups. Observed equal-group rates are .03370232 for
pairs and .00068403 for triples.

| View | Independent pairs | Pair ceiling | Relaxed triple range at matched pairs |
| --- | ---: | ---: | ---: |
| ZL | .01150995 | .16428509 | .00023888–.00177818 |
| IT | .01399458 | .16628005 | .00035888–.00207363 |

All 74 full-view and single-group-deletion panels retain
capacity and the guard leaves every decision unchanged.
The lower edge of the relaxation can place every selected
link between long lines even when that would use the same
slot twice. The upper edge gives all links the reverse
advantage. There is room in the outer interval, with no
constructive fit or held prediction yet.

The independent integer matching and fractional allocation
audits agree byte for byte. Producer 17.06 s and auditor
30.01 s, both under 118 MB. Two exact derived TRAIN passes
closed. No protected access, language or certified
intermediate breakthrough.
[Protocol](../experiments/E1759_DISJOINT_COPY_BLOCK_BOUND_PROTOCOL.md)
and closure.
