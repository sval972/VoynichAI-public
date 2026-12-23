# E1688 — Fitting familiarity improves forecasts, with no clear gain from separate stages

## In plain language

The previous spelling model generated too many unfamiliar forms even
on first appearances of a shape. Here we learned how often a fresh
draw should pick a familiar spelling. One model shared that rule across
first and later appearances. Another fitted separate rules. Both still
used the same copying rule and chose spellings in the same way once
the familiar or unfamiliar category was selected.

Both fitted rules improved word forecasts in both transcriptions.
The separate rules came closer to the observed first-appearance
novelty rate, especially in ZL. Their overall score was almost the
same as the shared rule's. All three generated pages missed the
joint pattern. The next study will check whether the original sharp
novelty floor survives a different set of pages and remains high
even if the model can put the first draw wherever it is most favorable.

## Frozen evidence

UNRESOLVED_FRESH_COVERAGE_STAGES, AUDIT_PASS 1.137e-13.
Freeze 93a82d05ad1cc4ce29c21c40a47d840be2c87a5a.
First/later admissions are 1,526/1,521 ZL and 3,067/4,637 IT.
All inner fit scopes meet support. Equal-group bits per whole word
with descriptive paired group-resampling ranges.

| All-word gain | ZL | IT |
| --- | --- | --- |
| SHARED minus RAW | +.16600 [.05754,.29623] | +.12354 [.06085,.18809] |
| STAGE minus RAW | +.17020 [.07533,.28927] | +.12359 [.06490,.18759] |
| STAGE minus SHARED | +.00420 [−.01641,.02805] | +.00004 [−.01304,.01304] |

Observed first-slot novelty is 382.651/383.790 per 1,000 first
slots. RAW gives 615.844/578.902, SHARED 330.868/322.993 and
STAGE 381.590/371.335. STAGE clears the five-unit seed margin
in ZL alone. On full generated pages, observed novelty is
329.435/301.847 and STAGE gives 323.837/293.467. Its repeat
rates are 152.149/226.373 versus observed 176.189/235.328.
IT observed adjacent one-edit rate 31.457 versus STAGE 18.302.
Every model misses joint adequacy. The first/later score, calibration
and generation results answer separate questions.

The inner calibration omits two folds and the outer stock one.
The induced coverage-budget mismatch remains. The estimator learns
membership relative to those observed stocks, with word shape and
layout supplied. The two related adaptive TRAIN views do not identify
a lexical history, character system, meaning or language. This is a
predictive improvement, with no certified intermediate breakthrough.

The full invented calibration and same/different stage controls passed.
Two derived E008 TRAIN passes consumed and closed, each under
37 s and 248 MB. No protected, raw, images, outside input, old result
payload or native retry.
