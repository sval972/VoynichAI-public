# E1879 - Recorded alternatives leave the body orientation preference open

## In plain language

The usual left-to-right placement of fragments improved forecasts
for unfamiliar body words on strict readings. We added eligible
uncertain lines and let each line take one of its complete recorded
readings. For each model fit, we found the combination that made
the orientation gain as small as possible. The models themselves
stayed fixed.

The smallest gain was negative in both fits. Choosing other
permitted readings could give a positive gain. The strict result
therefore does not survive the strongest reading-robust rule.
The uncertainty set includes witness differences as well as
spacing changes. Next keep the same strict word identities and
test whether the orientation gain depends on how signs are grouped.

## Frozen evidence

**RECORDED_ORIENTATION_OPEN** in both combined and new-only panels.
The admitted source roster is 679 common strict and 425 new
uncertain-tail loci, as in E1852. Bounds choose one complete
recorded reading per locus. Fitting occurs only on strict outside-
fold records. The same score and novelty stock are used for every
choice. Scores are bits per unfamiliar body word.

| Fit / panel | Groups / guaranteed novel words | Lower point [group range] | Upper point [group range] |
|---|---:|---:|---:|
| ZL combined | 44 / 1,605 | -.08534 [-.42522,.16147] | +.56796 [.42356,.69984] |
| IT combined | 43 / 1,117 | -.23326 [-.54369,.02027] | +.46683 [.35051,.58642] |
| ZL new only | 39 / 675 | -.69468 [-1.30172,-.19507] | +.47886 [.08085,.77800] |
| IT new only | 38 / 479 | -.86142 [-1.39105,-.35535] | +.25374 [-.17044,.57161] |

Every panel meets support. The combined lower single-deletion
ranges are [-.11424,.03769] and [-.25759,-.13163]. Fixed all-IT
combined policy scores stay positive in both fits, +.38314
[.23194,.52582] ZL and +.20594 [.04035,.36192] IT. Uniform
ZL join and split scores also stay between the exact bounds.
Their combined means are +.28395 and +.20959 in the ZL fit,
and +.14587 and +.11902 in IT. Negative lower points establish
that some admitted combinations reverse the point effect.
They do not show that a particular historical reading is
preferable, or that spacing by itself drives the reversal.

Exact ratios use word scores rounded to one millionth of a bit,
with a half-unit per-word error bound. All witness policy
points lie within the attained extrema. Complete choice
certificates and digests are retained. There is no claim
about refitted models or unrecorded readings.

## Audit and closure

Independent AUDIT_PASS, maximum difference 1.78e-15 in a
tuning score. Two exact E008 TRAIN passes closed. No protected,
historical, raw, image or outside data.
[Protocol](../experiments/E1879_RECORDED_ORIENTATION_BOUNDS_PROTOCOL.md)
and closure.
