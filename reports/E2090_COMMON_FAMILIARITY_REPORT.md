# E2090 — The unfamiliar spelling reversal came from the probability budget

## In plain language

The longer grouped model did worse on unfamiliar
Voynich words even though it did better on all
words together. The shorter model reserved much
more probability for unfamiliar words. We gave
the two models the same amount for familiar and
unfamiliar words of each length and role. Then we
compared how they distributed the shared amounts
over possible spellings.

With the amounts matched, the longer grouped model
scores unfamiliar spellings better in both
transcriptions. The advantage over the shorter
history also holds on familiar words. A hybrid that
uses the shorter model for unfamiliar spellings loses
on whole words. The longer typed model still beats
the longer grouped model on unfamiliar IT words.
Every independent model predicts too few same-role
repeats. Next test a first-order grouped model that
can vary its probabilities by position in the word.

## Frozen decomposition

**GAIN_RECOVERED**. All complete forecasts share
the exact same role- and fold-specific probability
for each joint typed width and familiarity state.
The models withhold the observed width, familiarity,
earlier words and held grouped paths during
prediction. The unfamiliar subset selects held
outcomes for evaluation and uses those same complete
forecasts. The original group-two minus group-one
score equals the equalized spelling contribution
plus the original budget contribution for each
held word. Ranges are 2,000 paired physical-group
resamples with equal group weights and all deletions.

| Unfamiliar comparison, bits per word | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Original group two − group one | −0.27347 [−0.43045, −0.12429] NEGATIVE | −0.17897 [−0.34249, −0.01097] NEGATIVE |
| Original probability budget | −0.52040 [−0.54558, −0.49436] NEGATIVE | −0.51631 [−0.53791, −0.49664] NEGATIVE |
| Within-category spelling | +0.24693 [+0.10009, +0.40431] POSITIVE | +0.33734 [+0.17211, +0.49860] POSITIVE |
| Equalized group two − typed two | +0.13223 [−0.04530, +0.28821] OPEN | −0.15619 [−0.32198, −0.01320] NEGATIVE |
| Equalized group two − CAL_CLOCK | +1.02771 [+0.79726, +1.24826] POSITIVE | +1.04440 [+0.80014, +1.28376] POSITIVE |

Unfamiliar support is 1,300 and 2,557 words in
43 and 45 physical groups. The observed unfamiliar
loss is fully accounted for by the adverse category
allocation in this exact fitted comparison. The
positive adjusted spelling result is independent of
the choice of common positive category budget as a
paired ratio, while absolute scores use CAL_CLOCK.

## Complete and familiar outcomes

The adjusted grouped-order-two gain also passes on
3,700/10,119 familiar words at +.36393/+.39553 bits.
The full-word support is 5,000/12,676. The hybrid
has exactly the same familiar probabilities as group
two and unfamiliar probabilities as group one, with
the same full normalization.

| All words, bits per word | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Equalized group two − group one | +0.33648 [+0.26581, +0.40716] POSITIVE | +0.38111 [+0.31870, +0.44929] POSITIVE |
| Equalized group two − typed two | +0.09550 [+0.03447, +0.15448] POSITIVE | +0.02918 [−0.01507, +0.07191] OPEN |
| Equalized group two − CAL_CLOCK | +0.60475 [+0.49388, +0.70703] POSITIVE | +0.43305 [+0.33510, +0.52596] POSITIVE |
| Hybrid − equalized group two | −0.07994 [−0.13606, −0.02749] NEGATIVE | −0.08201 [−0.12196, −0.04155] NEGATIVE |

Every equalized model shares CAL_CLOCK's predicted
unfamiliar rate. The observed minus expected gaps
are .054 and 1.186 percentage points and pass the
five-point equivalence criterion. Exact repeat gaps
remain positive in all ten model–view comparisons
at the .5-point margin. Group-two misses by 1.425
and 1.019 percentage points on 4,741 and 12,388
eligible positions. The result reuses adaptively
studied TRAIN, separate related witnesses and
documented representations. It establishes no
historical mechanism, language, meaning or certified
intermediate breakthrough.

## Verification and closure

Freeze `b035bf29cb7178131d7171eeba4dc09c50dee40d`. Producer SHA256
`15ad296c9e953a7d9a1cd28bfa20d436b5d24333f73b0e9854afb3288174eb15`. Exact controls distinguish a pure
budget effect from a within-category loss and
verify the fully normalized hybrid. The first
output-only import hit Python's recursion limit
before reading results. Its original receipt is
preserved. The bounded wrapper correction changes
no analysis code or probabilities. Both actual
phase launchers and numerical reconstruction pass,
including E2089's old endpoints from authored
report means. Maximum numerical delta 4.796e−14,
producer 18.526 s, auditor 22.172 s, peaks under
209 MiB and 6,398,375 decoded result bytes. Two
strict E008 passes close. No old result payload,
protected data, raw transcription, images or
outside access.

[Protocol](../experiments/E2090_COMMON_FAMILIARITY_PROTOCOL.md) |
Closure
