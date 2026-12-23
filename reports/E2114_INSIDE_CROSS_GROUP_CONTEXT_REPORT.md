# E2114 — Longer literal choice helps inside possible groups, with the split unresolved

## In plain language

We asked which parts of a word benefit from looking
back two signs. The models knew exactly which signs
were in the word's middle and which signs were at
both edges. One model used the longer history only
inside possible documented groups. Another used it
only across possible group boundaries. These groups
were inferred from the candidates using other training
pages. The actual word's group labels were withheld.

On unfamiliar spellings, allowing longer history inside
groups helped in both transcriptions. Allowing it
across boundaries helped in IT and was uncertain in ZL.
When both effects were present, adding the inside part
clearly helped in ZL and adding the crossing part
clearly helped in IT. We still cannot assign the gain
to the same region in both readings. The next study
will test a different boundary, the recorded space
between words, where the two initial signs can be
forecast with or without carrying context across it.

## Frozen decisions

**OPEN_OR_MIXED.** The unfamiliar total gate passes in
both views. Co-primary ADD_INSIDE meets the rule
only in ZL, and ADD_CROSS only in IT. Each other view
remains open. INSIDE_OVER_BASE is positive in both
unfamiliar views and in the active unfamiliar companion,
where the finite candidate sets allow it to differ from
BASE. This supports a predictive effect for the selected
inside-only alternative. It does not establish that the
crossing contribution is absent or that the groups are
physically correct.

| Roster | Longer-choice contrast | ZL [paired range] | IT [paired range] |
| --- | --- | ---: | ---: |
| UNFAMILIAR | ADD_CROSS | 0.03157 [-0.06576, 0.12106] OPEN | 0.15858 [0.06431, 0.25081] POSITIVE |
| UNFAMILIAR | ADD_INSIDE | 0.07413 [0.03738, 0.11717] POSITIVE | 0.03254 [-0.00909, 0.07335] OPEN |
| UNFAMILIAR | BOTH_OVER_BASE | 0.13119 [0.01497, 0.22731] POSITIVE | 0.28722 [0.17051, 0.41562] POSITIVE |
| UNFAMILIAR | CROSS_OVER_BASE | 0.05707 [-0.04932, 0.15615] OPEN | 0.25468 [0.15572, 0.35354] POSITIVE |
| UNFAMILIAR | INSIDE_OVER_BASE | 0.09963 [0.05712, 0.14694] POSITIVE | 0.12864 [0.07927, 0.18301] POSITIVE |
| ACTIVE_UNFAMILIAR | ADD_CROSS | 0.08608 [-0.06470, 0.23449] OPEN | 0.23638 [-0.08779, 0.51955] OPEN |
| ACTIVE_UNFAMILIAR | ADD_INSIDE | 0.19233 [0.10472, 0.29230] POSITIVE | 0.06901 [-0.10339, 0.20622] OPEN |
| ACTIVE_UNFAMILIAR | BOTH_OVER_BASE | 0.36247 [0.15662, 0.59507] POSITIVE | 0.58911 [0.17914, 0.95671] POSITIVE |
| ACTIVE_UNFAMILIAR | CROSS_OVER_BASE | 0.17015 [-0.00648, 0.34910] OPEN | 0.52009 [0.27770, 0.78939] POSITIVE |
| ACTIVE_UNFAMILIAR | INSIDE_OVER_BASE | 0.27639 [0.16868, 0.39602] POSITIVE | 0.35272 [0.22311, 0.49034] POSITIVE |

Full roster levels and typed-point estimates agree
with E2109. Full cohort sizes 947/2,126 across 42/45
physical groups. Unfamiliar 791/1,642 in 41/45.
Active unfamiliar 265/566 in 36/42. Familiar sizes
156/484 and no-free-i/e 343/897, both with support.
The full added-inside and added-crossing contrasts
remain open in both, while the inside-only increment
over BASE is positive in both. The no-free-i/e inside-only
gain also passes in both. The short, exact invariant,
singleton and 7/8 censors remain unchanged.

Every fitted law shares the longer continuation chance,
the position table, the exact two typed ends and inventory,
and the same fitting-stock status. The two partial laws
use a single fitted GROUP1 posterior over compatible paths.
Each partial's probability is averaged across the same
paths and normalized over the same typed spacings and
candidate class. The all-short and all-long endpoint
forecasts are independent of the possible-path averaging.
The co-primaries are incremental comparisons of
normalized laws, so their gains are not parts that
can simply be added to estimate one share of the total.

This is a model intervention on previously used TRAIN
with related transcriptions. It leaves the physical sign
inventory, language and meaning open and gives no
certified intermediate breakthrough.

## Verification and closure

The initial source-free run missed a module qualifier
for counting permutations. Its failure and partials
remain preserved. The first successful invented schema
used no three-sign groups. The final qualification adds
three-sign variants and exercises 2,054/5,154 active
invented cases. Exhaustive owned normalization, exact
endpoint, compatible paths and 84 regressions pass.

Native scan and hashes conserve all line-policy fields
and folds. Producer and auditor 22.847/26.790 s,
102,690 encoded bytes, maximum score delta 8.527e−14.
Both exact strict derived E008 scope passes close.
No raw, image, rule body, historical, outside or protected
access. No native repair.

[Protocol](../experiments/E2114_INSIDE_CROSS_GROUP_CONTEXT_PROTOCOL.md) |
Closure |
[Prior grouped comparison](E2113_GROUPED_LITERAL_INVENTORY_REPORT.md)
