# E1477 — Earlier sign recurrence leaves stopping unresolved

4 November 2026, cycle 80 block 5. `UNRESOLVED`, independent
`AUDIT_PASS`. Frozen in `09deda0562`.

## Plain-language account

We asked whether a word is more likely to end when a sign
has appeared earlier in that word. All three forecasts
knew the word's current age, line role and last two signs.
One added a flag for whether the latest sign appeared in
the earlier prefix. The other added the same flag for the
preceding sign. The forecasts kept exactly the same average
fitting stopping rate in each context.

Neither flag improved prediction by the preset amount in
both transcriptions. In IT the fitted current-sign cue
associated a repeat with a roughly two-percentage-point
drop in stopping probability. That association did not
improve prediction on the other folds. It remains a fitted
diagnostic. The comparison leaves revisit-sensitive stopping
open and falls short of an intermediate breakthrough.

## Frozen results

Equal-group bits per supported decision with paired 95%
resampling intervals.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Latest-sign repeat minus baseline | −.000853 [−.007077, +.004001] | −.001300 [−.003993, +.001110] |
| Preceding-sign repeat minus baseline | +.004031 [+.000660, +.008114] | −.000610 [−.003158, +.002113] |
| Latest minus preceding | −.004884 [−.012920, +.001496] | −.000690 [−.004668, +.002890] |

Both support gates passed. There are 1,702 of 18,362 ZL
and 10,791 of 44,211 IT eligible decisions on common
support, in 42/45 groups. They include 506/5,139 stops
and 1,196/5,652 continuations. The flags disagree on
271/2,463 decisions across 36/44 groups. No directional
or small-gap rule passed. The fitted current-sign repeat
shift was +.000407 ZL [−.005759, +.006050] and −.019666
IT [−.023987, −.015445] in stop probability. These fitted
shifts are descriptive and do not substitute for scores.

The audit reproduced all line identities, recurrence and
support digests, and group summaries. It checked exact
rational equality of the fitting margins. Four derived
TRAIN passes closed. Producer 1.64 seconds, auditor 1.79
seconds. The source describes reused transcription signs
and does not establish a historical stopping rule or meaning.

## Next decision

Park same-word recurrence cues. Screen whether the next
literal sign helps locate a stop after the last two signs,
age and line role are supplied, using the second upcoming
sign as a matched comparison. A joint junction law can
predict an advantage from immediate future spelling. A
separate law in which next-sign identity is conditionally
independent of stopping predicts no gain. Use the same
within-line positions for all rivals and exclude q from
both future slots to avoid relying on the known q cue.
Keep fitting margins fixed and check the exact scope
against earlier whole-mask studies before freezing. This
would assess predictive dependence, without deciding causal
order or which transcription boundaries are physically true.

[Protocol](../experiments/E1477_STOP_REVISIT_CUES_PROTOCOL.md) · Closure
