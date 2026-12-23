# E1982 - A held final-width forecast does not explain terminal compensation

## In plain language

We built models that had to predict the final word's exact
length from the rest of the line. A baseline used other
final widths from comparable lines. The two alternatives
favored shorter or longer endings after a long interior.
They learned how strongly to do that from separate groups.
Neither predicted held endings better by the required
amount or reproduced the terminal association. This keeps
the earlier observation and gives little support to this
particular way of turning it into a production rule.

## Frozen evidence

**OPEN**, no forecast winner and no calibrated arm.
The four maps share 489 ZL and 1,357 IT held finals in
34 and 40 groups respectively. Every original line remains
in the ledger, including singleton page/count strata.

| View | Compensate over baseline, bits | Share over baseline, bits | Terminal residual baseline → compensation |
| --- | ---: | ---: | ---: |
| ZL EVA | −.00489 [−.01439,.00226] | 0 | −.16494 → −.15043 |
| ZL STA1 | 0 | +.00002 [−.01782,.01727] | −.08996 → −.08996 |
| IT EVA | −.00023 [−.00779,.00648] | 0 | −.19767 → −.16531 |
| IT STA1 | 0 | +.00458 [−.00811,.01757] | −.12176 → −.12176 |

The intervals are fixed group ranges. No comparison reaches
.02 bits per final. Each EVA fit puts the shared slope at
zero and each STA1 fit puts the compensating slope at zero.
The nonzero fits span −.352 to −.014 in ZL EVA, −.280 to
−.068 in IT EVA, +.150 to +.403 in ZL STA1 and +.257 to
+.393 in IT STA1. Positive fitted sign in STA1 and negative
observed compensation can coexist because the likelihood
weights conditional ranks, whereas the absolute check uses
linear covariance and observed ordinal dispersion.

No arm meets practical equivalence on held terminal
covariance. The shared arm worsens the STA1 residual
in both witnesses. Other-lines information and original
word count are supplied to all arms. This is conditional
prediction on adaptive TRAIN, with no line-generation,
physical width, spelling, language or meaning claim.

## Verification and next step

An invented-only exactness check identified an integer
division before rational conversion. The initial failure
is retained. The corrected law, two planted signed effects,
explicit conditional means and both owned paths passed before
freeze bb018aade3. Producer 24.86 s and auditor 28.09 s,
about 100 MiB peak. Two E008 strict TRAIN passes close.
Parsed archives agree on all values. Their original bytes
preserve opposite signed zeros in residuals, with identical
canonical content after zero normalization. Output and
receipt checks did not reread either input. No protected
data, image, raw source or historical file entered.

Park this rank-tilt law. Check whether the independently
feasible whole-word repeat and edit rates can even come
from groups of isolated pairs when all occurrences have
only one possible partner.

[Protocol](../experiments/E1982_HELD_FINAL_WIDTH_PROTOCOL.md) |
Closure
