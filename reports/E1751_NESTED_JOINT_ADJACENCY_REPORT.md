# E1751 — The learned mixture predicts familiar neighbors better than either pure law

## In plain language

We learned a model that favors both identical neighbors and
neighbors differing by one edit. The fitting process excluded
the physical groups being predicted. It used the same weight
pair for both transcriptions in each fold and kept the original
probability of each individual spelling.

The mixed model predicted the next familiar word better than
either single-preference model or independence, in both
transcriptions. It still expected too many identical neighbors.
Predicting a specific word better and matching how often words
repeat are two separate tests. Next check the combined rule
when the model has to generate the familiarity and class of
each word itself, with no observed preceding spelling supplied.

## Forecast evidence

MIX_FORECAST_ADVANTAGE. All five nested fits and both scored
cohorts qualify. Equal physical-group bits per familiar adjacent
pair with paired fixed-fit group ranges:

| View | Pairs / groups | MIX − IID | MIX − EDIT | MIX − EXACT |
| --- | ---: | ---: | ---: | ---: |
| ZL | 2,495 / 42 | .08006 [.03416, .12671] | .02686 [.00310, .05345] | .05279 [.01766, .09211] |
| IT | 7,303 / 45 | .06043 [.03635, .08562] | .02059 [.00864, .03214] | .04049 [.02133, .06303] |

The weights were learned within each outer fold using
calibration predictions that excluded both the outer and
pseudo-target folds. E1750's feasible weight regions never
entered this estimation. Learned edit weights range from
.39374 to .50334 and repeat weights from .20875 to .28058.

## Conditional rate evidence

No model passes the joint observed-rate rule. MIX predicts
too many exact repeats by .00587 ZL and .00709 IT. The
paired fixed-fit observed-minus-expected intervals are
[−.01587, .00493] and [−.01232, −.00133]. The single-group
deletion gaps stay negative and outside ±.002 in both
views. Mean observed-minus-expected edit gaps are .00074
and −.00169, with the IT deletion range reaching −.00531.

The result conditions on the preceding familiar word, both
roles, run classes and familiarity states. It applies to
adaptive TRAIN and two related editorial views. It does not
identify historical order, a writing process or a language.
No intermediate breakthrough is certified.

AUDIT_PASS, maximum difference 5.552e−17. Producer 22.36 s
and auditor 54.12 s, both under 130 MB. Two exact E008 TRAIN
passes closed. The separate held-fold weights are archived
in the closure. No protected, raw, images or outside access.
[Protocol](../experiments/E1751_NESTED_JOINT_ADJACENCY_PROTOCOL.md)
and closure.
