# E1743 — Familiarity calibrates donor matches, while exact choice remains unresolved

## In plain language

Other lines from the same page had helped predict words in E1741.
That model might be better at estimating whether the word appears
in its examples, or at choosing the exact word once that happens.
We gave each competitor the same total chance of choosing from the
combined example pool. We also tested whether one adjustment works
for both previously known and unfamiliar spellings.

Separate adjustments predicted pool membership better in both
editorial views. They cut a large overestimate for unfamiliar words,
but still predicted too many unfamiliar matches. Same-page donors
continued to beat companion-page donors. They fell short of a joint
win over the equally calibrated fresh spelling model. The study
narrows what a predictive reuse model has to explain. It supplies
no reading or language evidence. The next distinct question is
whether same-page examples matter throughout a page or chiefly near
the line being predicted.

## Complete-word decision

Both support gates passed. The results below hold under either
calibration because the common membership factor cancels in the
pairwise log score. Resampling seeds are held the same across these
two analyses. Equal-group bits per comparable target are shown.

| View | Comparable words / groups | Pool hits / groups | PAGE − BASE | PAGE − COMPANION |
| --- | ---: | ---: | ---: | ---: |
| ZL | 4,526 / 35 | 1,471 / 27 | +.025805 [−.006764, .060176] | +.053352 [.006507, .104662] |
| IT | 11,901 / 40 | 4,533 / 37 | +.022336 [.000003, .046299] | +.035502 [.005796, .063369] |

The joint allocation outcome is UNRESOLVED because of ZL's
lower PAGE − BASE endpoint. PAGE's unfamiliar-word contrast
against the equal-mass BASE is negative in each view, −.026136
[−.055725, −.001237] and −.034732 [−.064804, −.011084].

## Membership calibration decision

Both membership support gates pass. The separate offsets win the
proper binary score on the informative panel by .024347
[.010188, .038380] ZL and .016093 [.010182, .021676] IT bits per
target. This supports FAMILIARITY_SPLIT under the frozen rule.
Each scored physical fold is excluded from its complete fit and
offset fit. An inner pseudo-target's physical fold is excluded
from its own full calibration prediction.

| View, active non-deterministic novel panel | Observed | Fixed | Shared | Split |
| --- | ---: | ---: | ---: | ---: |
| ZL | .017484 | .101615 | .117790 | .050275 |
| IT | .023435 | .101641 | .117072 | .044001 |

The above rates condition on active, non-deterministic
class/familiarity cells and do not use E1741's broader calibration
denominator. The remaining excess in unfamiliar matches is material.
Familiar-only calibration differences remain unresolved. No result
identifies an inked unit, language, cause or intermediate breakthrough.

## Verification and closure

AUDIT_PASS, maximum difference 2.132e−14. Both exact E008 TRAIN
passes closed, each 90 seconds or less to the nearest second and
under 121 MB. The Git freeze required whitespace normalization
after invented qualification. No executable statement changed.
No protected, raw, image or outside access.
[Protocol](../experiments/E1743_EQUAL_UNION_WORD_ALLOCATION_PROTOCOL.md)
and closure.
