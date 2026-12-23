# E2120 — The two-sign cut gain travels to exposed pages

## In plain language

We compared the same two candidate spaces in two
ways. One predictor uses the sign before and the
sign after a candidate space separately. The other
also uses how the two signs occur together inside
words. Both were fitted on training pages and frozen
before using the exact reused-page set. Each
prediction had the full unspaced sign string and
the two word lengths in unknown order.

The pairing information improved the predictions
in both transcriptions. It also helped on pairs
that did not overlap and when the possible cuts
had the same number of complete words the predictor
had seen during fitting. The simple edge cues still
explain most of the result. We used previously
studied pages, and the transcriptions are related.
The finding moves one boundary prediction to other
pages without changing the predictor. It supplies
no established interpretation of the script.
The independently chosen next study asks whether
the pairing effect survives when both candidate
cuts preserve the minimum number of sign fragments.

## Frozen results

**REUSED_WITHIN_WORD_PAIR_INCREMENT.** Both complete
TRAIN fits were sealed before the two respective
E1111 intakes in each phase. Eligible ZL lines
cover 32 of the 34 allowed sides and IT covers 33.
All 17 groups contribute in both views. The 307 and
702 lines include 2,022 and 5,130 noninitial words.
They yield 857 and 2,353 eligible cuts, respectively.
No f57 or scope expansion.

| Equal-group bits per binary assignment | ZL [paired range] | IT [paired range] |
| --- | --- | --- |
| FULL_OVER_EDGES | 0.05530 [0.02000, 0.09791] POSITIVE | 0.03828 [0.02013, 0.05882] POSITIVE |
| FULL_OVER_FAIR | 0.94957 [0.90394, 0.98440] POSITIVE | 0.94834 [0.91899, 0.97286] POSITIVE |
| EDGES_OVER_FAIR | 0.89427 [0.81123, 0.96579] POSITIVE | 0.91006 [0.87925, 0.94160] POSITIVE |
| STOP_OVER_FAIR | 0.89186 [0.80221, 0.95735] POSITIVE | 0.91902 [0.89328, 0.94358] POSITIVE |
| EDGES_OVER_STOP | 0.00242 [-0.03924, 0.04097] OPEN | -0.00896 [-0.02093, 0.00345] OPEN |
| PAIR_OVER_FAIR | -0.27269 [-0.54765, -0.05285] NEGATIVE | -0.18727 [-0.32710, -0.06919] NEGATIVE |

All deletion points for FULL over EDGES are above
.02 in both views, [.04148, .05951] and [.03406,
.04159]. EDGES chooses the recorded location at
94.92% and 97.16% equal-group accuracy. FULL
reaches 98.71% in both. The association term
alone loses to fair on log score.

| Companion | ZL pairs/groups, FULL over EDGES | IT pairs/groups, FULL over EDGES |
| --- | --- | --- |
| SAME_LEFT | 14/9, UNASSESSABLE | 43/12, UNASSESSABLE |
| SAME_RIGHT | 27/9, UNASSESSABLE | 89/14, UNASSESSABLE |
| STOCK_MATCHED | 158/16, 0.14012 [0.03577, 0.28214] POSITIVE | 426/17, 0.09743 [0.02894, 0.17459] POSITIVE |
| DISJOINT | 480/17, 0.05542 [0.01004, 0.12019] POSITIVE | 1289/17, 0.04193 [0.01189, 0.07177] POSITIVE |

The disjoint gain is supported here. Its counterpart
remains OPEN in E2119. Same-left and same-right
support is inadequate. Group ranges and deletion
bounds hold trained weights fixed, omit earlier
selection effects and give no independent confirmation.
The recorded divisions and supplied lengths bound the
question. No certified intermediate breakthrough.

## Verification and closure

The auditor reproduced both fitted tables exactly.
Independent complete-word scores agreed with the
factored cut probabilities to 1.421e−14 or better.
Manifest, source order, phase checksums, fit sealing,
eligible group projection and score accounting pass.
Producer and auditor took 3.746 and 4.009 seconds.
The primary output is 266,934 encoded bytes. The two
earlier invented errors are preserved. Both final
invented routes and 84 regressions pass.

Close two strict E008 and four E1111 reused phases
with no native retries. Role VAL_EXPOSED_NEVER_TRAIN_DESIGN.
The separate strict successor was selected before
either reuse. FINAL and provider TEST stayed closed.

[Protocol](../experiments/E2120_REUSED_CUT_ATTRIBUTION_PROTOCOL.md) |
Closure |
[Preselected strict successor](../experiments/20261117_POST_E2120_PRESELECTED_TRAIN.md)
