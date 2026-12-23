# E1474 — A shared preceding-sign effect retains most of the stopping gain

4 November 2026, cycle 80 block 2. `SHARED_SUFFICIENT`,
independent `AUDIT_PASS`. Frozen in `af6609c7a0`.

## Plain-language account

The earlier stopping forecast used separate effects for
the last two signs. We asked whether the earlier sign can
have one effect across word ages and line roles. Both
forecasts still know how many signs have appeared, the
word's line role and the most recent sign. They use the
same fitting counts and the same stopping decisions.

The model with a shared effect retained most of the gain
over using just the most recent sign. Allowing that effect
to vary with age and line role gave a small improvement in
both transcriptions. Both uncertainty ranges were within
the preset small-difference band. This supports the simpler
forecast at that margin. It falls short of an intermediate
breakthrough and leaves the historical source of the effect
open.

## Frozen results

Equal-group bits per supported stopping decision, with
paired 95% resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Shared minus one sign | +.020112 [+.017128, +.023275] | +.011099 [+.009121, +.013155] |
| Age-and-role-specific minus shared | +.001805 [+.000683, +.002837] | +.001158 [+.000517, +.001830] |
| Age-and-role-specific minus one sign | +.021917 [+.018377, +.025648] | +.012257 [+.010180, +.014385] |

All 20,719 ZL and 53,948 IT original decisions remain.
Both models preserve the smoothed exposure of each pair
and each recent sign's detailed stopping margin. The
shared fit uses a common preceding-sign margin across the
cells. The separate fit preserves that margin within each
cell. Each witness has five shared tables and 105 separate
tables, all within 10⁻¹² relative margin error.

The audit used alternate table assembly, scaling order,
count subtraction and rational baseline probabilities.
It reproduced every E1473 line identity, support digest
and saved age-and-role-specific gain. Six derived TRAIN
passes closed. Producer 12.62 seconds and auditor 13.56
seconds. This result concerns the two literal versions of
the manuscript and their reused TRAIN groups. No historical
sign or language is identified.

## Next decision

Screen whether the shared preceding-sign effects transfer
between the two transcriptions. Keep the target witness's
own age/role/recent-sign baseline and calibrate the odds to
its own off-fold recent-sign stop margins. Compare adding
an effect learned from the other witness with adding the
effect learned from the target witness or using one sign
alone. Require common support and exclude the scoring
physical groups from both fits. The comparison addresses
transcription sensitivity, with the two readings still
related evidence from the same manuscript.

[Protocol](../experiments/E1474_SHARED_STOP_SIGN_PROTOCOL.md) · Closure
