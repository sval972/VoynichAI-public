# E1800 — The fixed static scaffold misses all four full comparisons

## In plain language

We tested a process that groups nearby spellings by a single
position where a sign can be inserted or changed. Each page
can draw from a shared spelling family, while the overall
probability of each word stays the same as in the disjoint-link
comparison. Both models had to match the same exact-pair,
one-edit-pair and double-edit rates.

The static model misses the full comparison in all four panels.
In three panels it cannot match the two pair rates. In IT EVA
it can match the pair rates, but predicts too many double edits.
Some group deletions restore a fit, so the joint result remains
unresolved. Next test whether allowing any allocation among
one-site families can account for the same rates.

## Frozen evidence

**UNRESOLVED_STATIC_SCAFFOLD**, byte-identical **AUDIT_PASS**.
The fixed E1798 observations and independent coefficients match
in every cell. All support gates pass. Statuses include the full
sample and 36 single-group deletions.

| Witness and units | Full result | Pair obstruction | Double-edit obstruction | Construction |
| --- | --- | ---: | ---: | ---: |
| ZL EVA | Pair obstruction | 36 | 1 | 0 |
| ZL STA1 | Pair obstruction | 37 | 0 | 0 |
| IT EVA | Double-edit obstruction | 0 | 32 | 5 |
| IT STA1 | Pair obstruction | 31 | 4 | 2 |

The full normalized separating gaps after the tolerance bands
and rounding are .001515, .007368, .000262 and .000472 in
table order. In IT EVA the separating direction has a negative
double-edit coefficient. Its five constructible deletions are
f11, f16, f20, f56 and f77. The IT STA1 constructions occur
after omitting f22 or f56. The ZL EVA f11 deletion still fails,
now on the double-edit rate with certified pair feasibility.

E1799 constructs every EVA panel under its actual disjoint-link
geometry. The fixed static model therefore has a narrower fit
in EVA under this comparison. Both studies leave grouped-unit
and deletion sensitivity. This tests a fixed choice of how words
share productive signatures. It leaves arbitrary static vocabularies,
other shared families and historical meaning open.

Both derived E008 and authored E1798 passes in each phase are
closed. Producer 25.48 seconds and auditor 37.77 seconds,
under 137 MB. [Protocol](../experiments/E1800_STATIC_SCAFFOLD_CAPACITY_PROTOCOL.md)
and closure.
