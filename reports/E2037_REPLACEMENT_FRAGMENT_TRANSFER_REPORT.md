# E2037 — Raw replacement-fragment counts hurt longer-word forecasts

## In plain language

Given a short word and the fact that a longer word differs by a
single local replacement, we asked which longer spelling is most
likely. Two models learned commonly used fragments in other
manuscript groups. One also tracked which shorter fragment they
replaced. The models had to learn from different short words.
Both forecasts became worse than the spelling baseline, which
already uses information from other lines. Next compare observed
fragment counts with how often those fragments could occur under
that baseline before using them to adjust scores.

## Evidence

All four frames reproduce the original E2029 opportunity and
replacement-only counts. The support gates pass in every
panel. Most actual events offer several longer alternatives and
lead to different forecasts under the two rule models.

| Witness and units | Events with multiple candidates / groups | OUTPUT minus BASE | PAIR minus BASE | PAIR minus OUTPUT |
|---|---:|---:|---:|---:|
| ZL typed | 680 / 26 | −.562 [−.972,−.177] | −.825 [−1.417,−.349] | −.264 [−.575,+.055] |
| ZL canonical | 1,037 / 26 | −.393 [−.714,−.114] | −.840 [−1.290,−.441] | −.447 [−.671,−.216] |
| IT typed | 4,677 / 40 | −.434 [−.662,−.237] | −.517 [−.679,−.364] | −.083 [−.234,+.081] |
| IT canonical | 6,677 / 41 | −.376 [−.591,−.156] | −.698 [−.975,−.400] | −.323 [−.442,−.206] |

Scores are equal-group bits per observable longer-word choice.
Both fragment forecasts have negative gains versus BASE in the
full sample, every deletion and each resampled range. OUTPUT
beats PAIR in both canonical panels; both typed comparisons
remain open. No edited law won, so the frozen outcome is **OPEN**.
The supported directional losses give more information than that
joint label.

The experiment gives each law the shorter spelling, the existence
of the relation, both target widths, actual line roles and the
known vocabulary. Every legal site remains in the model. The
failed raw-count tilts can give extra weight to fragments already
common under the baseline. This explanation is a testable concern
about the estimator. The result leaves a preferential replacement
relation relative to baseline opportunities unmeasured. It does
not determine an inscription order, a writing mechanism or a
reading.

## Verification and scope

The two exact archives agree at
`bd43405426d8543b7d79b9f96f25c4e284d639985a80e2c0dfa3e3291093985e`, freeze
`12d069fdd34c2d4c44656b4ec1e899ab9c944621`. The output-only
verification reconstructs the eligible choices, groups, fold
isolation, all stored probabilities' score contributions, the
four original counts and every frozen interval and deletion.
Producer and auditor took 97.69 and 323.87 s, with peak working
sets below 129 MiB. Two strict TRAIN passes consumed and closed.
The native launch used the actual invented completion receipt
schema and refused a wrong scope. No protected input or result use.

[Protocol](../experiments/E2037_REPLACEMENT_FRAGMENT_TRANSFER_PROTOCOL.md) |
Closure
