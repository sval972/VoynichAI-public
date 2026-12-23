# E1472 — The last two signs improve stopping forecasts

4 November 2026, cycle 79 block 6. `TWO_ADVANTAGE`, independent
`AUDIT_PASS`. Frozen in `b5e31ab67d`.

## Plain-language account

We asked how much of a word's recent spelling helps predict
when it ends. At each position, the simplest forecast knew
how many signs had already appeared and the word's role on
the line. A second forecast also knew the most recent sign.
The third knew the two most recent signs. The final length
and the following signs were hidden from all three.

The last sign supplied most of the improvement. The sign
before it added a smaller but consistent gain in both
transcriptions. The two-sign forecast met the registered
threshold against both alternatives. This constrains the
tested one-sign stopping law. A next comparison can test
whether each sign makes a separate contribution or whether
particular combinations matter. The result concerns a
conditional forecast and falls short of an intermediate
breakthrough.

## Frozen results

Equal-group bits per scored decision, with paired 95%
resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| One sign minus age and role | +.425621 [+.399679, +.451054] | +.447226 [+.429863, +.465572] |
| Two signs minus age and role | +.449884 [+.420911, +.478547] | +.460427 [+.441249, +.480024] |
| Two signs minus one sign | +.024263 [+.019175, +.029035] | +.013201 [+.010753, +.015810] |

The gates passed with 20,719 of 23,991 eligible ZL
opportunities and 53,948 of 58,281 IT opportunities.
They include 4,816/13,013 stops and 15,903/40,935
continuations across 43/45 physical groups. The two-sign
forecast lost to one sign in four groups in each view.
All line records and unsupported opportunities remain.

The audit recomputed off-fold probabilities using alternate
traversal, count subtraction and rational forecasts. It
reproduced line identities, event and support digests, line
scores and summaries. Four derived TRAIN passes closed. Each phase
took about 1.26 seconds. The role of the word is supplied.
No full spelling distribution, new boundary adjudication,
historical mechanism or language claim is established.

[Protocol](../experiments/E1472_DIRECT_STOP_CONTEXT_PROTOCOL.md) · Closure
