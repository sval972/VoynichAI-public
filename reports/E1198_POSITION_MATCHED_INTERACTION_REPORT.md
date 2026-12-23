# E1198 — Position-aware separate glyph effects beat the joint rivals

## Plain language

Earlier tests found that predicting a glyph from the preceding pair worked
better than combining separate effects. Those models pooled different positions
inside words. We gave the new rivals the exact position and tested predictions
at positions three through seven. This information was available from the
prefix. The models did not need to know the word's final length.

Separate effects fitted at each position beat both the pooled pair model and
the pair model fitted at each position. This shows that the earlier advantage
does not require a joint pair table under this tested position-aware fit. It
does not prove that every true underlying effect is separable. Smoothing,
sample size and the choice of tested positions matter. Next, freeze the fit
and check transport to previously evaluated leaves under the standing scope.

## Results and verification

Freeze `63c45cac0f`. Both support gates passed. ZL had 12,031 supported
events and 41 groups with at least ten. IT had 28,316 and 43. All 75,960 tail
glyphs are in the denominator, including the identical predictions outside the
five target positions. The comparison used 2,137 lines and 86 witness-specific
TRAIN groups. Below are equal-leaf bits per all tail glyphs.

| Contrast | ZL | Paired range | IT | Paired range |
| --- | ---: | ---: | ---: | ---: |
| AGE_FULL − AGE_SEP | −.014093 | [−.025565, −.002761] | −.021271 | [−.029164, −.013695] |
| AGE_SEP − POOLED_SEP | .060216 | [.043404, .072239] | .042867 | [.037702, .047433] |
| POOLED_FULL − AGE_SEP | −.027773 | [−.036959, −.018422] | −.027104 | [−.033399, −.020815] |
| POOLED_FULL − POOLED_SEP | .032442 | [.015450, .045601] | .015763 | [.009043, .022208] |

`POSITION_SUFFICIENT` under the registered three-way criterion. Both
position-aware models use the same exact-age counts and fixed prior. Their
only difference is whether they allow an interaction between the address
glyphs. The exact-age joint fit loses in the pooled score at ages 3–6 in ZL
and at all tested ages in IT. Its ZL pooled age-7 gain is small and preserved.
The original pooled pair advantage remains when both models ignore age.

Eight source-free checks passed. The audit verified counts, normalization,
the fixed common out-of-range probabilities, and every scored line and
resample. Producer 6.876 s, audit 7.381 s. Four scoped TRAIN passes closed.
Related witnesses and adaptively used training leaves limit independence.
See [the protocol](../experiments/E1198_POSITION_MATCHED_INTERACTION_PROTOCOL.md),
results and
exposure closure.
