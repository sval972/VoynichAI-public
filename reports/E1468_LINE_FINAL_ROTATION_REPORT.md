# E1468 — Recorded line-final starts beat both one-sign moves

4 November 2026, cycle 79 block 2. `DIRECT_ADVANTAGE`,
independent `AUDIT_PASS`. Frozen in `86a274cf2f`.

## Plain-language account

We asked whether the last word on a line is an ordinary
word written with a different starting point. The test
considered two fixed rules. One moves the first sign to
the end, and the other moves the last sign to the start.
Both keep the word length and the signs in the same
circular order. We used words from inside lines on other
manuscript groups to estimate how often each circular
spelling starts at each possible point.

On supported line-final words, the recorded starting point
scored about five bits per word better than either move in
both transcriptions. The second-to-last words also favored
their recorded spelling, as the control required. This is
evidence against either obligatory move when a recurring
circular order can use the ordinary interior spelling law.
It leaves less familiar forms and other line-ending rules
open. It falls short of an intermediate breakthrough.

## Frozen results

Direct minus movement in equal physical-group bits per
supported word, with paired 95% resampling intervals.

| Role / contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Final, direct over first to end | +4.911 [+4.634, +5.180] | +5.537 [+5.286, +5.832] |
| Final, direct over last to first | +4.955 [+4.690, +5.211] | +5.596 [+5.357, +5.884] |
| Penultimate, direct over first to end | +5.033 [+4.825, +5.244] | +5.614 [+5.423, +5.782] |
| Penultimate, direct over last to first | +5.084 [+4.880, +5.295] | +5.724 [+5.523, +5.906] |

The first-to-end model scores the probability of the word
obtained by undoing that movement. Final first-to-end
minus last-to-first is +.043606 ZL and +.058641 IT, with
positive ranges. The two moves tie on 199 of 203 ZL and
577 of 595 IT supported final words. This secondary ranking
does not change the direct advantage.

The final support is 203 of 682 ZL and 595 of 1,575 IT
words, in 39 and 43 groups. The penultimate control keeps
330 and 925 words, in 38 and 44 groups. Final exclusions
are 68/205 short or periodic words and 411/775 with low
fitting support. All words remain recorded. The common
phase law is supplied with the circular order and does
not predict whole words or the layout. No reading,
historical transformation or language follows.

The auditor constructed the rotations by deque operations,
fit by subtracting whole folds, and checked the exact
rational phase probabilities. Every identity, support
count and group result agrees within tolerance. Four
derived TRAIN passes closed. Producer 0.52 seconds,
auditor 0.56 seconds.

## Next decision

Screen one open-vocabulary check of the restriction. Use
the fixed E1377 stopped spelling law fit to off-fold interior
words and renormalize it over every distinct rotation.
Restrict the evaluation to circular orders absent from that
fit. A persistent direct advantage would extend the result
beyond recall of the exact interior vocabulary. A weak or
unassessable outcome would leave the result bounded to known
orders. Keep the same two moves and interior control, with
no search for a different transformation or fitting role.

[Protocol](../experiments/E1468_LINE_FINAL_ROTATION_PROTOCOL.md) · Closure
