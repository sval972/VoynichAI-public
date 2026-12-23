# E2144. The opening did not improve the tested ending forecast

## In plain language

We paired words from the same page that had the same
length, place on a line and two signs just before the
ending. We kept the two recorded endings available and
asked which ending went with which word. One model could
also look at the first sign, beyond the recent context.

Adding the opening hurt prediction in the IT transcription.
The uncertainty range in ZL leaves the effect open.
The nearby-sign model also failed to beat equal odds in
either reading. In IT the added information still hurt
when we matched all three nearby signs or balanced how
many candidate spellings appeared in training. Unfamiliar
words leave the question open or lacked enough coverage.

This limits the specific rule tested for predicting final
signs. It leaves other ways that word parts might depend
on one another open. Next we will test a different
question about where nearby spellings vary. A copying rule
that changes only word edges predicts a different balance
of edge and middle changes from some interior-edit rules.

## Frozen results

**OPEN_OR_MIXED.** The primary passed support in both
separate readings. Cases are actual same-page pairs
of width at least five with distinct first and last
signs. Putting the two endings into the two partly
observed words is a normalized binary choice. TWO
assigns equal odds everywhere by construction. Exact
three-sign context ties also make THREE identical to
FAIR in the SAME_THREE companion.

| FULL, bits per assignment | ZL, 187 choices / 19 groups | IT, 1,562 choices / 32 groups |
| --- | --- | --- |
| THREE_PLUS_OPENING over THREE | −.05366 [−.14472, .03641] OPEN | −.12498 [−.23677, −.03264] NEGATIVE |
| THREE_PLUS_OPENING over FAIR | −.06776 [−.16667, .03784] OPEN | −.12127 [−.25258, .01557] OPEN |
| THREE over FAIR | −.01411 [−.12184, .08649] OPEN | +.00371 [−.06283, .07380] OPEN |
| OPENING over THREE | −.02323 [−.17360, .12765] OPEN | −.02725 [−.13747, .06595] OPEN |

The all-deletion range for the primary contrast is
[−.07492, −.02487] in ZL and [−.13651, −.09138] in IT.
The paired range still crosses zero in ZL. In IT the
combined law also loses to OPENING alone by −.09772
[−.19066, −.01996], under the frozen rule.

| Companion | ZL choices / groups | IT choices / groups | Combined minus THREE in IT |
| --- | ---: | ---: | --- |
| SAME_THREE | 59 / 11, insufficient | 484 / 28 | −.21322 [−.43197, −.02709] NEGATIVE |
| STOCK_MATCHED | 118 / 16, OPEN | 1,012 / 29 | −.17056 [−.30825, −.06309] NEGATIVE |
| MARKER_MATCHED | 77 / 15, insufficient | 580 / 28 | −.11144 [−.23926, −.01070] NEGATIVE |
| ALL_UNFAMILIAR | 22 / 7, insufficient | 80 / 17 | +.04301 [−.05214, .14490] OPEN |

The census retains all 5,000/12,676 noninitial words
and 5,038/28,270 within-cell pairs before excluding
identical openings and identical final signs. Pair
overlap and recurring forms stay within their physical
group. Probabilities condition on the recorded width,
role, partial words and two actual final candidates.
Fixed-fit ranges under adaptive TRAIN and correlated
transcriptions leave no certified intermediate
breakthrough, mechanism identification or reading.

## Verification and closure

Both exact strict E008 phases close. Producer 5.600 s
and auditor 4.238 s with max score delta 5.684e−14
and 63,765 encoded bytes. The independent ledger
verification reconstructs the group decisions and
checks the exact local ties. Both full owned phases,
companion exclusion branches and 84 regressions pass.
No source retry, protected data, raw, image, external
or historical data entered.

[Protocol](../experiments/E2144_OPENING_INFORMATION_AT_FIXED_END_CONTEXT_PROTOCOL.md) |
Closure
