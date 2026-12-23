# E1284 — An edge preference did not reliably improve single-change predictions

## Plain language

We looked at adjacent words of equal length that differ by
exactly one glyph. For each pair, we asked where a spelling
model would expect the change, after considering every possible
single substitution. Then we tried giving extra weight to edge
changes or to interior changes.

Favoring the interior made predictions worse in both
transcriptions. Favoring edges did better than the interior
rule on average, but it did not reliably improve on the
unadjusted spelling model. That model already expects many
single changes at word edges. The result leaves the tested
edge preference unresolved and disfavors the fixed extra
interior weight.

This test supplied the fact that the words differ by one
glyph. It does not measure how often such pairs occur or
whether one word was produced from the other.

## Frozen evidence

Freeze `60217d5f1a`. `UNRESOLVED`, independent `AUDIT_PASS`.
Both gates passed. ZL had 79 eligible pairs across 26 groups
and IT had 165 across 34 groups.

| Position | ZL observed / expected | IT observed / expected |
| --- | ---: | ---: |
| First | 30 / 26.98 | 63 / 58.85 |
| Last | 19 / 14.86 | 32 / 28.58 |
| Interior | 30 / 37.17 | 70 / 77.57 |

Expected counts are sums of BASE probabilities, descriptive
and not the equal-group decision statistic.

| Contrast, bits per case | ZL mean [95% group range] | IT mean [95% group range] |
| --- | ---: | ---: |
| EDGE minus INNER | +.20374 [+.02924, +.40019] | +.10150 [−.04976, +.26500] |
| EDGE minus BASE | +.06184 [−.02603, +.16008] | +.01282 [−.06317, +.09285] |
| INNER minus BASE | −.14189 [−.24032, −.05295] | −.08869 [−.17053, −.01360] |

No law clears the joint .02-bit and sign rule against both
rivals. The two INNER losses have negative ranges. The fixed
double weights apply only within a selected same-length,
single-substitution set. The related TRAIN views and supplied
donor and length prevent generalizing to copying or morphology.
No language, reading or intermediate breakthrough follows.

Four owned checks and both metadata preflights passed.
Four derived TRAIN frame and eight numeric passes closed.
Producer 4.26 seconds and auditor 4.73. Close the exact
single-substitution comparison. A distinct next candidate
tests whether two substitutions tend to be contiguous after
the same stopped-word model accounts for candidate spelling.
See [protocol](../experiments/E1284_SUBSTITUTION_POSITION_PROTOCOL.md)
and closure.
