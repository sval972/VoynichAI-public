_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1280 — Historical cut recovery separates the two models

## Plain language

The Voynich comparison gave the short-gap and whole-word
models almost the same choice accuracy. We asked whether
that happens whenever the alternatives are made by moving
with separate readings that retain and expand documented
abbreviations. Each alternative moved one interior cut while
keeping the glyphs, word count, edge words and length inventory.

The whole-word model recovered the edition's recorded cut
in roughly 99% of the comparisons in both readings. The
short-gap model recovered roughly 94–95%. The historical
benchmark therefore did not reach the preset near-ceiling
criterion for both models. It can distinguish the two models
in known writing. Near-99% recovery by itself is compatible
with the historical whole-word result and the Voynich results.

The comparisons use different written units and amounts of
training data. The alternatives can also differ in how difficult
they are. Before interpreting the contrast between corpora,
check how much of it remains at the same two word lengths
and similar short-gap evidence.

## Frozen evidence

Freeze `e1618d967a`. `HISTORICAL_SHORTFALL`, independent
`AUDIT_PASS`. The archive verification preserved 59,158
accepted aligned pairs, 4,068 exclusions and 11,347 conservative
runs. There were 7,985 admitted runs. The scored population
contained 23,941 aligned opportunities in 5,735 runs across
123 page events. Another 3,847 pairs could move in only one
reading and were retained without scores.

| Endpoint | FAC, marks retained | DIPL, marks expanded |
| --- | ---: | ---: |
| WORD recorded-cut accuracy | .98877 [.98666, .99066] | .98541 [.98294, .98769] |
| LOCAL recorded-cut accuracy | .94983 [.94181, .95607] | .93731 [.93146, .94290] |
| WORD minus LOCAL, bits | +.15302 [+.13789, +.16939] | +.17275 [+.15778, +.18781] |

Equal-page means and paired 95% group ranges. Both LOCAL
upper ranges are below .98. WORD minus LOCAL exceeds .02 bits
with positive lower ranges in both readings and is positive on
all 123 pages in both. The FAC-minus-DIPL difference in that
increment is −.01973 bits [−.02977, −.01008]. E1278's native
raw WORD-minus-LOCAL mean is +.03151 bits, with its calibrated
counterpart unresolved in E1279. E1280 uses the raw laws.

Historical words use original codepoints, with a fitting-fold
alphabet and reserved unknown symbol in probabilities only.
Voynich uses grouped glyphs. Conservative historical runs and
agreed Voynich lines also differ in their sampling and editorial
roles. The two historical readings are related and come from
one edition. The result qualifies this control, with no language
inference, physical spacing adjudication or intermediate
breakthrough.

Four owned checks and both actual metadata preflights passed.
Four exact historical archive passes closed. Producer 24.33
seconds and auditor 36.90. See
[protocol](../experiments/E1280_HISTORICAL_CUT_RELOCATION_PROTOCOL.md)
and closure.
