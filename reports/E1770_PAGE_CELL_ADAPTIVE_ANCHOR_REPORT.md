# E1770 — Page-specific independent anchors escape the earlier bound

## In plain language

Earlier tests ruled out the specified independent favorite-word
mechanism when one set of weights applied to a whole physical group.
We now let the weights vary across pages, line roles and spelling
classes. We calculated the lowest three-way repeat rate the
mechanism could give while reaching the observed two-way rate.

The relaxed model can put all of the required extra pairs in
cells containing only two eligible lines. Those cells cannot
produce a three-way match. This explains why the earlier bound
does not extend to the more flexible mechanism. The next test
will match pair and triple rates on the same sets of three lines.
Every counted pair will therefore have an eligible third slot.

## Exact evidence

The same 36 groups supply 68,569 pairs with 1,696 hits and
1,495,145 triples with 1,985 hits in each view. Equal-group
observed rates are .03370232 for pairs and .00068403 for triples.

| View | Required excess pair rate after tolerance | Capacity in cells with no triple opportunities | Lowest allowed triple rate | Highest lower-bound minus observed gap over all panels |
| --- | ---: | ---: | ---: | ---: |
| ZL | .02019237 | .04079658 | .00023888 | −.00034455 |
| IT | .01770774 | .04102323 | .00035888 | −.00022311 |

All 74 full and deletion panels are open under the declared
guard. The full optima have zero dual prices. All their
pair-excess allocations are in cells with no triple opportunities,
so the triple floor equals the independent baseline. The bound
allows arbitrary cell weights, drops the upper pair restriction
and gives the anchors more mass than the fixed marginal law may
permit. It supplies no actual set of anchor weights, historical
process, language or meaning. E1758 remains valid for its
physical-group-constant weights.

Byte-identical AUDIT_PASS and exact primal-dual equality.
Both E008 derived TRAIN passes closed. Producer 17.98 s and
auditor 40.33 s, under 118 MB. No protected or outside access.

[Protocol](../experiments/E1770_PAGE_CELL_ADAPTIVE_ANCHOR_PROTOCOL.md)
and closure.
