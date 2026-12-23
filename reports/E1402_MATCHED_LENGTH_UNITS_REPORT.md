# E1402 — Line coverage explains little of the difference between length units

4 November 2026. Cycle 66 block 2. Freeze `f1177b1557`. UNRESOLVED.
Independent AUDIT_PASS.

## Plain-language account

In the previous test, counting familiar glyph combinations as single
units changed the forecast and excluded some lines. We refit and scored
both counting methods on exactly the same lines to see whether the
excluded lines explained the difference. They explained little of the
observed change. Grouping made Currier A/B more useful for predicting
the total number of units. Once that total was supplied, grouping
reduced the benefit of Currier A/B in both transcriptions, but the
uncertainty range still included zero in one.

The two transcriptions share a manuscript, and only training folios
were used. The result cannot identify what counts as a manuscript
symbol. A next test can ask whether Currier A/B predicts how many
units are saved by grouping words of the same literal length.

## Evidence

The score is the gain of the matching-cohort forecast over the pooled
forecast. All values are equal-group means in bits per word. Unit
contrasts are grouped minus literal, matched on training and query
lines. Coverage contrasts compare literal refits with the original
literal fit and query population. Brackets show paired group resampling
ranges for the unit contrasts.

| Witness and endpoint | Unit contrast | Coverage point contrast | Original contrast |
|---|---:|---:|---:|
| ZL conditional composition | −.007733 [−.020728, .005395] | −.000617 | −.008350 |
| IT conditional composition | −.013939 [−.026381, −.004300] | −.000909 | −.014848 |
| ZL extent | +.028883 [.016251, .042072] | −.000556 | +.028326 |
| IT extent | +.023462 [.013103, .034301] | +.000632 | +.024094 |
| ZL joint histogram | +.021150 [.007557, .036350] | −.001173 | +.019977 |
| IT joint histogram | +.009522 [−.000848, .019234] | −.000276 | +.009246 |

The registered conditional endpoint met neither the directional nor
the small-gap rule. The extent contrast is diagnostic. Grouping changes
the count being predicted as well as the training lengths, so it does
not isolate the cause of the added predictability. The descriptive
coverage term combines a fitting-population change with a query-
population change. This study falls short of the intermediate-
breakthrough standard.

All support gates passed. Both unit conventions fit and scored the same
2,088 lines, 639 ZL and 1,449 IT, with 2,257 identities retained per
convention. The two arithmetic implementations reproduced the original
grouped ledgers and agreed on the matched result. Four hash-bound
derived TRAIN archive passes are closed. No annotation frame or raw
text was accessed.
