# E1853 — Equal role vocabulary sizes do not resolve the final novelty gap

## In plain language

A final word may look unfamiliar because the fitting
vocabulary contains too few other final words. We
gave the final and body fitting vocabularies the same
number of words at each matched pair of widths.
Then we looked up each target in its own role's stock
and in the other role's stock.

Both roles look more familiar in their own stock.
Final words nevertheless remain more unfamiliar than
body words in both readings under the own-stock
comparison. The frozen joint decision stays open
because the mixed-stock baseline is imprecise in IT.
Next equalize how much each fitting page contributes
to the two role stocks.

## Frozen evidence

**EQUAL_ROLE_NOVELTY_OPEN**. Both support gates pass.
ZL has 197 lines in 35 groups and IT has 538 in 41.

| Witness | Own-stock gap [range] | Crossed gap | Mixed-stock gap [range] |
| --- | ---: | ---: | ---: |
| ZL | +.2320 [+.1188,+.3437] | +.2132 | +.2226 [+.1096,+.3309] |
| IT | +.0973 [+.0075,+.1760] | +.0471 | +.0722 [−.0061,+.1429] |

The own-stock gap passes its standalone margin and
direction in both. The IT mixed range crosses zero and
blocks the joint criterion. Neither own gap fits the
equivalence margin. Own rather than crossed stock
reduces final unfamiliarity by .1260 and .0695 and
body unfamiliarity by .1448 and .1197, in ZL and IT
respectively. All four reductions pass their rule.
There is role specialization, but the result does
not explain how either vocabulary was produced.

## Audit and closure

AUDIT_PASS, maximum delta 2.23e-16. Both exact E008
TRAIN passes closed. No raw, protected, images,
historical or outside access. Freeze
3e9c6fc6149a82a4a0b37d49081083d368f1fc60.
[Protocol](../experiments/E1853_EQUAL_ROLE_STOCK_NOVELTY_PROTOCOL.md)
and closure.
