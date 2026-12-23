# E1783 — Optimal residual editing still leaves the cross-role result unresolved

## In plain language

We gave the different-role equality link more freedom.
The two slots still use the maximum shared probability
for equal words. For the leftover words we found an
actual pairing that produces as many one-edit matches
as possible while preserving each slot's word probabilities.

The extra freedom raises the upper bound, but both full
views still have more one-edit matches than it can supply.
The same physical group with just one eligible pair
prevents the result from passing every deletion. This
leaves the cross-role mechanism comparison unresolved.
Next check the stronger same-role finding under the
archived grouped sign representation.

## Evidence and limits

Both views keep 40,843 cross-role pairs in 42 physical
groups, with 697 exact and 2,257 one-edit matches.
Equal-group rates remain .02181869 exact and .06934103
one edit. All exact-rate bands are feasible.

| View | Constructive one-edit range | Outer one-edit range | Full observed minus upper | Smallest full or deletion gap |
| --- | ---: | ---: | ---: | ---: |
| ZL | [.03724713,.04720731] | [.03693216,.04720731] | .02213373 | −.00090568 |
| IT | [.04862864,.05533209] | [.04808547,.05533209] | .01400894 | .00147481 |

Both full views exceed the upper limit by more than
.005. Each view has 42 excess panels and one open
panel, the f2 deletion. The exact bound uses the
maximum possible one-edit transport for the leftover
words. All 60 directional certificates verify both
marginals and leave only non-edit residual products.
The generous separate role-pair geometry remains a
relaxation for a whole page. The result identifies
neither historical links nor language or meaning.

Byte-identical AUDIT_PASS. Both E008 TRAIN passes
closed. Producer 44.30 s and auditor 54.61 s, each under
128 MB. No protected, raw, prior outcome or outside access.
[Protocol](../experiments/E1783_MAXIMAL_EQUALITY_RESIDUAL_EDIT_PROTOCOL.md)
and closure.
