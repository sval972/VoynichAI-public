# E2133 — Direction still helps when spelling models remember two fragments

## In plain language

We asked whether the earlier directional benefit came from giving
the reversible model too little memory. Now both models remember
two preceding fragments, learn from the same fitting examples, and
assign the same overall probabilities to word lengths and vocabulary
categories. They use the same ways to start and stop a word. One must
have a reversible stationary continuation sequence. The other may
favor particular ordered triples of fragments.

The reversible model improves when given more memory. Direction
between fragments still improves complete word forecasts in both
transcriptions. The gain is larger for unfamiliar words. Both
directed comparisons also beat the reference model as required
by the registered rule. An older directed model that learned only
from within-word transitions still scores better than the new
directed model. All the independent word models still predict
too few exact repeats.

This separates two specific spelling mechanisms. It leaves open
whether the fragments correspond to physical writing units. The
trials are on previously studied training material, and both
transcriptions come from the same manuscript. The next test will
check the fixed direction comparison on the separately held,
previously exposed EVA pages covered by the standing grant.
No reading, language or intermediate breakthrough is established.

## Frozen results

**DIRECTION_REMAINS_WITH_TWO_GROUPS**. Equal physical-group bits
per word and paired fixed-fit group ranges. Full cohorts have
5,000/12,676 words and unfamiliar cohorts 1,300/2,557, across
43/45 groups in both cases.

| Comparison | ZL strict | IT strict |
| --- | --- | --- |
| Full directed over reversible two-group | +0.168 [0.138, 0.198], positive | +0.207 [0.180, 0.234], positive |
| Unfamiliar directed over reversible two-group | +0.503 [0.437, 0.565], positive | +0.714 [0.654, 0.778], positive |
| Full directed two-group over CAL_CLOCK | +0.435 [0.335, 0.533], positive | +0.273 [0.185, 0.362], positive |
| Unfamiliar directed two-group over CAL_CLOCK | +0.416 [0.184, 0.647], positive | +0.379 [0.013, 0.696], positive |
| Full reversible two- over one-group | +0.514 [0.416, 0.604], positive | +0.504 [0.394, 0.604], positive |
| Unfamiliar reversible two- over one-group | +0.580 [0.339, 0.816], positive | +0.513 [0.196, 0.838], positive |
| Full cyclic directed over original directed two-group | -0.170 [-0.247, -0.089], negative | -0.160 [-0.209, -0.114], negative |
| Unfamiliar cyclic directed over original directed two-group | -0.612 [-0.788, -0.415], negative | -0.665 [-0.836, -0.493], negative |

The raw directional difference is +.21784/+.25001 bits full
and +.18621/+.30714 unfamiliar. The exact common category
budget strips +.05034/+.04256 full and −.31722/−.40642 unfamiliar
from the raw effects. The original calibration and comparison
effects replay. Every repeat residual exceeds .5 percentage
points. Underprediction for the two new laws is 1.432–1.433
points in ZL and 1.020–1.021 in IT.

The stationary continuation restriction does not cover the
shared start/stop mechanisms or all hidden reversible models.
The shared balancing construction uses windows across the end
of fitting words. Summed across the reused folds, 39,776 of
83,872 ZL and 100,716 of 207,108 IT fit windows cross that edge.
That is 47.4% and 48.6% of the cyclic counts before smoothing.
The exact count, role, prior, stop and smoothing effects are
shared within the pair. They can contribute to why both cyclic
laws fall short of the original directed benchmark. The paired
ranges exclude fitting and selection uncertainty.

## Verification

Independent count loops, stationary pair-flow certificates,
reverse-path probabilities, exhaustive owned surface/width
sums and both full invented phases pass. The maximum native
reversible flow discrepancy is 5.684e-14 before normalization.
The 84 regressions pass. Both phase receipts and result hashes,
every held row, signed direction decomposition and expected
E2132 benchmarks pass. Native phases 26.746 and 26.937 s,
7,109,916 decoded result bytes, maximum score audit difference
1.741e-13. Both exact E008 strict passes are consumed and closed.
No protected, historical result, raw, image or external data used.

[Protocol](../experiments/E2133_REVERSIBLE_TWO_GROUP_MEMORY_PROTOCOL.md) |
Closure
