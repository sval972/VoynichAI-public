# E2095 — Positional grouped forecasts fall short of stationary longer context

## In plain language

We gave one-group and two-group spelling models
the same information about how close they were
to the end of a word. All models assigned the
same odds to word lengths and fitting-vocabulary
membership. They had to forecast the same whole
typed word, including every possible sequence of
sign groups producing that spelling.

The two positional models score below the best
model that uses the same grouped transition rules
at every position. Comparing the two positional
models with each other gives no clear longer-history
advantage on complete words. The shorter positional
model does improve over its own stationary version
in IT. These specific position rules fail to
explain the best complete scores. Next use the
stronger stationary spelling law to compare
whole-page preferences with borrowing the last
word, after matching the two rivals' adjacent
repeat probabilities.

## Frozen whole-word comparisons

**OPEN**. The primary position-two versus
position-one comparison misses the joint advantage
and equivalence criteria. Position one also
falls short of the required stationary-two
comparison in both views. Complete typed widths,
familiarity marginals and initial group laws are
shared. The original manuscript supplies only
the target word for scoring. Each forecast sums
all grouped paths. All estimates are equal
physical-group bits per word with 2,000 group
resamples and all single deletions. Support is
5,000 and 12,676 words in 43 and 45 groups.

| All complete words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Position two − position one | −0.01407 [−0.05917, +0.02818] OPEN | +0.02564 [−0.00324, +0.05437] OPEN |
| Position one − stationary two | −0.24859 [−0.31068, −0.18786] NEGATIVE | −0.30868 [−0.35939, −0.25633] NEGATIVE |
| Position two − stationary two | −0.26266 [−0.33446, −0.19184] NEGATIVE | −0.28304 [−0.32695, −0.23910] NEGATIVE |
| Position one − stationary one | +0.08788 [−0.00259, +0.17686] OPEN | +0.07243 [+0.01470, +0.13544] POSITIVE |
| Position two − CAL_CLOCK | +0.34209 [+0.19623, +0.46906] POSITIVE | +0.15001 [+0.06588, +0.23531] POSITIVE |
| Stationary two − stationary one | +0.33648 [+0.27093, +0.40806] POSITIVE | +0.38111 [+0.31486, +0.44461] POSITIVE |

## Unfamiliar and absolute outcomes

All realized unfamiliar words use the same full
probabilities. There are 1,300 and 2,557 of them.
The positional two-group history loses to the
one-group alternative in unfamiliar ZL, with IT
open. Both positional laws lose to stationary
two in both witnesses. Both positive comparisons
between position two and CAL_CLOCK pass.

| Unfamiliar words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Position two − position one | −0.15105 [−0.25618, −0.04480] NEGATIVE | −0.07263 [−0.19871, +0.04177] OPEN |
| Position one − stationary two | −0.31697 [−0.46625, −0.16142] NEGATIVE | −0.55571 [−0.67918, −0.42953] NEGATIVE |
| Position two − stationary two | −0.46802 [−0.63965, −0.30035] NEGATIVE | −0.62834 [−0.76622, −0.50528] NEGATIVE |
| Position one − stationary one | −0.07004 [−0.26133, +0.13042] OPEN | −0.21837 [−0.36084, −0.08944] NEGATIVE |
| Position two − CAL_CLOCK | +0.55969 [+0.28055, +0.84224] POSITIVE | +0.41606 [+0.14481, +0.69690] POSITIVE |
| Stationary two − stationary one | +0.24693 [+0.08694, +0.41029] POSITIVE | +0.33734 [+0.16631, +0.49514] POSITIVE |

All laws share the same absolute unfamiliar-rate
predictions and pass the .05 equivalence margin.
They still underpredict same-role repeats in both
views. Position two's shortages are 1.500 and
1.104 percentage points on 4,741 and 12,388
repeat opportunities. The .5-point criterion
misses for all five models. This study tests the
specific position bins and fitted probability
rules. It leaves general positional processes
and E2091's exact forced-cut comparison open.
It establishes no historical writing process,
alphabet, language, meaning or certified
intermediate breakthrough.

## Verification and closure

Freeze `fbc89a6eb89f401839c7111579c72b1b67b4a007`. Producer SHA256
`e7fa7d7b84ca34c50d25e47c2cc39083b64419ad281a57355e5474beae3b654e`. Exact enumerated
invented paths and independent prefix/suffix
normalizations check both the positional and longer
history effects. Output-only reconstruction matches
E2090's authored stationary contrasts on complete
and unfamiliar words and checks original held
groups, every category mass and numerical result.
Audit maximum 5.507e−14. Producer 25.009 s and
auditor 28.298 s, peaks under 336 MiB and
7,171,706 decoded output bytes. Both strict E008
passes close. No previous result body, protected
data, raw transcription, images or outside access.

[Protocol](../experiments/E2095_POSITIONAL_SURFACE_SPELLING_PROTOCOL.md) |
Closure
