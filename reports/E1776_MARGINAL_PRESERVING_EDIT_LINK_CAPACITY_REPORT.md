# E1776 — Mixed exact and edit links can reach both cross-line rates

## In plain language

Pure exact copies cannot explain how many words on different
lines differ by one edit. We let a link generate two different
words using a rule that favors one-edit neighbors. The rule
keeps the overall chance of each spelling the same. We
constructed the strongest one-edit link that meets that
condition, then mixed it with exact copies and independent
word draws.

Actual slot arrangements and word distributions can reach
the two observed repeat rates, including when each physical
group is left out in turn. Those mixtures were chosen to
fit the observed rates. Next learn weights on other groups
and test whether the model predicts the exact words that
occur, along with the rates of exact and edited neighbors.

## Exact evidence

Both aligned views give 68,600 eligible pairs in 41 groups,
with 1,696 exact matches and 4,813 distinct one-edit matches.
Equal-group observed rates are .02959228 and .08119391.
The table gives the full constructive intervals after
matching the exact rate and an explicit mixture witness.

| View | Constructive one-edit interval | Witness exact | Witness one-edit |
| --- | ---: | ---: | ---: |
| ZL | [.04033615,.19765912] | .03055346 | .08119391 |
| IT | [.04990063,.20743502] | .03079771 | .08119391 |

The full outer intervals extend down to .03400023 and
.04187491, with the same upper bounds as the construction.
All 84 full and deletion panels are constructive and stable
under the numeric guard. Thirty exact transport certificates
per view reconstruct the probability-preserving word laws.
The maximal one-edit link probabilities range from
.81068 to .98178 in ZL and .90420 to .99107 in IT.

The witness permits different mixture weights for every
cell and uses the target rates. It establishes capacity for
two moments. Spelling predictions, higher-order recurrence,
chronology and historical cause remain open. The aligned
observations are shared across the related transcriptions.
No language or meaning evidence.

Byte-identical AUDIT_PASS. Two E008 derived TRAIN passes
closed. Producer 63.86 s and auditor 82.21 s, each under
161 MB. No protected, raw, image or outside access.
[Protocol](../experiments/E1776_MARGINAL_PRESERVING_EDIT_LINK_CAPACITY_PROTOCOL.md)
and closure.
