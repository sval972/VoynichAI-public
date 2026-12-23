# E1721 — Restricting the y-to-q cue to exact pairs leaves the boundary gap

## In plain language

We tested whether a preceding y helps mainly by choosing between
two forms of the same remaining spelling. One model leaves the
total chance of each such pair fixed and uses y to choose whether
it starts with q. The broader model can also shift probability
across different spellings. Both use the same odds ratio and
complete-word fitting procedure.

The broader model forecast slightly better in both transcriptions.
Its lead missed the preset margin. The pair model did not close
the gap between generated and observed q patterns. Only about
half the target words could use the pair rule. Adding or removing
q usually changed familiarity among the remaining cases, and the
test deliberately left those cases alone. These results leave
other same-remainder rules open. They give no evidence of a
historical prefix or word meaning.

Park further q odds variants. The next test asks whether the
earlier advantage of the internal-i model is simply due to
predicting total word length or whether it also predicts the
spelling better among words of that exact length.

## Frozen evidence

`UNRESOLVED`. Equal-group bits per eligible word and fixed-fit
paired ranges follow. Both transcriptions pass the cohort floors.

| View | All / pair-eligible targets | GLOBAL − BASE | PAIR − BASE | GLOBAL − PAIR |
| --- | ---: | ---: | ---: | ---: |
| ZL | 4,318 / 2,392 | +.018502 [.008747, .028738] | +.011104 [.005145, .017129] | +.007398 [.000349, .014501] |
| IT | 11,101 / 5,717 | +.017937 [.011104, .025262] | +.008274 [.003582, .013035] | +.009663 [.005535, .014253] |

GLOBAL − PAIR misses .01 in both primary panels. Within the
pair-eligible cohort alone the differences are +.007617
[−.003018, .018222] and +.015553 [.007396, .023979]. Mixed
familiarity accounts for 1,926 ZL and 5,382 IT exclusions.
Two IT cases change run class after that exclusion. The 682
and 1,575 SECOND words have no preceding cue by design.

| View | Observed matched excess | GLOBAL median | PAIR median | Closer draws GLOBAL / PAIR |
| --- | ---: | ---: | ---: | ---: |
| ZL | .004148 | .001148 | .000837 | 27 / 12 |
| IT | .005390 | .001809 | .001843 | 20 / 19 |

All three boundary criteria miss in both views for both cue laws.
Width also misses in both. No relative matched-excess gain
passes jointly and no law passes the complete panel. Correlated
transcriptions and adaptive TRAIN limit the comparison. No
certified intermediate breakthrough.

## Verification and closure

`AUDIT_PASS`, maximum absolute difference 2.132e−14. The
analytical pair normalizer agrees with a bisection audit. Full
score ledgers and generated-history hashes agree within their
registered criteria. The two phases took 40.5 and 43.0 seconds
and stayed below 156 MB. Two exact derived TRAIN passes closed.
[Protocol](../experiments/E1721_PAIR_LOCAL_BOUNDARY_PROTOCOL.md)
and closure.
