# E1476 — Recalibration explains most of the shared stopping gain

4 November 2026, cycle 80 block 4. `CALIBRATION_DOMINANT`,
independent `AUDIT_PASS`. Frozen in `b063ade82d`.

## Plain-language account

An earlier forecast improved when it added a preceding-sign
effect. That forecast also changed the fitting stopping rates
used by the simpler comparison. We asked how much of the gain
comes from updating those rates alone. The new comparison
retains the earlier model's rates for age, line role and
recent sign, with no preceding-sign effect at scoring time.
It evaluates every originally supported decision.

Recalibration accounts for about 94% of the earlier gain in
ZL and 92% in IT. The remaining gains from the preceding-sign
offsets are positive in both transcriptions, with intervals
inside the preset small-effect band. This changes the reading
of E1474. Its large improvement over the earlier baseline
mostly reflects fitting the overall stopping rate more closely.
The result falls short of an intermediate breakthrough.

## Frozen results

Equal-group bits per original decision, with paired 95%
resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Recalibrated minus original one sign | +.019004 [+.015569, +.022201] | +.010263 [+.008259, +.012214] |
| Shared offsets minus recalibrated | +.001107 [+.000345, +.001972] | +.000836 [+.000488, +.001175] |
| Shared offsets minus original one sign | +.020112 [+.017084, +.023025] | +.011099 [+.009032, +.013053] |

The percentage is the ratio of the recalibration mean to the
saved total gain, within this exact score decomposition. The
baseline matches the smoothed fitting margin for the recent
sign, age and role. Algebraically it reduces the weight of
the age-and-role prior from 16 to 256k/(N+16+16k), where N is
the number of fitting visits and k is the number of observed
preceding signs in that column. At query time it needs no
preceding sign. There are 1,649/1,769 calibrated fitting columns.

All 20,719 ZL and 53,948 IT decisions and the original line
scores remain. The audit checked explicit pseudo-row sums
against the formula, matched every event and support digest,
and reproduced the additive score decomposition. The old
offset model was taken from its saved scores. Six derived
TRAIN passes closed. Producer 1.29 seconds, auditor 1.42
seconds. This is model attribution in reused transcriptions,
with no historical stopping or language inference.

## Next decision

Close the offset-attribution branch. Screen a different
mechanism based on revisiting signs earlier in the same word.
A stopping rule driven only by the latest two signs, current
age and line role predicts no gain from knowing whether the
most recent sign occurred earlier. A revisit-sensitive rule
predicts a gain. Compare it with the same cue about the
preceding sign, using the same past positions for both.
Match the detailed fitting stop margins so recalibration
cannot provide the gain. E1413 predicts terminal glyph
identity from prior addresses, a different outcome.

[Protocol](../experiments/E1476_STOP_GAIN_ATTRIBUTION_PROTOCOL.md) · Closure
