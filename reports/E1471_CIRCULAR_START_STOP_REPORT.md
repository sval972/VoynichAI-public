# E1471 — Stopping cues locate the circular break better than starts

4 November 2026, cycle 79 block 5. `STOP_BETTER`, independent
`AUDIT_PASS`. Frozen in `442d94053c`.

## Plain-language account

We compared two clues to where a circular spelling starts
and ends. One uses the chance of seeing its first two
signs at the beginning of a word. The other uses the chance
that a word stops after its final two signs. The fit used
interior words from other manuscript groups, as before.
The comparison used exactly the same unfamiliar circular
spellings and all their possible starting points.

Stopping cues scored better than starting cues in both
transcriptions. Combining the cues clearly helped compared
with starts alone. The combined score's difference from
stopping alone was uncertain. The uncertainty was too large
to establish that stopping is sufficient. The result locates
predictive information in the fitted law and falls short
of an intermediate breakthrough.

## Frozen evidence

Equal-group bits per unfamiliar final word, with paired
95% resampling ranges.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Start minus uniform | +.678 [+.237, +1.050] | +.299 [−.012, +.594] |
| Stop minus uniform | +1.330 [+1.058, +1.571] | +1.271 [+1.076, +1.482] |
| Edge product minus uniform | +1.407 [+.964, +1.751] | +1.182 [+.907, +1.438] |
| Stop minus start | +.653 [+.183, +1.161] | +.972 [+.601, +1.371] |
| Edge product minus start | +.729 [+.467, +.997] | +.882 [+.632, +1.174] |
| Edge product minus stop | +.076 [−.363, +.430] | −.089 [−.342, +.154] |

On the penultimate controls, stop over start is +1.709
ZL [+.937, +2.794] and +1.626 IT [+1.110, +2.152].
The additive first-to-end edge contrast on final words
splits into start +13.757/+12.322 and stop +5.241/+5.236.
For the opposite move it splits into +6.198/+5.301 and
+4.699/+4.739. These are contributions to the odds against
two particular moves. The primary forecasts above compare
the observed phase with all distinct rotations, which is
why those rankings differ.

The audit recovered all saved edge scores and both direct
versus move edge contrasts on 289/575 final and 177/315
penultimate words. It verified exact factor multiplication
and normalized predictions. Six derived TRAIN passes
closed. Producer 2.97 seconds, auditor 2.12 seconds. This
concerns reused transcriptions with circular order supplied.
No historical stopping mechanism, reading or sound value
is established.

## Next decision

Close the circular-phase factor branch. Screen a distinct
direct stopping test that hides completed word length.
Compare a forecast based on current age and line role,
one that also receives the most recent sign, and one
that also receives its predecessor. The models would
predict the actual stop or continue decision at each
eligible position. This separates a one-sign stopping
rule from a two-sign stopping rule in ordinary spelling,
instead of supplying the full circular order. Check
E1182's age test and E1187's role test before freezing.

[Protocol](../experiments/E1471_CIRCULAR_START_STOP_PROTOCOL.md) · Closure
