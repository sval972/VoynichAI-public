# E1976 - Predicting complete words after removing first words

## In plain language

We removed the first word from every Voynich line, including the
lines used to train the models and to provide clues. Then we hid
the target's length and spelling and asked the models to predict
the whole word. Other lines on the same page still helped with
both length and spelling in both transcriptions. The model
continued to predict too few exact repeats. This justifies a
frozen check of the two score gains on the previously used
validation records within the existing standing scope.

## Frozen evidence

**NONINITIAL_HIDDEN_WIDTH_BOTH_SCORE_COMPONENTS**, exact audit.
The input retains 5,000 ZL and 12,676 IT positions from 682 and
1,575 original lines. It preserves original roles. The 183
literal pages and 252 evaluable parity parts match the expected
geometry. There are 3,343 and 9,946 familiar held slots.

| Witness | Local width gain | Local spelling gain | Complete gain | Exact repeat gap, both local |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .06393 [.02865,.09778] | .14485 [.06444,.22976] | .20879 [.13432,.28931] | 10.608 [4.405,18.206] |
| IT EVA | .06743 [.03927,.10086] | .07484 [.01763,.13592] | .14227 [.07454,.21248] | 8.209 [4.715,12.084] |

Score units are equal-group bits per familiar target, with fixed
95% ranges. All width and spelling comparisons clear .02
in point and deletion panels, with positive lower ranges.
The repeat residuals are per thousand different-line familiar
pairs and miss the ±1 criterion. The two separate component
scores meet the prospective transport consideration rule.

## Verification and scope

Freeze b1722a56ac, byte-identical archives. The two independent
projection paths preserve the original noninitial roles and
match the E1937/E1959 count anchors. Producer and auditor took
40.5 and 40.7 seconds, each about 98 MiB peak.
Two strict E008 TRAIN passes close. No E1111, protected, raw,
historical, grammar, image or other external material entered.

The model receives actual line roles, familiar status and
same-page donors. The test reduces the former width and
first-word dependence in this selected TRAIN scope. It does
not identify a historical variable length rule, language or
meaning. A future reused validation result would need its
own frozen protocol and is not independent confirmation.

[Protocol](../experiments/E1976_NONINITIAL_HIDDEN_WIDTH_PROTOCOL.md) |
Closure
