# E1892 - Repeat and edit links improve held forecasts together

## In plain language

An earlier model got close to the right number of one-edit neighbors
by favoring different words with similar spellings. It also made
exact repeats rarer. Here one rule favors exact repeats and a second
favors one-edit neighbors. We held each individual word's spelling
probabilities fixed and tested whether both rules together help.

The model with both rules predicts held spellings better than either
single-rule model in both transcriptions. Both observed rates are
within reach of the model. The model learned on separate groups
misses the forecast threshold in IT after removing one group, and
misses the two rate tolerances in ZL. Next test whether a common
spelling influence within the line can explain the pattern, including
words that sit farther apart.

## Frozen evidence

All support, projection and familiarity checks pass. Both readings
match the E1891 geometry, familiar edge counts and independent rates.

| Witness | Joint minus IID | Joint minus edit only | Joint minus exact only |
|---|---:|---:|---:|
| ZL | +.02211 [.00806,.03894] | +.00944 [.00106,.01808] | +.01561 [.00510,.02794] |
| IT | +.01618 [.00605,.02648] | +.00729 [.00096,.01383] | +.01019 [.00344,.01800] |

All four comparisons with single-link models pass .005 at the point
and after each deletion. Gains are bits per original noninitial
slot. The IT deletion minimum of +.01352 misses .015 against IID.

| Witness and event | Observed | IID | Edit only | Exact only | Joint |
|---|---:|---:|---:|---:|---:|
| ZL one edit | .06769 | .03569 | .06857 | .03276 | .06447 |
| IT one edit | .06268 | .03585 | .06535 | .03339 | .06223 |
| ZL exact repeat | .02003 | .00760 | .00641 | .02500 | .02254 |
| IT exact repeat | .01842 | .00778 | .00674 | .02139 | .01991 |

Both rate checks pass in IT. In ZL both point deviations are within
.005 and their group intervals cover zero. Their deletion extremes
are +.00668 for one edit and -.00506 for exact repeat. The overall
study decision is **JOINT_LOCAL_RECURRENCE_OPEN**. The generic gap
metadata carries a helper flag with its own margin. The protocol
screens are in the separate decision record.

A descriptive common pair of strengths can fit both observed point
rates in either witness. The edit and repeat strength pairs are
approximately (.410,.365) in ZL and (.322,.287) in IT, each within
the .95 combined cap. These use the target rates. The held results
above use strengths calibrated on separate folds.

Word widths, familiarity and line geometry are supplied. The two
readings are of the same manuscript material. This rule leaves
between-line pair expectations fixed and establishes no historical
production mechanism.

## Audit and closure

Independent AUDIT_PASS with maximum difference 1.39e-17.
Producer 40.5 seconds and auditor 52.9, both below 115 MiB.
Verified source journals, outputs, and E1891 geometry and counts.
Both TRAIN passes closed. No protected data entered.
[Protocol](../experiments/E1892_JOINT_LOCAL_RECURRENCE_PROTOCOL.md)
and closure.
