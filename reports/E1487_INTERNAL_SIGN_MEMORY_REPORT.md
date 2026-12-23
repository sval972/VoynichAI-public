# E1487 — Fixed nonlocal sign reuse worsens complete-word prediction

5 November 2026, cycle 82 block 4. Freeze `89326b2085`.
UNRESOLVED for the full three-way decision, independent AUDIT_PASS.

## Plain-language account

We asked whether a model predicts words better by remembering
signs earlier than the two most recent signs. One rule doubled
the weight of a previously used sign; another halved it. Each
kept the baseline's average next-sign probabilities in its fitting
contexts, and its stopping and initial-sign probabilities stayed
fixed. This controlled a simple change in local sign frequencies.

Twofold reuse made prediction worse in both transcriptions,
including words absent from fitting. Avoidance was closer to
the baseline but did not establish an improvement. No model
met the complete rule for beating both alternatives. Avoidance
reduced excessive sign revisits in generated words, yet it still
missed that rate and the one-sign word-variant rate. Better fit
to one generated observable did not produce a better word forecast.

This constrains this particular nonlocal reuse rule. It does
not exclude all forms of memory, copying, or linguistic structure.
The result is adaptive TRAIN development in related transcription
views. Supplied tail counts, typed signs and words remain
assumptions. No language, physical COPY sign, reading or certified
intermediate breakthrough is established.

Park further strengths/context subsets of this emission-memory
version. At the cycle review, select a bounded physical check
of the observed sign identity in nonlocal repeats, after exact
TRAIN anchor selection and source-history admission. That is a
complementary measurement question, not a prerequisite that
retroactively invalidates these conditional scores.

## Complete frozen score results

Equal-group bits per original literal word, with paired 95%
descriptive resampling ranges. A winner needed to beat both
alternatives with means >.01 and positive lower endpoints in
ALL and NOVEL in both witnesses. No winner met that criterion.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| REUSE−BASE, ALL | −.032560 [−.043161, −.021648] | −.034170 [−.043149, −.024260] |
| AVOID−BASE, ALL | −.004358 [−.015698, +.005586] | −.011418 [−.022309, −.001299] |
| REUSE−AVOID, ALL | −.028203 [−.048634, −.006510] | −.022752 [−.040783, −.003134] |
| REUSE−BASE, NOVEL | −.074827 [−.102983, −.046313] | −.098022 [−.127473, −.066600] |
| AVOID−BASE, NOVEL | −.006103 [−.038744, +.021970] | −.018893 [−.049441, +.010733] |
| REUSE−AVOID, NOVEL | −.068725 [−.123695, −.009565] | −.079129 [−.138245, −.017688] |

Every REUSE−BASE range is negative. Every REUSE−AVOID range
is also negative; its ALL means exceed .01 in loss magnitude.
Those fixed adverse contrasts are useful even though the full
winner remains unresolved. BASE's gain over AVOID is not jointly
established, especially on unfamiliar words. Do not reclassify
the registered three-way result or infer equivalence.

## Generative consequences

Equal-group means over 39 complete cohorts. Pair rates use
1,000 original unordered tail pairs. Revisit density counts a
sign emitted after position three that appeared before the
two most recent signs, per 1,000 actual generated glyphs.
Observed density uses the original glyph count. Lengths are
predicted and the density denominator changes with generation.

| Witness / law | Literal repeats | One-sign variants | Remote revisit density |
| --- | ---: | ---: | ---: |
| ZL observed | 9.276 | 19.655 | 34.633 |
| ZL BASE | 6.417 | 10.417 | 56.098 |
| ZL REUSE | 6.475 | 10.504 | 67.629 |
| ZL AVOID | 6.307 | 10.443 | 46.188 |
| IT observed | 9.843 | 17.847 | 37.422 |
| IT BASE | 6.101 | 11.290 | 54.695 |
| IT REUSE | 6.144 | 11.487 | 67.976 |
| IT AVOID | 6.127 | 11.187 | 43.304 |

All three generators fail the joint criterion. Even AVOID's
revisit envelopes, [38.549, 51.823] ZL and [39.371, 47.220] IT,
remain above observation. Its mean is more than five events
high in each view. Word-variant means remain about 10–11 versus
observed 18–20. No cohort or generated word was replaced.

The row-mean invariant applies to the fitting distribution of
remote sets at each recent context. It does not preserve whole-
word marginals, future context frequencies or generated lengths.
These changes distinguish this study from E1486's word-marginal
comparison. Preserving EOS given a context does not hold every
generated length distribution fixed.

## Support, verification and closure

Both joint gates passed before calibration or scoring either
view. ZL has 7,508 enabled continuing-sign events in 43 groups,
including 432 revisits across 39 groups. IT has 21,536 events
in 45 groups, including 1,594 revisits across 44 groups. There
are 14–24 enabled contexts per ZL fit and 29–42 per IT fit.
Every enabled context has at least twenty fitting exposures,
three groups and two remote sets in both component profiles.
Unsupported contexts fall back prospectively; all 2,257 lines,
17,676 words and 3,857 unfamiliar words remain in the forecasts.

Owned checks verified row means, fixed stopping, complete word
mass plus an explicit geometric tail, the strength-one identity,
opposed controls, prefix-only history, query-label isolation and
the full fit/generation pipeline. Native production took 100.52
seconds and audit 118.96 seconds. The explicit commit/byte
guard preceded both native phases. No freeze deviation occurred.

All 1,184 calibrated bias vectors and their mean certificates
were checked separately at 1e−9. Maximum producer/auditor
difference is 2.52e−11; maximum fitted conditional-mean relative
error is 9.98e−12, satisfying the original 2e−11 requirement.
Every component retains a positive minimum stop probability.
Score decompositions reconcile. All 234 generated cohort hashes
and integer counts agree, and all rates were recomputed using
the correct original-pair or generated-glyph denominator.

Six derived TRAIN passes and ten completed-fold checkpoints
per phase are closed. Original failures, versions, witnesses,
roles and scope limits remain. No old native verifier, protected,
raw, image or external body was opened. No post-hoc strength,
terminal-only subset or context rescue is selected.

[Protocol](../experiments/E1487_INTERNAL_SIGN_MEMORY_PROTOCOL.md) ·
Exposure and closure
