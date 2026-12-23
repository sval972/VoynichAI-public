# E1249 — A following-only rule loses, but flank asymmetry remains unresolved

4 November 2026. Cycle 35 block 5. Freeze `b3c73f03f4`.
Outcome `UNRESOLVED`, independent `AUDIT_PASS`.

## Plain-language account

The earlier test found that q appears unusually often just after a
y-ending word, even when each line's q count and the counts for matching
spellings stay fixed. This test asked whether the preceding word predicts
the q better than the following word, and whether a rule that gives both
neighbors the same influence can explain the result.

The preceding-only rule fit both transcriptions better than the
following-only rule. The comparison with the equal-influence rule was
mixed. IT favored the preceding-only rule and cleared the statistical
threshold. ZL favored the equal-influence rule and fell short of that
threshold. The result therefore leaves a shared neighborhood effect open.
It adds no claim about the order in which the scribe wrote the text.

The next question is whether local q assignment also accounts for the
behavior of repeated spellings. That would distinguish another
prediction of the decoration rule from copying a complete spelling.

## Frozen results

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Components where the directional score varies | 17 | 21 |
| Physical groups with variable components | 10 | 14 |
| Components above the bound | 1 | 8 |
| q after y minus q before a y-ending word | 9 | 22 |
| Expected difference under equal flank influence | 4.081 | 11.609 |
| Holm-adjusted upper tail | .30727 | .014326 |
| Holm-adjusted lower tail | 1 | 1 |
| Preceding-only log₂ likelihood ratio vs flat | +4.846 | +8.679 |
| Following-only log₂ likelihood ratio vs flat | −.365 | −1.636 |
| Equal influence log₂ likelihood ratio vs flat | +5.576 | +7.618 |

Both views met the minimum of twelve variable components and six groups.
The directional count compares q-marked slots in the scored components.
The equal-influence reference can expect more preceding than following
matches because the available slots and the fixed margins differ across
the two orientations. Its actual weighted expectation is used in the test.
All q margins were retained, including terminal slots. Terminals supplied
zero flank contributions because no following word is present.

The producer enumerated by line, and the auditor enumerated by spelling
cell. Their sealed outputs are byte-identical per view. Four new TRAIN
output-ledger passes were consumed and closed. The original E1165 and E1244
scopes remain closed. Both transcriptions cover overlapping material, and
the findings are limited to the admitted TRAIN components and fixed odds
rules. No intermediate breakthrough is certified.
