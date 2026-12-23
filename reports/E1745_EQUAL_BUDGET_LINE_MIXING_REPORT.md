# E1745 — More page examples help, with equal-count distance mixing unresolved

## In plain language

The previous comparison favored a model that pooled near and distant
lines. That model also saw twice as many examples. We tested two
complementary mixed samples, each with as many examples as a near-only
or distant-only sample. The full pool still predicted better. The
mixed samples with equal budgets did not reliably beat both rivals.
This leaves the value of spreading a fixed sample across distances
open. There is a verified benefit from the larger pool at these
settings, with no evidence here that distance mixing alone is needed.

The next question moves from predicting visible spellings to
recovering a deliberately masked recorded space. Compare two cuts
with exactly the same letters and unordered lengths to find out
whether examples from the page can help distinguish the cuts.

## Results

FULL_POOL_ADVANTAGE_EQUAL_BUDGET_UNRESOLVED. Both support gates
passed. ZL and IT cover 3,759 and 10,975 comparable words in 32
and 42 groups, with 693 and 2,173 union hits in 24 and 35 groups.
Equal-group bits per comparable target with paired fixed-fit ranges:

| Contrast | ZL | IT |
| --- | ---: | ---: |
| MIX − NEAR | .00168 [−.02563, .03922] | −.01323 [−.02656, −.00030] |
| MIX − FAR | −.00504 [−.04462, .02431] | .01535 [.00309, .02831] |
| FULL − NEAR | .04828 [.00803, .10474] | .02331 [.01200, .03512] |
| FULL − FAR | .04156 [.01537, .06583] | .05189 [.03357, .07262] |
| FULL − MIX | .04660 [.02791, .06766] | .03654 [.02771, .04671] |

MIX is the average of the proper scores from its two alternative
forecasts. FULL combines their probabilities before scoring and
therefore has a pointwise nonnegative advantage over that average.
The material gains against both single-distance rivals are the
substantive full-pool result. The complementary assignment and
even-count support define its scope. Fixed-fit group ranges omit
model selection uncertainty, and the witnesses share manuscript
evidence. No reading, language or intermediate breakthrough follows.

## Verification and closure

AUDIT_PASS, maximum difference 2.132e−14. Producer 13.60 s,
auditor 14.48 s, both under 145 MB. Two exact E008 TRAIN passes
closed. The first invented fixture failure was retained and the
symmetric positive control passed before native access. No
protected, raw, image or outside access.
[Protocol](../experiments/E1745_EQUAL_BUDGET_LINE_MIXING_PROTOCOL.md)
and closure.
