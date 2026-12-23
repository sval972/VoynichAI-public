# E1920 - Both sign generators miss Voynich word recurrence

## In plain language

We asked whether generating new lines with the same
lengths and page layout could reproduce the repeated
forms seen in Voynich transcriptions. One generator
used the same fixed short sign probabilities everywhere.
The second let part of those probabilities vary by
page, while starting with the same average probabilities.
We hid the true signs and spaces during generation and
then used the same model to infer possible word divisions.
Both produced around three repeated forms per thousand
cross-line word-pair opportunities. The transcriptions
have about seven to eight. Page sharing did not visibly
bridge that gap. The next question is whether preserving
the manuscript's actual short-sign counts at page level
would be enough, or whether the counts have to stay with
their original lines.

## Evidence

All 682 ZL lines in 87 pages and 1,575 IT lines in 96
pages remain in the exact E1919 geometry and held folds.
Three paired cohorts were generated from each law.
The frozen E1912 line mixture inferred word forms without
recorded divisions or counts. The observed column uses
recorded words separately. The ordered column supplies
the original unspaced signs to the same partition law.

| Witness | Observed | Ordered prediction | STATIC_TWO mean | PAGE_BACKOFF mean |
|---|---:|---:|---:|---:|
| ZL EVA | 7.610 | 6.351 | 3.470 | 3.166 |
| IT EVA | 7.160 | 6.026 | 3.022 | 3.151 |

Rates are exact matches per thousand word-pair
opportunities across different lines, weighting physical
groups equally. PAGE minus STATIC is −.304 [−1.314,+.924]
in ZL and +.128 [.015,.251] in IT over 2,000 group draws
on these fixed cohorts. All cohort points are smaller
than one per thousand in magnitude. IT meets the full
equivalence rule and ZL's interval exceeds it. Neither
direction wins and the registered outcome is
GENERATED_RECURRENCE_OPEN.

Both generated laws independently underpredict
observed recurrence by more than the registered margin
in both witnesses. PAGE deficits are 4.444 and 4.009,
STATIC deficits 4.140 and 4.138 per thousand. All cohort
points and deletions support that deficit. Unfamiliar-form
share is 6.51–8.07 percentage points above observed under
PAGE and 6.83–7.70 points under STATIC. Both pass the
directional novelty excess rule. Word count is between
.206 and .225 per line above observed at the point.
No comparison there reaches full equivalence with
observed, or establishes a practical directional count
excess under the frozen .25 margin. The two generated
laws meet equivalence with each other on both
diagnostics. None jointly reproduces the three
recorded rates.

## Verification and next decision

The independent audit reproduced the alternate exact
ticket and partition calculations and all 13,542
generated line identities. Every starting pair matches
within each generator pair for the same seed. The
recorded and ordered results match E1912. All page
identities and fit counts match E1919. Maximum audit
difference 1.03e−11. The two passes took 380 and 424
seconds below 257 MiB. Freeze
d77e93fb3d34db2df106f85fbce5e3c1dff1689d.
The two exact E008 TRAIN passes closed, with no raw,
protected, image or external access. No retry.

The poor generated rates leave the origin of the needed
composition unresolved. E1915 supplies exact composition
separately to every line and preserves much of the
stronger ordered forecast. E1920 supplies target lengths
and page membership without actual signs. A matched
comparison can hold short-count inventories and endpoints
fixed and alter their allocation across a page's lines.
The result here constrains these two generation laws and
does not meet an intermediate breakthrough standard.
