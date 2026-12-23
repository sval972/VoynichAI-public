# E1268 — A preceding line ending did not reliably predict the second glyph

## Plain language

We asked whether a line carries a spelling cue into the next line even
after the opening glyph is supplied. We predicted the second glyph of
the opening word three ways. One used whether the previous line ended in
y, one averaged over other verified line endings on the same page, and
one used the opening glyph and word length alone. We learned these rules
on different physical groups from the ones they scored.

Both transcriptions supplied enough cases. In IT, the page average
predicted better than both the previous ending and the model without
ending information. In ZL the estimates were too uncertain to choose
a model. This leaves the cross-line cue unresolved across the two
transcriptions. The page average may help because its mixture weights
reflect the specific page or because averaging the two distributions
helps in general. A direct comparison with the same mixture using
off-fold frequencies can distinguish those explanations.

## Frozen results

Freeze `b1f6732e18`. `UNRESOLVED`, independent `AUDIT_PASS`.
Two verified geometry populations matched E1212 at 221 and 1,059
links. Fifteen singleton opening words in IT enter only the inventory
of potential donors. The scored populations are 221 and 1,044 targets
in 35 and 43 physical groups. There are 86 and 401 terminal-y targets
and 23 and 39 groups with both flags. The exact ledgers retain excluded
lines, unmatched identities and per-target probability vectors.

| Contrast, bits per target | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| Immediate ending minus page average | +.02415 [−.12739, +.16244] | −.12068 [−.21656, −.03203] |
| Immediate ending minus reset | +.10870 [−.07590, +.28235] | −.01696 [−.12840, +.08700] |
| Page average minus reset | +.08455 [−.03100, +.18781] | +.10372 [+.02763, +.17302] |

The criterion required the same law to beat both others by over .01
bits with positive lower ranges in both witnesses. IT favors PAGE in
this fixed comparison. The ZL immediate-minus-page pooled estimate
also reverses the small positive equal-group estimate. No model
meets the joint rule. The page average can use other same-page
endings on either side of the target line, so it is a retrospective
composition control. The test supplies word length, uses related
TRAIN witnesses and addresses a binary terminal cue at one specific
position. No inscription order, language, reading or certified
intermediate breakthrough follows.

Six owned checks passed. One producer and one auditor pass per frame
and respective readiness ledger are closed, eight derived TRAIN
passes total. No partials or protected inputs. Producer 3.14 seconds,
auditor 3.66 seconds. See the [protocol](../experiments/E1268_CROSSLINE_SECOND_GLYPH_PROTOCOL.md)
and closure.
