# E2132 — Direction between sign fragments improves complete word forecasts

## In plain language

We moved from choosing between two provided spellings to predicting each
complete recorded word. The two main models learned from the same
documented set of fragments, and used the same ways to start and stop.
One model could favor a fragment pair in one direction over the reverse.
The other model required reversible movement between fragments.
Both allowed all compatible fragment splits. Every model gave the
same total probability to words of each length and familiarity, so
different scores trace to how they ranked individual spellings.

Allowing direction improved full-word and unfamiliar-word scores in both
transcriptions, with the largest gains on unfamiliar words. The directed
first-order fragment model did not reliably clear the reference model
on all IT words. Remembering two fragments still helped. The strongest
typed-sign model beat directed first-order grouping on both full
sets. All five models assigned too little probability to repeats
of the previous same-role word. The next comparison will test whether
reversible movement with memory for two fragments can recover the
spelling gain. This is a reproducible constraint on models of these
transcriptions. A reading, language or certified breakthrough remains
unestablished.

## Frozen evidence

**OPEN_OR_MIXED** under the registered joint gate because the
full IT directed model's advantage over CAL_CLOCK is open.
All four directional contrasts pass. Full support 5,000/12,676
across 43/45 groups and unfamiliar support 1,300/2,557 across
the same groups. Equal-group bits per word. Brackets are paired
fixed-fit group ranges.

| Contrast | ZL strict | IT strict |
| --- | --- | --- |
| Full directed over reversible | +0.515 [0.392, 0.633], positive | +0.490 [0.405, 0.575], positive |
| Unfamiliar directed over reversible | +1.448 [1.174, 1.727], positive | +1.555 [1.350, 1.761], positive |
| Familiar directed over reversible | +0.120 [0.020, 0.211], positive | +0.171 [0.091, 0.248], positive |
| Full directed over CAL_CLOCK | +0.268 [0.162, 0.375], positive | +0.052 [-0.048, 0.151], open |
| Unfamiliar directed over CAL_CLOCK | +0.781 [0.608, 0.941], positive | +0.707 [0.482, 0.893], positive |
| Full directed over typed two | -0.241 [-0.317, -0.162], negative | -0.352 [-0.415, -0.294], negative |
| Full directed two over directed one | +0.336 [0.268, 0.408], positive | +0.381 [0.317, 0.446], positive |
| Unfamiliar directed two over directed one | +0.247 [0.084, 0.411], positive | +0.337 [0.175, 0.499], positive |
| Full directed two over typed two | +0.096 [0.034, 0.154], positive | +0.029 [-0.016, 0.072], open |
| Unfamiliar directed two over typed two | +0.132 [-0.040, 0.297], open | -0.156 [-0.322, -0.007], negative |

Without equalizing the familiarity budget, directed over reversible
is +.96312/+.87094 full and +.63568/+.59775 unfamiliar, all positive.
The budget alone contributes +.44824/+.38087 and −.81235/−.95729,
respectively. It conceals part of the directional gain on unfamiliar
spellings and inflates the overall estimate. These terms add exactly
to the raw effect for every prediction. The matched novelty rate passes
the five-point tolerance in both views. Repeat residuals range from
1.422 to 1.505 percentage points in ZL and 1.018 to 1.103 in IT.
All exceed the registered .5-point tolerance. The recurrence check uses
4,741/12,388 same-page same-role positions. No held spelling, word
length or familiarity category was supplied to the predictive law.

This constrains the tested first-order reversible continuation.
The comparison shares start and stop and uses the same documented
fragment fit support. A more expressive reversible law,
transcription artifacts and whole-line organization remain open.
Group resampling omits fitting and selection uncertainty. Both
transcriptions of the same manuscript use adaptively studied TRAIN.

## Verification

The 84 scientific regressions and full-scale owned phases pass.
The owned binding wrapper initially exceeded the inherited import
recursion limit, and the output-only wrapper expected an obsolete
metadata key. Both failures remain, with no source intake or change
to the registered analysis. The frozen preflight was independently
confirmed. Both native phase outputs, source receipts, exact original
benchmark replay from authored E2090 points, support, mass and
direction allocation identities pass. Native producer 23.740 s and
auditor 27.068 s, 6,343,713 decoded bytes, maximum delta 4.796e-14.
Two exact E008 strict TRAIN passes close. No protected, image, raw,
older result payload or outside source was used.

[Protocol](../experiments/E2132_WHOLE_WORD_GROUP_DIRECTION_PROTOCOL.md) |
Closure |
[Portfolio review](RESEARCH_REVIEW_20261117_DIRECTION_WORD_PORTFOLIO.md)
