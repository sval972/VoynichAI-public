# E2161. Spelling returns after a change of shape more often than the reset law predicts

## In plain language

We compared two ways of predicting a word when its
shape returns after a different shape has intervened.
Shape here means length, opening q and final y. The
first model forgets the spelling after a shape change.
The second remembers the latest spelling of each
shape separately. Both gave every possible next shape
the same chance and learned their rates from adjacent
words on separate pages before being tested.

When a shape returned, around 13% of the held words
had the last spelling of that shape. The reset law
expected around 7% in both transcriptions. Remembering
each shape raised the forecasts to around 17% in ZL
and 16% in IT. Its full return spelling advantage
and its return repeat adequacy were both uncertain.
It also scored worse for unfamiliar words in IT.
The result shows a limit to the reset law and leaves
the source and amount of memory unresolved.

One explanation is that a page favors certain
spellings of each shape, regardless of which one
appeared last. Another gives the more recent spelling
a privileged role. The next comparison holds each
page's exact inventory and shape arrangement fixed
and asks whether isolated visits closer in the order
repeat more often.

## Predictions on held words

**LOCAL_SHORTFALL_INDEX_UNRESOLVED**. The LOCAL arm
exactly reproduces E2160 JOINT. INDEX uses the same
shape forecast, calibrated adjacent pair law and complete
marginal, but keeps a distinct latest spelling per shape.
Both predictions use no actual future target properties.
The return subset uses the actual shape to select
affected slots, making it a conditional assessment.
The original role can span lines.

Equal-group bits per complete word, INDEX minus LOCAL,
with 2,000 paired ranges and .02 and every-deletion rule.

| View and panel | Words / groups | INDEX minus LOCAL |
| --- | ---: | ---: |
| ZL FULL | 5,000 / 43 | 0.02090 [-0.00070, 0.04860] OPEN |
| ZL UNFAMILIAR | 1,452 / 43 | -0.01891 [-0.04585, 0.01775] OPEN |
| ZL RETURN | 2,621 / 40 | 0.12761 [-0.00696, 0.30389] OPEN |
| IT FULL | 12,676 / 45 | 0.00242 [-0.01121, 0.01657] EQUIVALENT |
| IT UNFAMILIAR | 2,877 / 45 | -0.04535 [-0.06860, -0.01864] NEGATIVE |
| IT RETURN | 8,609 / 43 | 0.01170 [-0.02195, 0.04572] OPEN |

Of the 2,621 ZL returns, 315 were two role steps away,
287 were three, and 2,019 were four or more. IT has
936, 795 and 6,878 respectively among 8,609 returns.
All support gates pass. Both exact- and shape-retention
calibrations and both lag-one and lag-three LOCAL point
rates replay the prior published results.

## Absolute diagnostics

Actual and predicted are equal-group percentages.
Residuals are actual minus expected in percentage points.
The first three diagnostics give the actual return shape.
The last two use one designated anchor and marginalize
the intervening events analytically.

| View and event | Targets / groups | Hits | Actual % | LOCAL % | INDEX % | LOCAL residual | INDEX residual |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| ZL Interrupted exact | 2,621 / 40 | 397 | 13.612 | 6.710 | 17.062 | 6.903 [2.995, 11.108] POSITIVE | -3.449 [-7.186, 0.308] OPEN |
| ZL Two-step interrupted exact | 315 / 35 | 44 | 18.183 | 6.090 | 16.229 | 12.094 [3.537, 22.286] POSITIVE | 1.955 [-6.295, 11.873] OPEN |
| ZL Known one-sign variant | 1,946 / 39 | 419 | 16.652 | 14.710 | 13.050 | 1.941 [-2.628, 7.067] OPEN | 3.601 [-0.863, 7.854] OPEN |
| ZL Adjacent exact | 4,310 / 41 | 60 | 1.643 | 2.029 | 2.029 | -0.387 [-1.069, 0.411] OPEN | -0.387 [-1.084, 0.356] OPEN |
| ZL Lag-three exact | 4,310 / 41 | 55 | 1.199 | 0.340 | 0.768 | 0.859 [0.374, 1.406] POSITIVE | 0.431 [-0.042, 0.969] OPEN |
| IT Interrupted exact | 8,609 / 43 | 1,192 | 13.380 | 6.802 | 15.613 | 6.578 [4.777, 8.539] POSITIVE | -2.234 [-4.243, -0.058] OPEN |
| IT Two-step interrupted exact | 936 / 41 | 129 | 15.703 | 6.273 | 14.553 | 9.430 [4.809, 15.154] POSITIVE | 1.149 [-3.330, 6.807] OPEN |
| IT Known one-sign variant | 6,806 / 43 | 1,347 | 17.134 | 15.003 | 13.520 | 2.131 [0.200, 4.037] OPEN | 3.614 [1.639, 5.689] POSITIVE |
| IT Adjacent exact | 11,868 / 43 | 145 | 1.400 | 1.514 | 1.514 | -0.114 [-0.511, 0.302] OPEN | -0.114 [-0.488, 0.289] EQUIVALENT |
| IT Lag-three exact | 11,868 / 43 | 131 | 1.031 | 0.378 | 0.760 | 0.653 [0.380, 0.918] POSITIVE | 0.270 [-0.007, 0.556] OPEN |

LOCAL misses exact interrupted returns by 6.90/6.58 points
and two-step returns by 12.09/9.43 points. INDEX's movement
brings the longer-lag exact rate closer and leaves both
lag-three equivalence claims open. Its IT one-sign return
shortfall passes. The adjacent exact probabilities and
deletions are identical for both arms. In IT their separately
frozen resample seeds put the lower range endpoint just
on opposite sides of the equivalence threshold. This
companion status difference does not reflect different
predictions or contribute to the primary decision.

Neither the conditional result nor the absolute comparison
holds within-page spelling preferences, layout effects or
differences between transcriptions fixed. The reported
ranges omit refitting and selection on reused TRAIN, and
the two views are related. No historical mechanism,
certified intermediate breakthrough, language or reading
follows.

## Verification and closure

Freeze `90aa310ae456881a52918b78f12b2286eeb8318a`. Producer
SHA256 `1a65f05e85ee30013a1f21080b90f0abefee1502654c7db19dfab9c37047340f`. Maximum audit
difference 1.8190e-12. Independently reconstructed donor
indices, path enumeration, support and group receipts pass.
The two phases took 21.696 and 21.216 seconds below
154 MiB. The result is 353,648 decoded bytes.
Both precise strict TRAIN phases are consumed and closed.
No raw, protected, historical, image or outside access.

[Protocol](../experiments/E2161_INTERRUPTED_SHAPE_RECALL_PROTOCOL.md) |
Closure
