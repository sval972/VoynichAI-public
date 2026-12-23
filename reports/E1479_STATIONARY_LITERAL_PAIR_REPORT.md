# E1479 — A sparse copying pair misses unfamiliar words and variants

4 November 2026, cycle 81 block 1. Freeze `0f61e1f85d`.
UNRESOLVED, independent AUDIT_PASS. Both joint criteria failed.

## Plain-language account

We asked whether a line can be explained by copying or editing
at most one pair of words while leaving every word's individual
probability unchanged. The comparison included independent words,
one possible literal copy, and one possible copy or substitution.
The substitution rule accepted replacements in a way that preserved
the same spelling probabilities. All laws predicted complete words,
including spellings absent from their fitting leaves.

Sparse editing improved average prediction over independent words.
Most of that gain was also available from copying an identical
word. Editing added about .0033 bits per word in ZL and .0024 in
IT, below the preset .01 margin. Its improvement on unfamiliar
spellings was inconsistent. Generated lines still had roughly half
the observed rate of single-sign variants. The full registered
predictive and generation test therefore failed.

This limits a specific stationary substitution process, its fitted
pairing rates and the fixed spelling baseline. It also demonstrates
why an overall prediction gain can coexist with failed manuscript
constraints. The result leaves other dependencies and the origin
of the observed word families open. It supplies no reading or
language and meets no intermediate-breakthrough standard.

## Predictive evidence

Equal-group bits per complete tail word with paired 95% descriptive
group resampling ranges. Each estimate uses the original 2,000
fixed draws. The target is the tail observation and its original
word count is supplied.
The actual first spelling is hidden and has no causal effect in
these tail-only laws.

| Stratum and contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| ALL, editing minus independent | +.026624 [+.006020, +.051325] | +.018455 [+.007769, +.029771] |
| ALL, editing minus literal copying | +.003297 [+.000693, +.006925] | +.002363 [+.000860, +.004521] |
| ALL, literal copying minus independent | +.023327 [+.003149, +.047615] | +.016092 [+.005230, +.027082] |
| NOVEL, editing minus independent | +.004810 [−.016068, +.028936] | −.006678 [−.023891, +.015280] |
| NOVEL, editing minus literal copying | +.005365 [−.000228, +.012911] | −.000763 [−.002243, +.001133] |
| NOVEL, literal copying minus independent | −.000555 [−.020301, +.023328] | −.005915 [−.022620, +.015693] |

The population retains 682/1,575 lines, 5,000/12,676 tail words,
and 1,300/2,557 unfamiliar words across 43/45 groups. Both support
gates pass. No stratum or weighting replaces the joint endpoint.
All fitted EDIT laws put zero weight on the separate literal-copy
component. Their Metropolis pair weights range .0779–.1032 in ZL
and .1077–.1153 in IT. That kernel also retains words after rejected
proposals, so its positive weight includes exact repeats.

## Generated manuscript constraints

Equal-group pair rates per 1,000 original tail pairs. Means across
39 cohorts per law, with complete cohort counts and hashes retained.

| Witness and law | Literal repeats | One-sign substitutions |
| --- | ---: | ---: |
| ZL observed | 9.275905 | 19.655157 |
| ZL independent | 5.110582 | 9.440273 |
| ZL literal copying | 12.446994 | 9.352773 |
| ZL editing | 13.075022 | 9.669093 |
| IT observed | 9.842565 | 17.847283 |
| IT independent | 5.088534 | 9.848167 |
| IT literal copying | 11.392483 | 9.749107 |
| IT editing | 11.788600 | 9.971123 |

EDIT substitution envelopes were [7.041941,14.278573] in ZL
and [7.863302,11.841216] in IT. Both fall below the observed
rates. ZL EDIT also exceeds the two-event tolerance for repeats.
All three laws miss their joint generation checks. These finite
conditional cohorts preserve supplied counts and their fitted
word marginals. They do not supply a count or first-word model.

## Verification and limitations

The audit recomputed full replacement-word probabilities, fitting
counts by held-fold subtraction, concave optimum certificates,
incremental scores and separate group draws. All original line
identities, novelty flags and 234 cohort hashes agreed. Producer
took 20.88 seconds and auditor 28.04 seconds. Four new TRAIN
passes are closed. Ten completed-fold progress entries per phase
and the full final outputs remain available.

Before registration, an owned fixture caught an interface mismatch
between the two existing spelling implementations. Its original
code and failure record remain. A post-execution closure check
initially counted blank progress lines. It was corrected to count
the ten nonempty JSON records and retained its failed check. Both
native phases completed once and their original files remain.

The transcriptions overlap, TRAIN is extensively reused, and the
baseline pools spelling profiles. Different registers could create
co-occurrence without a copying event. The result concerns this
frozen law, with no family-wide copying rejection or semantic claim.

## Next decision

Close the uniform stationary-pair version. A justified next
comparison can ask whether a persistent spelling profile explains
the co-occurrence better than a sparse copying pair at exactly
matched individual-word marginals. E1142 established a group-profile
prediction gain and E1143 retained generator failures. They used
full-line laws and different recurrence targets. The new candidate
would compare a profile shared within a tail with a sparse pair,
both having the same mixture of two stopped-word marginals, while
hiding the query profile. Review the derived metadata scope and
earlier profile closures before registering. No original metadata
or old fitted source is reopened by this report.

[Protocol](../experiments/E1479_STATIONARY_LITERAL_PAIR_PROTOCOL.md) · Closure
