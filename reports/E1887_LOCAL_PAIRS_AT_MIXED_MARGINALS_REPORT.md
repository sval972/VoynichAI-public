# E1887 - Local pairing helps but still misses one-edit neighbors

## In plain language

We kept the spelling probability of each slot fixed and gave
some neighboring slots a preference for words that differ by
one sign edit. The local link produced more similar neighbors
in both transcriptions and slightly improved forecasts on held
lines. The gains were below the predeclared threshold, and even
the highest simulated neighbor rate stayed below the observed
rate in each transcription.

The pairing changes some neighbors without changing which
simulated slots contain unfamiliar words. It therefore leaves
the excessive number of unfamiliar body words and the low
cross-line repeat rate. A next direct comparison would let the
same link act at every adjacent step and test whether the gaps
come from using only nonoverlapping pairs.

## Frozen evidence

**MIXED_MARGINAL_LOCAL_PAIRS_OPEN.** Both views pass support.

| Witness | Groups / words / familiar pairs | Paired MIX minus IID MIX | Paired MIX minus paired BASE |
|---|---:|---:|---:|
| ZL | 43 / 5,000 / 2,495 | +.00984 [.00210, .01790] | +.40600 [.28164, .54482] |
| IT | 45 / 12,676 / 7,303 | +.00732 [.00118, .01386] | +.19318 [.12571, .26397] |

Units are bits per held noninitial slot, with physical groups
weighted equally. Both increments over independent MIX miss
.015 at the point and in every deletion. The comparisons
with paired BASE pass the forecast screen.

| Witness | Measure | Observed | IID MIX median | Paired MIX median / maximum |
|---|---|---:|---:|---:|
| ZL | Adjacent one edit | .04470 | .01672 | .02675 / .04085 |
| IT | Adjacent one edit | .04531 | .02010 | .03295 / .04100 |
| ZL | Cross-line cross-role exact | .00536 | .00210 | .00201 / .00471 |
| IT | Cross-line cross-role exact | .00695 | .00250 | .00258 / .00380 |

All 19 matched cohorts preserve body and final novelty and the
whole-cut rate among unfamiliar finals exactly. Both unfamiliar
body rates remain too high. Unfamiliar final rates pass in both
witnesses. The two transcriptions are views of the same
manuscript. The result conditions on recorded widths and line
layout. It does not identify a historical process.

[Protocol](../experiments/E1887_LOCAL_PAIRS_AT_MIXED_MARGINALS_PROTOCOL.md)
and closure.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 1.11e-16.
Producer 71.2 seconds and auditor 84.1, both below 211 MiB.
Verified both exact E008 source journals and the output hashes.
Both TRAIN passes closed. The original small invented fixture
error is retained. No protected, raw, historical, image or
outside access.
