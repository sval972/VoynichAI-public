# E1475 — Transferred stopping effects yield a small gain after calibration

4 November 2026, cycle 80 block 3. `UNRESOLVED`, independent
`AUDIT_PASS`. Frozen in `759db7caf9`.

## Plain-language account

We moved the fitted effect of the preceding sign from one
transcription to the other. Each forecast still used the
target transcription's own fitting rates for age, line role
and the most recent sign. The comparison gave all forecasts
the same average chance of stopping in each fitting context.
It tested whether the preceding sign improves prediction
after that calibration.

The transferred effect helped slightly in both directions.
The gains fell short of the preset threshold. The target's
own effect also gave a small gain over this baseline. This
makes the change in baseline important when interpreting the
larger gain in the earlier study. The next test will isolate
that change on the original full target set. No intermediate
breakthrough follows from this transfer result.

## Frozen results

Equal-group bits per common decision, with paired 95%
resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Transferred effect minus calibrated baseline | +.001217 [+.000521, +.002046] | +.000671 [+.000338, +.001049] |
| Own effect minus calibrated baseline | +.001119 [+.000350, +.002115] | +.000836 [+.000493, +.001193] |
| Own minus transferred | −.000097 [−.000369, +.000185] | +.000165 [+.000036, +.000284] |

The common-support gates passed. ZL scored 20,288 of its
20,719 earlier decisions, including 4,438 stops, in all 43
groups. IT scored 52,771 of 53,948, including 12,959 stops,
in all 45 groups. Each evaluated fitting column used only
preceding signs connected to the reference sign in both
fits. Both transfer gains have positive intervals but miss
.005. The own-versus-transfer ranges are within ±.005,
and the required transfer gain prevents a sufficiency verdict.

The audit reproduced the original E1474 shared-versus-one
line scores, recovered connected offsets by least squares,
and verified the new target margins within 4.5 × 10⁻¹⁶.
Six derived TRAIN passes closed. Producer 11.88 seconds,
auditor 12.70 seconds. Both witnesses come from the same
manuscript. No independent historical or language evidence
is established.

## Next decision

Decompose the earlier shared-versus-one gain on every
original E1474 target. Compare the original one-sign law
with a no-offset law that matches the smoothed recent-sign
stop margin used by E1474. The difference measures the
effect of recalibrating that baseline. Subtract it from the
saved shared-versus-one score to obtain the remaining offset
gain. Use the same complete support so that selection into
the transfer mask cannot explain the result. This is an
attribution check on fixed forecasts, without another fit
or expansion of scope.

[Protocol](../experiments/E1475_STOP_SIGN_WITNESS_TRANSFER_PROTOCOL.md) · Closure
