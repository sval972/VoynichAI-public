# E1946 - Complete-half associations improve the pairing forecast

## In plain language

All four models received the same word pieces used on each page.
They had to predict which pieces belonged together. The baseline
learned how often signs at the midpoint were paired in other groups.
The detailed models also considered the rest of one or both pieces.
They learned those preferences from other groups and received no
answers about how the pieces were paired on the page being scored.

The model with both details did better at predicting the recorded
arrangements in both transcriptions and in both directions. It
also generated fewer unfamiliar spellings and more exact repeats
than the baseline. The changes left too many unfamiliar forms and
too few repeats to reproduce the observed rates reliably. This
distinguishes transferable information about complete fragments
from a model that can explain the recorded spelling population.

## Frozen readouts

| Witness and fixed side | BOTH over JOIN, bits per original slot | Exact gap JOIN → BOTH | Unfamiliar excess JOIN → BOTH |
|---|---:|---:|---:|
| ZL heads | +.02814 [.00993,.04494] | +1.142 → +.769 | +91.253 → +59.531 |
| ZL tails | +.03593 [.02143,.04998] | +1.868 → +1.378 | +93.384 → +60.528 |
| IT heads | +.04439 [.03017,.05697] | +1.445 → +.811 | +94.353 → +52.328 |
| IT tails | +.05876 [.04629,.07183] | +1.658 → +1.124 | +95.152 → +55.678 |

Every score mean and leave-one-group mean exceeds .02, and every
lower group range endpoint exceeds zero. Fixed-half detail alone
clears the criterion in three panels. The moving-fragment increment
over fixed detail clears it in IT tails only. In both heads-fixed
panels the point score of BOTH is slightly below FIXED_DETAIL.
The conjunction for the combined model therefore does not imply
that both factors are independently necessary.

Exact is the observed-minus-generated gap per thousand cross-line
pairs on the same literal page. Unfamiliar is the generated excess
per thousand word slots absent from other folds. Rates use 19
paired complete cohorts. Observed exact rates are 7.476 ZL and
7.555 IT. Observed unfamiliar rates are 284.730 ZL and 233.803 IT.
BOTH narrows both point gaps in all four panels. Its highest
exact-gap range endpoints exceed +1 in every panel. Its lowest
unfamiliar excess range endpoints exceed +20 in every panel.
Only ZL tails BOTH passes the diagnostic near-repeat rule.
The expected midpoint-table error improves from .197–.211 under
JOIN to .169–.179 under BOTH. Frozen outcome
LEARNED_HALF_ASSOCIATIONS_SCORE_ONLY.

## Verification, limits and decision

Freeze 211ee689dbdb2e9aea1e5303489e3c1ba292713f.
Across 366 panel-page evaluations the JOIN scores reproduce
E1938 within the declared storage rounding. Original word
stocks, opportunity counts, repeat counts and unfamiliar counts
match E1938 and E1944 exactly. Both detail gates pass in all
groups in each witness and direction. All 27,816 cohort-page
identity entries and their rates agree between producer and
auditor. Their archives are byte-identical. Phases took 90.61
and 98.48 seconds below 144 MiB. Two exact E008 TRAIN passes
are closed. No raw, image, protected or external source intake.

The borrowed geometry and complete fragment inventories are
part of the prediction task. The randomized slot schedule is
not a writing-order inference. These are related transcriptions
and reused TRAIN folds. The result does not certify an
intermediate breakthrough or identify meanings or a language.

Next give the sign-only reference the observed outcome of a
fixed grammar's admissibility test. This can distinguish gains
from predicting acceptance from gains in ranking options that
the grammar treats alike.
[Protocol](../experiments/E1946_LEARNED_HALF_ASSOCIATIONS_PROTOCOL.md) |
Closure.
