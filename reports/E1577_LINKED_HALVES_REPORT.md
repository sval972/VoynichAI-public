# E1577 — The fitted models leave the split-word branch off

## Plain-language account

**Question.** Do adjacent written words look as if they were produced by
splitting one familiar spelling into two pieces?

**Approach.** We compared a model that draws both pieces from one spelling with
a model that draws the pieces independently. Both models give the same chances
to each piece by itself and to each combination of lengths and edge marks at a
possible split. Both could also write one ordinary word at a time. They had to
predict the visible words and their order, with no supplied split locations.

**Finding.** Both transcriptions had many positions where the two rules could
differ. Even so, the fitting procedure chose zero use of the split branch in
every fold. This made both models behave exactly like the ordinary-word baseline
on the evaluation lines. The models generated too few repeats and near repeats
and too many unfamiliar spellings.

**Limit.** The result applies to cuts of spellings available in this study's
fitting data and the frozen shared rate. Hidden source words, a different split
process or a small context-specific rate remain possible. The study did not
compare physical spacing or discover word meanings.

**Next step.** Park this split catalogue. Check whether word families carry
predictive information about other words beyond adjacent position and spelling
similarity, using matched contexts in different physical groups. This could
distinguish stable contextual roles from some forms of local spelling reuse.

## Frozen evidence

Outcome **UNRESOLVED_DISCRIMINATION**, **AUDIT_PASS**, freeze `4f2071742b`.
The [protocol](../experiments/E1577_LINKED_HALVES_PROTOCOL.md) predicted complete
visible tail-word sequences conditional on count, layout and causal history.
The pair comparison matched ordered scaffold cells and side spelling marginals
at each common block-start prefix. Both estimates shared one rate per witness
and outer fold. No first word or annotation label was supplied to the forecast.

| Measure | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Original lines / tail words / groups | 682 / 5,000 / 43 | 1,575 / 12,676 / 45 |
| Fitting-unfamiliar evaluation words | 1,300 | 2,557 |
| Distinguishing scaffold lines / groups | 381 / 42 | 1,212 / 45 |
| Groups with cross-line page pairs | 42 | 44 |
| Observed unmappable words | 0 | 0 |
| Folds selecting rate zero | 5 of 5 | 5 of 5 |

Every positive grid point lost fitting likelihood in all ten fits. The smallest
tested positive rate, .01, cost 19.535–23.289 natural-log units in ZL and
46.199–66.043 in IT, summed over each fold's fitting lines. Higher grid points
lost more in each fit. These fitting losses are distinct from held-out model
comparisons. Shared selection turns off both alternatives. Every held-out score
contrast is exactly zero, with `[0, 0]` fixed-fit group intervals for all words
and for fitting-unfamiliar words. This does not estimate the optimum of each law
separately or bound the historical frequency of splitting. The zero-rate choice
is far outside the tolerance band of any positive rate.

All three models generated identical cohorts within each seed. Nineteen cohorts
per witness gave the following equal-group rates. Unfamiliar uses words as its
denominator. Repeats and relatives use eligible pairs. Order uses tail junctions.
All rates are per 1,000 opportunities.

| Measure | ZL observed / simulated mean | IT observed / simulated mean | Screen |
| --- | ---: | ---: | --- |
| Unfamiliar | 295.254 / 322.135 | 229.548 / 258.409 | Both miss |
| Across-line page repeats | 8.533 / 5.824 | 9.156 / 5.994 | Both miss |
| Within-line repeats | 9.276 / 6.317 | 9.843 / 6.041 | Both miss |
| Within-line one-substitution relatives | 19.655 / 10.381 | 17.847 / 10.355 | Both miss |
| Order residual after controlling both lengths | 6.342 / 6.080 | 5.719 / 7.083 | Both pass |

No predictive winner, joint adequacy or intermediate breakthrough. The order
screen repeats E1575's finding at a new seed. The repeat and unfamiliarity
shortfalls are the more direct unresolved production constraints. The adaptive
TRAIN witnesses are related and the intervals omit refitting and design
selection. The all-word and unfamiliar score results were fixed before payload.

## Verification and exposure

The owned two-direction probability check agreed with 2,000 exact rational
prefixes. Friendly tests at a strong pair rate separated both generating laws
from their rivals on 5,100 words each. A prospective tolerance resolves the
recorded invented tie. The two actual archive finalizers passed on invented
data before the freeze. Native producer and auditor agreed on all 114 cohort
hashes and exact fields. Maximum float difference `3.64e-12` was in an off-fold
fit likelihood. Producer 120.077 s / 166,371,328 bytes peak. Auditor 124.887 s /
163,926,016 bytes peak. All eight exact new TRAIN or rule passes are consumed
and closed. The closure records sources,
receipts and artifact hashes. No retries, raw, protected, image or network
access. U2/U3 source claims and examples remain outside this comparison.
