# E1706 — The joint i signature is absent from the fixed known-writing controls

## In plain language

We looked for two features together in known writing. The first
is the unusually sharp stop after two copies of a letter. The
second is frequent conflict between different lengths of that run
when the rest of the word has the same spelling. We checked every
letter with enough data in both historical readings and in the
previously selected fitting books. Renaming letters one to one
would leave both measurements unchanged.

No supported control letter reached either of the two thresholds.
The historical editions came closer on the sharp stop. The modern
fitting texts are related editorial editions, and their comparison
windows are artificial. The result limits a simple relabeling of
these particular controls. It provides no identification of a
Voynich language or alphabet. Next test whether the manuscript's
line-end role predicts length changes at fixed spelling.

## Frozen evidence

NO_CONTROL_JOINT_SIGNATURE, exact byte-identical audit.
D is the equal-group first-two-moment discrepancy and the floor
is the pooled exact exception fraction among repeated scaffold
cells. Thresholds D >= .40 and floor >= .15. Each maximum in the
table can come from a different codepoint. All symbols and
unsupported rows remain in the full results.

| Control view and window size | Supported / observed | Maximum D | Maximum floor |
| --- | ---: | ---: | ---: |
| dipl | 24 / 67 | 0.146484 | 0.006409 |
| facs | 23 / 66 | 0.154203 | 0.012859 |
| AR_LETTERS / 125 | 16 / 35 | 0.002445 | 0.000000 |
| AR_LETTERS / 250 | 18 / 35 | 0.002734 | 0.000627 |
| EN_ABJAD / 125 | 5 / 21 | 0.014398 | 0.006897 |
| EN_ABJAD / 250 | 9 / 21 | 0.008403 | 0.021978 |
| EN_LETTERS / 125 | 16 / 26 | 0.006731 | 0.011677 |
| EN_LETTERS / 250 | 17 / 26 | 0.005541 | 0.009928 |
| HE_FINAL / 125 | 15 / 22 | 0.000245 | 0.001362 |
| HE_FINAL / 250 | 16 / 22 | 0.000657 | 0.001161 |
| HE_FOLDED / 125 | 15 / 22 | 0.000257 | 0.001362 |
| HE_FOLDED / 250 | 16 / 22 | 0.000657 | 0.001161 |
| LA_ABJAD / 125 | 7 / 18 | 0.007381 | 0.009780 |
| LA_ABJAD / 250 | 10 / 18 | 0.008051 | 0.014311 |
| LA_EXPANDED / 125 | 15 / 23 | 0.015360 | 0.000857 |
| LA_EXPANDED / 250 | 18 / 23 | 0.015262 | 0.000649 |
| LA_LITERAL / 125 | 15 / 25 | 0.015360 | 0.000857 |
| LA_LITERAL / 250 | 18 / 25 | 0.015262 | 0.000649 |

The largest supported D is .154203 for literal lowercase l in the
historical abbreviated reading. The largest supported floor is
.021978 in EN_ABJAD at 250 tokens, also for lowercase l. Neither
single threshold is approached in this fixed panel, so requiring
the conjunction adds no separation within these particular inputs.
This test uses exact editorial or verse endpoints and only
E055's selected fitting tokens. It preserves the correlation
of the two historical readings and alternative views. Physical
page structure, orthographic transformations beyond the declared
views, different written languages and unsupported symbols remain
open. No certified intermediate breakthrough.

Eighteen exact derived control passes closed. Phases took about
13 seconds, below 323 MB. No manuscript data, reserved books,
raw editions, images, outside access or retry.
[Protocol](../experiments/E1706_JOINT_RUN_SIGNATURE_CONTROLS_PROTOCOL.md)
and closure.
