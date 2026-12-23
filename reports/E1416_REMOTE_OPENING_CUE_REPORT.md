# E1416 — The first word's y ending did not improve later q forecasts

4 November 2026. Cycle 69 block 1. Freeze `8c39383b02`.
UNRESOLVED. Independent AUDIT_PASS.

## Plain-language account

We asked whether the first word's ending tells us anything about
whether later words start with `q`. The common forecast already
knew the preceding glyph, the target word's length and its broad
position in the line. We compared it with two forecasts that got
one extra cue each, whether the first or second word ended in `y`.

Both cues reduced the average score in both transcriptions. Neither
passed the registered gain criterion, and the ZL range was too wide
to establish a small gap for the first-word cue. This constrains the
tested forecasts. It leaves open whether some other feature or an
unobserved state persists through a line.

The next candidate can ask whether later `q` openings are coupled
within a line even when models have identical probabilities for each
word considered by itself. That would test a shared state directly
without requiring the first word's ending to reveal it.

## Evidence

Scores are equal-physical-group bits per target with paired
resampling ranges. Positive scores favor the named numerator.

| Witness | Scored targets | First minus base | Second minus base | First minus second |
|---|---:|---:|---:|---:|
| ZL | 2,979 | −.010808 [−.025267, .001983] | −.002717 [−.014160, .007942] | −.008091 [−.021440, .005242] |
| IT | 7,992 | −.003993 [−.008120, .000286] | −.002667 [−.007991, .003086] | −.001326 [−.007853, .004567] |

Both support gates passed. ZL had 2,419 well-supported targets
in 41 groups, and IT had 7,266 in 45. The estimates include sparse
targets. The two cue fits have the same nominal capacity and share
the same local forecast as their fallback. The result is conditional
on supplied lengths and boundaries and says nothing directly about
how the words were chosen. It falls short of an intermediate
breakthrough.

## Verification

Direct off-fold fitting and subtractive counts with rational
forecasts agreed. Source-free tests checked target roles,
normalization, fold isolation and the registered near-zero group
rule. All 2,257 line identities and 10,971 targets are retained.
Four exact derived TRAIN frame passes are closed.
