# E2119 — Sign pairs add to the strong individual edge cues

## In plain language

We gave the predictor two neighboring Voynich words
with their space removed, plus the two word lengths
in no particular order. The lengths allowed exactly
two choices for where to place the space. The model
could use how often the preceding sign ends a word,
how often the next sign starts a word, and how
common those same signs are together inside a word.

The separate signs explain most of the score.
Details of how the two signs combine add a small
gain in both transcriptions. The pair cue alone
performed worse than guessing even though its
ranking accuracy exceeded half. It was overconfident
on enough mistakes to lose on probability score.
The added benefit is unresolved on nonoverlapping
word pairs. Both word lengths were supplied, and
the written divisions are transcription annotations.
This evidence limits what a spelling model needs
to explain under those conditions. It supplies
no meaning. The next study tests this specific
score advantage on the already-used pages covered by
standing authorization. A separate TRAIN question
about documented sign groups is fixed before reuse.

## Frozen results

**WITHIN_WORD_PAIR_INCREMENT.** The same 2,278
ZL and 6,219 IT assignments in 42 and 45 physical
groups reproduce the E2116 first-order score and
accuracy. FULL picks the recorded cut 98.94% and
98.06% of the time by equal-group accuracy. EDGES
reaches 97.16% and 96.96%. STOP alone reaches 97.41%
and 96.98%. Rankings and log scores are distinct.

| Contrast in bits per assignment | ZL [paired range] | IT [paired range] |
| --- | --- | --- |
| STOP_OVER_FAIR | 0.90417 [0.86931, 0.93470] POSITIVE | 0.88529 [0.85084, 0.91496] POSITIVE |
| ONSET_OVER_FAIR | 0.57406 [0.49566, 0.64695] POSITIVE | 0.50377 [0.41638, 0.57371] POSITIVE |
| PAIR_OVER_FAIR | -0.14078 [-0.23702, -0.03442] NEGATIVE | -0.13363 [-0.26156, -0.03746] NEGATIVE |
| EDGES_OVER_FAIR | 0.91414 [0.87686, 0.94576] POSITIVE | 0.88901 [0.85782, 0.91715] POSITIVE |
| EDGES_OVER_STOP | 0.00997 [-0.00991, 0.03032] OPEN | 0.00372 [-0.01251, 0.02018] OPEN |
| EDGES_OVER_ONSET | 0.34008 [0.25714, 0.43054] POSITIVE | 0.38524 [0.31776, 0.46611] POSITIVE |
| FULL_OVER_EDGES | 0.03827 [0.01630, 0.06524] POSITIVE | 0.02698 [0.00832, 0.04640] POSITIVE |
| FULL_OVER_FAIR | 0.95241 [0.93052, 0.97120] POSITIVE | 0.91599 [0.88128, 0.94463] POSITIVE |
| FULL_OVER_PAIR | 1.09319 [0.99132, 1.19792] POSITIVE | 1.04961 [0.93984, 1.17949] POSITIVE |

All group deletion points for FULL_OVER_EDGES are
above .02, [.03033, .04209] in ZL and [.02213,
.03302] in IT. The paired fixed-fit ranges stay
positive. These ranges omit earlier adaptive study
selection and fit uncertainty. The PAIR factor
depends on the chosen pooled continued-sign law.
The common direction across correlated transcriptions
is a manuscript constraint conditional on this
comparison. It does not establish a writing process.

| Companion | ZL pairs/groups, FULL over EDGES | IT pairs/groups, FULL over EDGES |
| --- | --- | --- |
| SAME_LEFT | 33/17, UNASSESSABLE | 79/25, UNASSESSABLE |
| SAME_RIGHT | 74/20, UNASSESSABLE | 243/35, 0.10286 [0.00184, 0.26323] POSITIVE |
| STOCK_MATCHED | 419/38, 0.06783 [-0.00556, 0.16234] OPEN | 1138/43, 0.09108 [0.01952, 0.19041] POSITIVE |
| DISJOINT | 1271/42, 0.02249 [0.00133, 0.04337] OPEN | 3405/45, 0.02518 [0.00623, 0.04607] OPEN |

STOP or ONSET cancels exactly in its same-side
companion. All three unsupported same-side results
remain unassessable. No companion qualifies or
rescues a primary. With only two possible cuts,
the score reports evidence for the observed length
order. Identifying unconstrained divisions is a
different problem.

## Verification and closure

The auditor independently tallies pooled continuation
counts and uses whole-word stopped probabilities.
The direct seam and factored calculations agree
with these products at each cut. Verified exact
word and pair counts, split rotations, paired
ranges, all-deletion extrema and original full-law
scores. Both invented executions and 84 regressions
pass. Both strict E008 passes close. Producer 5.859
s, auditor 6.275 s, 131,941 encoded bytes and
maximum audit difference 1.421e−14. No source
retries or protected use. No certified intermediate
breakthrough or established reading.

[Protocol](../experiments/E2119_CUT_EDGE_PAIR_FACTORS_PROTOCOL.md) |
Closure
