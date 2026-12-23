# E2089 — Longer context still helps after grouping signs

## In plain language

We compared five forecasts for the same complete
visible Voynich words. Some typed character strings
can be made from several different sequences of
documented sign groups. The grouped models add the
probabilities of all these paths and are given the
same overall typed word-length probabilities as the
typed models. Looking two groups back still improves
whole-word prediction over looking one group back
in both transcriptions. This rules out the tested
grouping as a sufficient explanation of the longer
context advantage.

The ranking reverses on words absent from training.
The simpler grouped model scores the unfamiliar
spellings better, even though it reserves too much
overall probability for unfamiliar words. The next
test gives both models the same unfamiliar-word budget
at every width and role, to separate the budget from
the models' rankings of possible unfamiliar spellings.
The grouping comes from recorded transcription rules.
The result establishes no historical alphabet or
reading.

## Frozen complete predictions

**LONGER_GROUPED_CONTEXT_PERSISTS**. Every law predicts
the original typed word and assigns the same exact
marginal probabilities to typed lengths per role and
fold. No held width, path or familiarity is supplied.
All effects are equal-group bits per word with 2,000
group draws and all single-group deletions. The full
cohort contains 5,000 ZL and 12,676 IT words in 43
and 45 physical groups.

| All words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Grouped two − grouped one | +0.32971 [+0.25894, +0.40254] POSITIVE | +0.37102 [+0.31269, +0.43223] POSITIVE |
| Grouped one − typed two | −0.24390 [−0.31919, −0.16379] NEGATIVE | −0.35160 [−0.40967, −0.29542] NEGATIVE |
| Grouped two − typed two | +0.08581 [+0.02284, +0.14477] POSITIVE | +0.01942 [−0.02438, +0.06165] OPEN |
| Typed two − typed one | +0.81854 [+0.71364, +0.91059] POSITIVE | +0.89086 [+0.81714, +0.95998] POSITIVE |
| Grouped one − CAL_CLOCK | +0.26383 [+0.15673, +0.36432] POSITIVE | +0.05004 [−0.04030, +0.13933] OPEN |
| Grouped two − CAL_CLOCK | +0.59353 [+0.49319, +0.69080] POSITIVE | +0.42106 [+0.32794, +0.51755] POSITIVE |

Group-two gains over group-one survive every deletion.
Grouped one scores below typed two in both views.
Grouped two exceeds typed two in ZL, while IT is open.
This supports longer history after fitting the specific
unit mapping without ranking whole representations
in every setting.

## Unfamiliar word scores and absolute adequacy

The previous complete forecasts are evaluated on the
1,300 / 2,557 held words absent from the fitting stock.
This subset uses exactly the same unconditional scores.

| Realized unfamiliar words | ZL [range] | IT [range] |
| --- | ---: | ---: |
| Grouped two − grouped one | −0.27347 [−0.42939, −0.11596] NEGATIVE | −0.17897 [−0.34227, −0.01335] NEGATIVE |
| Grouped one − typed two | +0.23308 [+0.03383, +0.43744] POSITIVE | −0.16418 [−0.34634, +0.00241] OPEN |
| Grouped two − typed two | −0.04039 [−0.20759, +0.12132] OPEN | −0.34315 [−0.49431, −0.18961] NEGATIVE |
| Typed two − typed one | +0.19874 [+0.01377, +0.38034] POSITIVE | +0.43341 [+0.25989, +0.60457] POSITIVE |
| Grouped one − CAL_CLOCK | +1.29808 [+1.11205, +1.47172] POSITIVE | +1.29443 [+1.07555, +1.49890] POSITIVE |
| Grouped two − CAL_CLOCK | +1.02460 [+0.80021, +1.24886] POSITIVE | +1.11546 [+0.87805, +1.37054] POSITIVE |

At a five-percentage-point margin, grouped two and
CAL_CLOCK meet unfamiliar-mass equivalence in both
views. Grouped one's observed minus expected gaps
are −8.689 and −6.631 points and negative in both.
The grouped two gaps are −.475 and −.500 points.
Part of the unfamiliar score reversal may come from
assigning less probability to the unfamiliar category.
That allocation alone does not reveal how the models
rank unfamiliar spellings of the same width and role.
All five independent laws underpredict exact same-role
repeats in both readings. Grouped two misses by 1.415
and 1.016 percentage points, against a .5-point margin.

## Path coverage and verification

There are 3,373 and 8,354 words with multiple possible
fit-map paths. The recorded canonical path can be
expressed for 4,998/5,000 and 12,672/12,676 words.
Among those cases, its mean probability share under
grouped two is 99.548% and 99.643%. Those probabilities
come from the fitted models. Alternative path mass
remains included even when it is small. Per-fold
inventories have 41–42 and 49–50 atoms with documented
fallbacks, each learned from strict TRAIN spans alone.

Freeze `f1950067cae5c5076a1b7f04adfdaf11ad4102e9`. Producer SHA256
`d9fd567b4351df095bffc0749a1673bcad5799808644c7aee59eca38b3fa517e`. Exhaustive owned surface and width
checks, independent forward and backward calculations,
E2086 typed benchmarks, fitted role/fold identities,
and numeric-only reconstruction pass. Producer 18.007 s
and auditor 21.192 s, peaks under 209 MiB, maximum
delta 1.137e−13, and 7,116,378 decoded result bytes.
Two scoped strict E008 passes close. The original units
and input hashes are preserved. No protected or outside
material, raw transcription, images or old result
payload entered. This is an exact structural
comparison in adaptively reused TRAIN and offers
no independent confirmation or certified intermediate
breakthrough.

[Protocol](../experiments/E2089_GROUPED_SURFACE_CONTEXT_PROTOCOL.md) |
Closure
