# Does one neighbor account for the gallows transfer loss?

4 November 2026. Cycle 72 block 3. E1433, frozen at `f16b8f65f8`.

## Plain-language account

We asked why a rule learned from the characters beside one form of a
Voynich gallows letter forecasts poorly for the other form. A single
side could give a misleading cue, or combining cues could make the
forecast too confident. We reused the same examples and compared the
left side, right side, and both sides against a forecast that used
neither. We ran the comparison separately in two transcriptions.

The combined forecast scored worse than either side alone in every
comparison. Both individual sides also scored worse than the
no-neighbor forecast in every comparison. The statistical ranges were
too wide to establish a shared explanation for the loss. The next
candidate asks a different question. Can the contexts of an ordinary
bench and a standalone gallows predict the context of the wrapped
form as if the two were independent components?

## Registered results

UNRESOLVED, AUDIT_PASS. Group-weighted bits per target with paired
95% resampling ranges. Positive values favor the first forecast.

| Witness/form | Left minus marginal | Right minus marginal | Left minus right | Both minus left | Both minus right |
|---|---:|---:|---:|---:|---:|
| ZL standalone | −.049 [−.087, −.014] | −.025 [−.058, .0002] | −.023 [−.061, .014] | −.029 [−.063, −.001] | −.053 [−.096, −.015] |
| ZL wrapped | −.030 [−.076, .014] | −.171 [−.311, −.058] | .141 [−.003, .309] | −.156 [−.297, −.043] | −.016 [−.067, .034] |
| IT standalone | −.053 [−.094, −.014] | −.025 [−.039, −.010] | −.028 [−.074, .015] | −.028 [−.044, −.012] | −.056 [−.098, −.016] |
| IT wrapped | −.015 [−.045, .012] | −.032 [−.101, .032] | .018 [−.053, .094] | −.031 [−.098, .032] | −.014 [−.042, .014] |

All support gates passed. ZL retained 2,764 standalone and 295
wrapped targets in 43 and 40 groups, with joint support for 874 and
89 targets. IT retained 6,348 and 684 in 45 and 43 groups, with joint
support for 2,399 and 311. All 10,091 original contrasts were
reproduced per phase. Float and rational computations agreed.
Six registered TRAIN-derived passes are closed.

The left-right ordering reverses between standalone and wrapped
forms in both witnesses, and all four ranges on that contrast span
zero. Both-minus-single-side ranges are consistently negative for
standalone forms. Three of the four corresponding wrapped ranges
span zero. Pooling would conceal the reversal and drop a registered
replication criterion. Estimation error, different word roles and
dependence between contextual cues remain possible explanations.
The witnesses transcribe the same manuscript, and this study reused
the E1432 targets. The finding falls below the intermediate
breakthrough standard. It gives no reading or physical segmentation.

The exact flank comparisons are closed. Check whether the bench and
gallows composition question has distinct predictions, adequate
TRAIN coverage, and a meaningful within-form comparator before
opening a new study. Park further flank weighting.
