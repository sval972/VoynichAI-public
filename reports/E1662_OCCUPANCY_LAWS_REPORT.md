# E1662 — Better zero-count forecasts leave the stretch model incomplete

## In plain language

Many Voynich words contain neither of the typed signs i and e. We
compared two explanations using held-out TRAIN folds. One gives each
word a gradually varying chance of having those signs. The other
includes a separate state in which neither sign can appear. Both used
only word length and position class to make predictions.

Both better predicted how many words lacked i/e than the earlier
count table. They gave very similar count scores. In one transcription
both scored below the earlier table overall. All three models missed
the full stretch rates after applying the same arrangement rule.
In particular, the new count models still made too many words with
multiple stretches. The next test will check whether the arrangement
rule also puts signs too close to word edges.

## Frozen evidence

UNRESOLVED_OCCUPANCY_LAW, AUDIT_PASS, maximum difference
1.478e−12. Freeze 7ef08b9c0e351411592fd39b3b16f0a0515546e7.
5,000 words in 43 ZL groups and 12,676 in 45 IT groups.

BETA minus SPIKE is −.00185 bits [−.00411,+.00054] in ZL
and −.00460 [−.00765,−.00175] in IT. Against CAT, BETA is
+.00537 [−.01871,+.03012] and −.02990 [−.05169,−.00911].
SPIKE is +.00721 [−.01761,+.03264] and −.02530
[−.04666,−.00447]. Neither new model meets the joint .02
preference. SPIKE gives the lowest zero-count Brier loss
in both views, with BETA close.

Observed zero stretch rates are 513.333 and 518.294 per 1,000.
CAT predicts 429.947 and 440.495. BETA predicts 473.872
and 470.318, SPIKE 476.102 and 472.211. Observed rates of
three or more are .259 and .273, compared with 9.674/7.512
for BETA and 9.751/7.648 for SPIKE. No model clears the full
rate panel. Neither latent explanation has a linguistic reading.

Two phase-matched derived TRAIN passes consumed and closed.
Both phases under two seconds and 103 MB. No E008, protected
data, raw, images, outside input or retries.
