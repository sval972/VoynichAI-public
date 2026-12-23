# E1300 — Attested intermediate spellings improve the conditional prediction

## Plain language

Two words that differ at exactly two glyphs have two possible
intermediate spellings, each one change away from either word.
We asked whether one of those spellings is already present on
earlier lines more often than the spelling model predicts.
For each earlier donor we considered every possible two-change
word. A candidate with two attested intermediates counted once.

Giving extra weight to candidates with an attested intermediate
improved prediction when each leaf group received equal weight.
The rule beat both alternatives in both transcriptions. When
every pair received equal weight, the IT gain over ordinary
spelling reversed. The test supplies the fact that two glyphs
differ and cannot tell whether the writer passed through the
intermediate. A follow-up should check whether the intermediate
tends to occur after its donor, using matched earlier and later
opportunities around the donor.

## Frozen results

Freeze `9cb5d4dc4b`. Both gates passed. There were 1,492
distinct pairs from 587 ZL targets in 29 groups, and 17,850
pairs from 4,416 IT targets in 41 groups. The observed counts
with intermediates were 417 and 6,083, compared with 333.99
and 5,493.28 expected under BASE. These pooled counts are
descriptive. A uniform twofold tilt can overstate the effect
even when the observed count exceeds the expected count.

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| BRIDGE minus BASE | +.05712 [+.00220, +.11487] | +.02857 [+.00230, +.05847] |
| BRIDGE minus UNBRIDGED | +.16815 [+.05585, +.29218] | +.12068 [+.06842, +.18065] |
| UNBRIDGED minus BASE | −.11103 [−.17577, −.05423] | −.09212 [−.12260, −.06435] |

Equal-group means cleared the frozen decision rule for
`BRIDGE_INTERMEDIATE_ADVANTAGE`. Pooled BRIDGE minus BASE
was +.01703 in ZL and −.01476 in IT. Pairs share targets
and donor pools, and the witnesses share manuscript material.
The conditional association is compatible with several
mechanisms, including a shared spelling family. It does not
meet the standard for a certified intermediate breakthrough.

Four owned checks and both preflights passed. The union
producer (14.79 s) and independent substitution-rectangle
audit (16.31 s) agreed. Four frame and twelve TRAIN archive
passes closed. See
[the protocol](../experiments/E1300_ATTESTED_INTERMEDIATE_PROTOCOL.md)
and the closure.
