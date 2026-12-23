# E2100 — A previous ending does not improve second-sign forecasts at a fixed first sign

## In plain language

Does nearby text help predict the second sign of a
Voynich word after accounting for its first sign?
We compared two models. One uses the last sign of the
immediately preceding word. The other uses the last
sign of the word two places back. All models predict
the whole current word and give the same probabilities
to each possible first sign, length, final y and
fitting-vocabulary category.

Both of the extra cues predict worse than the strong
base in both transcriptions. They still miss spellings
that differ from the previous word by just one sign.
The established preceding-y and first-q result
concerns a different event. It cannot drive this
comparison because the first-sign probabilities are
held equal. Next test how strongly reuse rules can
favor nearby variants relative to exact repetition,
without choosing a reuse rate.

## Frozen results

**OPEN** under the rule requiring a history winner.
The planned BASE contrasts are negative for both
extra cues in both witnesses. The immediate-versus-
earlier contrast is open with opposite point signs.
The disadvantages extend to unfamiliar complete words.

The original 5,000/12,676 noninitial strict records
remain in the intake. We score 3,636/9,526 original
targets with both recorded earlier noninitial slots in
the same line. Their fitting-unfamiliar counts are
950/1,948. Whole-word primary estimates use 43/45
physical groups. The donor endings are literally
the same for 1,166/2,914 targets. The independently
fitted lag-specific tables still differ for 3,425/9,143
targets overall. No actual first sign or width is given.
The model first-sign, width, final-y and vocabulary
probabilities agree for every possible history by the
complete probability construction.

Equal-group bits per target, 2,000 paired resamples,
all physical-group deletions and the .01 point margin.

### All eligible words

| Contrast | ZL | IT |
| --- | --- | --- |
| Immediate − base | −0.03503 [−0.06313, −0.00745] NEGATIVE | −0.05124 [−0.07449, −0.03091] NEGATIVE |
| Earlier − base | −0.05708 [−0.08303, −0.03116] NEGATIVE | −0.03758 [−0.05634, −0.01897] NEGATIVE |
| Immediate − earlier | +0.02205 [−0.01567, +0.05823] OPEN | −0.01366 [−0.04731, +0.01271] OPEN |

### Realized unfamiliar words

| Contrast | ZL | IT |
| --- | --- | --- |
| Immediate − base | −0.08382 [−0.14996, −0.02248] NEGATIVE | −0.12662 [−0.19258, −0.06931] NEGATIVE |
| Earlier − base | −0.12899 [−0.20314, −0.06165] NEGATIVE | −0.12043 [−0.18408, −0.06201] NEGATIVE |
| Immediate − earlier | +0.04516 [−0.02725, +0.13644] OPEN | −0.00619 [−0.07773, +0.06069] OPEN |

## Absolute checks

| Witness and event | Opportunities | Observed % | Base % | Immediate % | Earlier % |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL adjacent exact repeat | 3,636 | 1.040 | 0.379 | 0.382 | 0.377 |
| IT adjacent exact repeat | 9,526 | 0.992 | 0.381 | 0.376 | 0.381 |
| ZL known one-sign variant | 2,780 | 2.198 | 0.922 | 0.916 | 0.921 |
| IT known one-sign variant | 7,767 | 2.147 | 0.896 | 0.893 | 0.896 |
| ZL unfamiliar | 3,636 | 30.158 | 29.813 | 29.813 | 29.813 |
| IT unfamiliar | 9,526 | 24.396 | 22.587 | 22.587 | 22.587 |

Known one-sign variants are below observed for every
law in both views. There are 47/122 observed variants
in 21/31 groups, retaining the complete replacement
support. The two donor cues barely change this diagnostic.
Exact repeats are lower than observed. This error clears
the .005 probability margin test in IT, with ZL open. All three
unfamiliar probabilities are identical within each view
and both views meet the absolute equivalence check.

The estimates cover the two tested literal second-sign
tables with a strong stationary base. Effects can depend
on the typed sign mapping, original line roles and
fitting choices. The data do not establish conditional
independence or the absence of wider effects. Correlated
TRAIN transcriptions and the fixed histories supply no
reading or certified intermediate breakthrough.

## Verification and closure

Freeze `a2cdafaf443fb14d1536c53f1f8c15f0f25ad7ec`. Producer SHA256
`8d315eded7d8637e955130c43d6ea5b980ebaacaf3cd3f24c81438361db9d0b6`. Finite full-prefix enumeration,
both original later donors, disjoint folds and the
complete first-sign probabilities agree. Numerical
reconstruction uses current results only. Maximum
native delta 9.095e−13. Producer 23.528 s, auditor
23.018 s, both below 143 MiB, 971,852 decoded bytes.
The two full invented phases and 84 regressions passed.
Both exact strict TRAIN phases close. No older result
body, raw, external, image or protected access.

[Protocol](../experiments/E2100_SECOND_SIGN_PREVIOUS_ENDING_PROTOCOL.md) |
Closure
