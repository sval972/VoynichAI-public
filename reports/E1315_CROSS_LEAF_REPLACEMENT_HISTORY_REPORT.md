# E1315 — Cross-leaf replacement scores survive as a producer-only result

4 November 2026. Cycle 48 block 5. Freeze `699dbc04f9`.
Original source audit failed. Both phase scopes are closed.

## Plain-language account

We asked whether a one-sign replacement observed on another
leaf helps predict a new sign when the surrounding spelling
stays the same. Each reference leaf contributed equal numbers
of examples from the same and different spellings. The models
could only change how they ranked candidate words with equal
exact frequency in the reference material.

Both transcriptions supplied enough pairs. The saved producer
scores give little average advantage to the same-spelling
history over exact frequency alone. The audit stopped because
it counted eight ZL leaf groups with a negative difference
between the two history rules, while the producer counted nine.
Several saved group scores have a sign only because of rounding.
For each such group, the two rules assigned mathematically
identical weights after normalization for all scored words.
The audit did not save its score packet, so the exact source
comparison remains incomplete.

The result gives no audited ranking of the three predictors
and meets no intermediate-breakthrough standard. Preserve
the producer output and the original failure. The cycle
review parks the replacement-history sequence and selects
a different question for bounded screening.

## Producer-only evidence

| EVA view | Original pairs | Matched | Groups | Informative | Informative groups |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 851 | 329 | 19 | 133 | 15 |
| IT | 6,568 | 4,718 | 40 | 3,270 | 38 |

| Contrast, bits per pair | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| SAME minus EXACT | +.00182 [+.00020, +.00423] | −.00069 [−.00258, +.00107] |
| SAME minus DIFFERENT | −.01770 [−.05459, +.00463] | +.00272 [−.00244, +.01108] |
| DIFFERENT minus EXACT | +.01952 [−.00319, +.05673] | −.00342 [−.01184, +.00124] |

The saved producer classified the result as unresolved. The
joint .01-bit rule did not use the negative-group count, but the
complete audit required that count to agree. A check of the saved
packet found nonzero SAME minus DIFFERENT totals smaller than
1.3 × 10⁻¹⁵ bits in four ZL groups and two IT groups. Integer
cross-products of the reference weights show proportional
weights within the actual target's exact-count set in every
row of those groups. The normalized target probabilities
are therefore equal by construction. This diagnostic explains
why an exact sign-count comparison is fragile. It cannot
recover the missing auditor packet.

Fourteen owned checks passed. I missed the case where
mathematically tied scores can land on opposite sides of
zero under the two numerical paths. Both phases consumed their
six registered TRAIN inputs. The producer took 8.38 seconds.
The original audit failure, producer packet, input identities
and arithmetic diagnostic are preserved. See [the protocol](../experiments/E1315_CROSS_LEAF_REPLACEMENT_HISTORY_PROTOCOL.md)
and the closure.
