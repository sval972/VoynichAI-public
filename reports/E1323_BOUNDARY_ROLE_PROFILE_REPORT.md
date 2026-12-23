# E1323 — Broad boundary roles recover much of the profile spelling advantage

4 November 2026. Cycle 50 block 3. Freeze `c0fb098503`.
Primary outcome `UNRESOLVED`. Independent `AUDIT_PASS`.

## Plain-language account

We asked whether each class needs its own detailed rules for which signs
follow one another, or whether it can share those rules and favor different
signs at broad positions in the word. We compared three models at the same
given word lengths. One uses a single set of sign weights per class. A
second has separate weights for line starts, immediately after spaces,
after the first sign of a word, and later in words. The third lets each
class have its own detailed context rules.

The broad-position model gained about .038 bits per sign over the single
set of weights in both transcriptions. It recovered around three quarters
of the earlier equal-group gain in ZL and three fifths in IT. The detailed
context model still scored higher on average. The range for that remaining
gain included zero in ZL and was positive in IT. Neither a consistent
remaining advantage nor practical equivalence met the preset two-witness
rule.

This makes broad position a credible partial explanation of the profile
difference. The score decomposition describes these predictive models.
It gives no causal percentages for how the manuscript was written. Both
transcriptions come from the same manuscript, and the profile classes
were originally informed by annotations. No intermediate breakthrough,
reading, or historical explanation is established.

The next comparison should freeze these role weights and see how much they
recover on the previously evaluated validation leaves where the earlier
spelling advantage held, within the existing standing authorization.

## Frozen results

All scores below are bits per observed tail glyph with exact tail word
lengths supplied. Means weight each physical group equally.

| Contrast | ZL mean and 95% group-resampling range | IT mean and 95% group-resampling range | Pooled ZL / IT |
| --- | ---: | ---: | ---: |
| Full context over broad roles | .012954 [−.003238, .031153] | .024802 [.014776, .035423] | .002601 / .005870 |
| Broad roles over constant weights | .037907 [.023015, .054378] | .037401 [.024308, .050867] | .012466 / .012058 |
| Full context over constant weights | .050862 [.027719, .075396] | .062203 [.041848, .083516] | .015067 / .017928 |

The original joint and conditional means matched E1321. Full minus
broad-role means in the joint score were .010745 and .024848, with
length-only means −.002210 and .000046. Nineteen ZL groups and thirteen
IT groups favored broad roles over full context. Ten ZL and twelve IT
groups favored constant weights over broad roles. All groups remain in
the analysis. Support was 682/1,575 lines, 43/45 groups and
25,823/63,791 tail glyphs in ZL/IT.

## Verification and closure

The audit independently rebuilt probability rows and checked the
first-order fit margins for all 80 role vectors using saved exact
weights. Independent spelling, word-count absorption, length recursion
and class integration agreed on the group scores. All paired bootstrap
indices agree across models. Twenty-five source-free tests passed before
the run. The producer took 86.09 seconds and the auditor 58.12 seconds.
The two compressed aggregates occupy 1,780,912 bytes.

All six declared derived TRAIN passes are closed. The only new fitted
quantities are the role weights. The source frames contain complete
lines, while prediction uses just their counts, noninitial spellings
and derived tail lengths. The first word is fully integrated. No
spellings, individual length vectors or per-line predictions are saved.
The study used no raw or protected material and opened no earlier scopes.

Latest account measurement is 47% used and 53% remaining weekly.
The secondary limit was unavailable.
