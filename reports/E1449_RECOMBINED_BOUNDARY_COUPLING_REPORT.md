# Fixed y/q coupling did not improve prediction on new spelling pairs

4 November 2026. Cycle 75 block 5. E1449 frozen at `b443bba84f`.
UNRESOLVED, AUDIT_PASS.

## Plain-language account

We compared three ways to predict a `y` at the end of one word
and a `q` at the start of the next. All three gave each sign the
same individual probability. One treated the two choices as
independent. The others made their joint appearance more or
less likely. We scored cases where both stripped spellings were
familiar from other training folios but had never occurred
together there in that order.

Both transcriptions had enough cases. The score differences
were small and their uncertainty intervals crossed zero. The
comparison leaves open whether a different dependence rule
would help. It gives no predictive reason to prefer either
fixed coupling strength on these new pairs.

## Observations

Equal-group bits per retained target with paired 95% resampling
intervals. Positive values favor the first model.

| Contrast | ZL | IT |
|---|---:|---:|
| Positive coupling minus independence | .00079 [−.00750, .00818] | −.00185 [−.00717, .00272] |
| Negative coupling minus independence | −.00379 [−.01120, .00370] | −.00102 [−.00525, .00356] |
| Positive minus negative | .00458 [−.01127, .01940] | −.00084 [−.01069, .00803] |

| Witness | Nonempty junctions | Individually unsupported | Familiar and previously paired | New familiar pairings (groups) | Retained y / q / both |
|---|---:|---:|---:|---:|---:|
| ZL | 4,995 | 3,488 | 479 | 1,028 (40) | 478 / 242 / 184 |
| IT | 12,645 | 7,178 | 1,924 | 3,543 (45) | 1,593 / 640 / 475 |

The 36 empty-remainder cases were retained as exclusions.
Both support gates passed. The audit reproduced all 17,676
junction identities, the three forecasts at all 4,571 retained
targets and all resampled contrasts. The 3,294,671-byte
invented archive and 985,676-byte audit archive passed the
serialization cap. Four exact TRAIN passes closed.

## Inference and next decision

The fixed OR 2 and OR 1/2 couplings did not establish a
predictive gain with matched marginal probabilities. The study
registered no equivalence decision. The result cannot rule out
other coupling strengths, different marginal models, or
pair-specific mechanisms. The transcriptions share one manuscript.
This falls below the intermediate breakthrough standard.

Park further y/q smoothing, weighting and novelty variants.
At the cycle review consider confronting a named production
mechanism with the established boundary observable. The sealed
Izumo kernel can supply a frozen prediction for the next `q`
after a word ending in `y`. Check prior documentary-model and
TRAIN tests for duplication and keep the external f2/f7 fit
exposure separate from a new local comparison.
