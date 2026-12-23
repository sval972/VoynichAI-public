_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1335 — Supplied line inventories close the repeat gap in the point estimates

4 November 2026. Cycle 52 block 5. Freeze `c50b120fbf`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

The spelling model expected about 24 adjacent repeats in each
transcription, while ZL had 49 and IT had 48. We asked what happens
when a reference is told exactly which words appear on a line. It
assigns those words at random to slots of the same length. This keeps
every recorded word and length but varies the allowed word order.

The inventory reference expected 52.3 repeats in ZL and 52.8 in IT.
Its estimates close the gap and slightly overshoot the observations.
The remaining uncertainty spans zero and extends outside the preset
equivalence margin, so the test leaves residual adjacency effects open.
A tighter control preserving the first and last signs gave estimates
even closer to the observations. Too few pairs could change their
repeat status under that control, so those estimates are descriptive.

This identifies the line's word inventory as a useful constraint for
the tested repeat statistic. The reference receives the words and
cannot explain how they got onto the line. The next study should screen
a model that builds a word inventory while reading a line, with a rival
that favors recent reuse. Both would have to predict without seeing
the remaining words. No historical mechanism, reading or intermediate
breakthrough is established.

## Frozen results

All 679 matched lines and 43 physical groups were retained per witness.

| Witness | Observed repeats | Detailed-choice expectation | Inventory at fixed lengths | Inventory at fixed lengths and edge signs |
| --- | ---: | ---: | ---: | ---: |
| ZL | 49 | 23.5831 | 52.3333 | 48.5000 |
| IT | 48 | 23.6315 | 52.7667 | 47.3333 |

Equal-group observed-minus-length-inventory residuals per line were
−.002645 [−.016405, .013219] and −.003896 [−.018576, .011959].
The inventory-minus-choice lifts were .036475 [.016368, .059531]
and .036903 [.017542, .060442]. Fifteen ZL and sixteen IT groups
had negative primary residuals. The primary support passed with 164
mutable pairs in 23 groups and 177 in 24 groups. The edge-preserving
control had 19 and 18 mutable pairs in seven groups each, below the
support threshold. All deterministic pairs stay in the totals.

## Verification and closure

The producer calculated without-replacement expectations from word
counts. The auditor counted eligible labeled pairs independently.
They agreed on all rational totals and paired resampling estimates.
The exact decomposition into inventory lift and residual reproduced
the archived E1334 gap. Fifty-seven source-free checks passed.
Producer and audit took 1.01 and 1.43 seconds. The compressed
aggregate packets total 564,539 bytes.

All six exact derived TRAIN passes are closed. No fit, original
annotation source, raw or protected material, image or external
The secondary window was unavailable.
