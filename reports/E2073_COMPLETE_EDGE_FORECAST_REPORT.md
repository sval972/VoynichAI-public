# E2073 — Wider reach did not improve full-word prediction

## In plain language

Beginning edits reached more distinct page spellings in
E2072. We tested whether using such edits also helps
predict an unfamiliar word before seeing it. The two
rules could change the beginning or end of previously
observed noninitial words. Each spent the same share of
the existing model's probability on its proposed new
spellings. The score charged for the entire word,
including its length and whether it had appeared before.

Beginning changes reached more of the unfamiliar
spellings actually recorded. Both edit rules still made
prediction worse in both transcriptions. Most unfamiliar
spellings were outside both candidate sets, and the
probability shifted away from them cost more than the
successes gained. This leaves open why forms related by
beginning changes occur on the same page. The next
decision is whether ordered placement can distinguish
local reuse from rules that operate across an entire page.

## Frozen evidence

Scores are paired gains in bits per complete held word.
Each physical group has equal weight. Ranges are paired
2,000-resample group intervals.

| Witness | Strict novel / active | Beginning − base | Ending − base | Beginning − ending |
| --- | ---: | ---: | ---: | ---: |
| ZL | 1,276 / 1,243 | −.06780 [−.10397, −.02113] | −.08356 [−.11553, −.04161] | +.01576 [−.02908, +.07266] |
| IT | 2,512 / 2,471 | −.06195 [−.09561, −.01996] | −.08412 [−.10947, −.05188] | +.02216 [−.02499, +.07426] |

The registered directional outcome is **OPEN**. Each
arm versus base is **NEGATIVE** in both witnesses at the
frozen .02-bit margin. The two directional contrasts
remain open. The average reserve is .02632 in ZL and
.01915 in IT of complete target probability. Active
hits are 110/17/61 and 265/55/152 for beginning only,
both, and ending only respectively. Neither reaches
1,055 ZL or 1,999 IT active unfamiliar forms. Two zero-
candidate conditions can leave both arms inactive on
a target class. The all-word effects remain small and
negative as point estimates. Full IT beginning minus
ending is within the equivalence rule. All panels and
deletions remain in the result archives.

The decision applies to equal redistribution over the
entire supported set and the frozen share of unseen-class
probability. The source-inspired terminal rule, its mirror,
and a strong calibrated baseline remain separate from the
historical alternatives that could use structured priors,
other stock, or latent processes. No branch share or
candidate tuning is planned from these results. The
comparison is adaptive strict TRAIN in related readings.
It provides no independent reading or certified
intermediate breakthrough.

## Verification and closure

Freeze `f936e35d7bdb1f45da13774216755a316f19a047`. Producer SHA256
`0622829c773470773b7289a4eed21046e5df70d52f6d523a2df9b7a859a6fe23`.
Independent exhaustive alphabet audit agrees within
2.132e−14, with exact candidate cardinalities, identities
and decision structure. Output-only checks reconstruct
the panel effects and final verdict. There are 5,000 ZL
and 12,676 IT eligible target slots. Producer 8.785 s,
auditor 16.868 s, peak below 138 MiB, 3,346,883 bytes of
uncompressed producer result. The prefreeze invented
helper lookup failure remains preserved. Both strict
E008 passes close. No protected, raw, image, historical
method source or external material entered.

[Protocol](../experiments/E2073_COMPLETE_EDGE_FORECAST_PROTOCOL.md) |
Closure
