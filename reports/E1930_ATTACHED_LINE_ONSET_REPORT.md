# E1930 - A simple reset predicts the start of a linked line better

## In plain language

We predicted the first two signs of each securely linked line
in two transcriptions. Using the exact end of the preceding
line hurt. Using a mixture of endings from earlier lines on
the same page also hurt. Treating the physical line break as
if it were any other point in a string did considerably worse.
A forecast learned from comparable starts alone gave the best
score. Earlier work found that a prior line can help predict
the signs after the start. The two observations can coexist.

The next test asks whether an ordinary word start supplies
the apparent reset, given the preceding signs and both word
lengths. The current test does not measure ink geometry or
adjudicate whether a whole word was carried onto a new row.

## Frozen evidence

| Difference, bits per first pair | ZL EVA | IT EVA |
|---|---:|---:|
| Attached over reset | −.282 [−.377, −.193] | −.211 [−.292, −.129] |
| Attached over earlier-page pool | −.080 [−.139, −.022] | −.122 [−.186, −.059] |
| Earlier-page pool over reset | −.202 [−.284, −.124] | −.089 [−.137, −.046] |
| Literal wrap over reset | −1.669 [−2.166, −1.182] | −1.846 [−2.144, −1.546] |

All four differences also remain below −.02 under every
single-group deletion in each witness. The registered outcome
is ATTACHED_LINE_ONSET_OPEN because the two positive
attachment and pooling patterns were the named positive
decisions. The four directional losses are explicit frozen
readouts. The models charge the same probability after the
first pair, so the score differences are also their entire
line-level differences.

There are 226 and 1,213 conservative links in 35 and 43
groups. The donor pool can change the conditioning pair in
195 and 1,128 links across 34 and 42 groups. Every fold
meets its off-fold support gate. The models predict exactly
the same eligible held lines. The bootstrap intervals use
group weighting and are conditional on the reused TRAIN
scope. Smoothing and sparse exact pairs could make a
dependence hard to predict. Recorded page order is a
condition. These models do not establish historical timing,
an alphabet or a reading. No certified intermediate
breakthrough follows.

## Reproduction and closure

Freeze 6084fc816247e611da8305745381390802f91dee.
Both invented phases pass, recovering the planted attachment.
Independent rational probabilities and donor chronology agree
within 2.85e−14 at native replay. Production and audit took
2.40 and 2.93 seconds under 99 MiB. The pair rosters and all
ten held fold support ledgers reconcile. Two E008 TRAIN passes
and two passes on each E1108 TRAIN witness ledger closed.
No protected, raw, external, image, or other witness access.
[Protocol](../experiments/E1930_ATTACHED_LINE_ONSET_PROTOCOL.md) |
Closure.
