# E1761 — Geometry-based copy placement has no reliable forecast winner

## In plain language

We learned the copy rate on other physical groups, using
only the number of two-way matches. The two models then
put the same number of potential links in different places.
One favors the longest lines and the other spreads links
more evenly. Neither saw the words before choosing where
links could go.

The more balanced rule scored better on average, but
the uncertainty ranges cross zero. Neither rule reliably
beat independence or reproduced both observed rates across
the two transcriptions and deletion panels. The next study
keeps the rate fixed and tests equal link probability for
all eligible pairs.

## Evidence

UNRESOLVED, with all five calibration fits and both scored
cohorts qualified. The held views share 68,569 pairs and
1,495,145 triples in 36 groups. Copy activation estimates
range from .11217 to .18822. Pair expectations are exactly
equal between the two policies. Scores use proper pair
marginals and equal physical-group weighting.

| View | DENSE − IID | BALANCED − IID | BALANCED − DENSE |
| --- | ---: | ---: | ---: |
| ZL | .01079 [−.01418, .04438] | .02279 [−.00419, .05700] | .01200 [−.00117, .03046] |
| IT | .00739 [−.01705, .03610] | .01798 [−.00837, .04775] | .01059 [−.00098, .02586] |

Both models overpredict IT pair equality by .00266 at the
point, beyond the .002 tolerance. DENSE and BALANCED
overpredict IT triple equality by .000262 and .000285.
The fitted models therefore miss the joint rate rule.
Constructive capacity from E1760 is a distinct result
because its ensembles were chosen using the observed rates.

AUDIT_PASS, maximum difference 6.939e−18. Producer 21.17 s
and auditor 21.24 s, both under 99 MB. Two exact TRAIN
passes closed. Conditional pair predictions on aligned
familiar slots supply no historical linking, language or
certified intermediate breakthrough.
[Protocol](../experiments/E1761_NESTED_DISJOINT_COPY_FORECAST_PROTOCOL.md)
and closure.
