# Cycle 32 — Can the local spelling law recover repeat counts from unspaced text?

E1206 found 49 ZL and 110 IT adjacent tail-word repeats, against
about 19 and 42 expected under the position-aware law. Providing the
actual number of words left the deficit nearly intact. E1209 found
that providing the actual line inventory accounted for much of the
pooled deficit at two lags. E1210 tested a persistent shared-word
mixture and missed the joint full-tail score margin. E1211 found that
the same mixture substantially reduced repeat deficits on known
prefixes, but the residuals did not meet the equivalence criterion.
None of these comparisons asked whether the unchanged local law can
recover the repeat count from the letters of a line alone.

| Candidate | Competing predictions | Decision |
| --- | --- | --- |
| Repeat calibration from fully unspaced lines | If the unspaced sequence and a local spelling law together identify the repeat statistic, the sum of its conditional repeat expectations should be close to the recorded count. If the law also misallocates likely cuts at repeated spellings, a material repeat deficit persists even with the whole glyph string available. | Select. This compares the earlier failure to generate enough repeats with a distinct failure to recognize them under hidden cuts. |
| Exact full-mask recovery with first word hidden | Models that concentrate on the recorded full mask should recover it more often. A probability gain spread across plausible alternatives may leave the joint recovery rate unresolved. | Defer. E1227 already identified this practical distinction on the supplied-opening task. A repeat-specific test addresses a documented production deficit. |
| Retest START versus END in a complete-word model | A length-aware model can charge for lengths and still favor END, or conditioning can account for its advantage. | Park the exact E1214 comparison. Its prior scope remains closed, and E1216/E1217 show that causal local stopping can produce a related edge signature. |

Use the fixed E1228 opening, tail spelling laws and leaf count law.
All available glyphs are observed, all word cuts and counts are
hidden, and no parameters are fitted. Count only equal neighboring
tail words, excluding the candidate first word as in E1206. Score
each repeat pair at its two candidate cuts and one internal cut,
weighted by all compatible prefix and suffix paths. Add these
posterior contributions, preserving overlaps and multiple repeats
per line. Independently enumerate small cases including a repeat
that overlaps another repeat and a repeated string whose first
word is outside the target. Carry the original physical folds and
same separately transcribed witnesses. Obtain observed targets only
for scoring and check their totals against E1206.

For a new registration, predeclare the scale of a material residual
and an equivalence margin, separately from a simple failure to
resolve the comparison. Reuse only exact derived TRAIN frames and
sealed numeric model inputs after reconciling source history and
closed scopes. The E1228 coefficients and leaf evidence can qualify
the unrestricted calculation. A normalized posterior conditional on
letters is an inference check. Even calibrated repeat counts would
leave the unconditional production deficit in force, and any
residual would not identify a copying mechanism or establish
meaning. This decision packet opens no payload.
