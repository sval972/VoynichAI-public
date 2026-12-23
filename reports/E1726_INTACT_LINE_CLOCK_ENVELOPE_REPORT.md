# E1726 — Whole-line alternatives retain a positive clock gain below the joint margin

## In plain language

We let each of 679 common lines use the whole spelling from
either transcription. The two versions of the model trained on
different witness data, with each tested physical group held out.
We found the selection least favorable to each model's earlier
spelling gain at the same word length.

The gain stays positive under every allowed selection when
physical groups receive equal weight. The least favorable
result for the IT-trained model is about .027 bits per word,
below the preset .03 margin. The joint result is unresolved.
This makes the gain harder to attribute to choosing a few
particular recorded lines. It leaves shared reading errors,
alternative choices within a line and omitted lines open.

Next test a different source of predictive information. Once a
target's scaffold is given, ask whether an earlier instance of
that same scaffold is more informative about doubling than an
otherwise comparable word with a different scaffold.

## Frozen evidence

`UNRESOLVED`. Complete support passes. There are 679 common
lines in 43 groups, 238 different tails across 35 groups and
4,945 guaranteed words. Pure ZL and IT retain 4,968 and 5,023
words. In 113 differing tails the exact width vectors still
agree. Equal-group conditional bits per word follow.

| Fitting witness | Exact selection minimum with rounding allowance | Selection maximum | Pure ZL | Pure IT |
| --- | ---: | ---: | ---: | ---: |
| ZL | +.045629 [.021019, .070583] | +.061960 | +.056313 | +.051251 |
| IT | +.027349 [.002410, .051151] | +.045031 | +.037602 | +.034761 |

Both conservative minimum ranges lie above zero. The joint
margin misses because the IT-trained minimum is below .03.
The reported ranges resample fixed fits on reused TRAIN groups.
The test omits page reuse at scoring time so choices at earlier
lines do not alter later probabilities. It is an envelope for
the fresh within-width spelling law. No historical decoding,
physical reading or certified intermediate breakthrough.

## Verification and closure

Exact integer-gain certificates use a fixed rounding allowance.
A sorted breakpoint sweep and fractional fixed-point iteration
recover identical per-group optima and selection records.
The complete producer and auditor payloads are byte-identical.
Both exact derived TRAIN passes are closed. They took 7.63 and
7.97 seconds under 108 MB. No raw, images, protected, outside
data or retry.
[Protocol](../experiments/E1726_INTACT_LINE_CLOCK_ENVELOPE_PROTOCOL.md)
and closure.
