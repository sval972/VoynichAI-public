# E1459 — A redraw does not establish a changing q profile

4 November 2026, cycle 77 block 5. `UNRESOLVED`, independent
`AUDIT_PASS`. Registered in `57f196257f`.

## Plain-language account

We tested whether a line of Voynich text is better predicted
if its tendency to start words with the sign q can change
partway through. The comparison took each word's length,
second sign, positional half and the previous word's ending
into account. All three models gave each position the same
individual probability of q. They differed in whether they
linked the positions through a shared profile, allowed one
redraw of that profile, or predicted each position separately.

The model that could redraw scored slightly better than a
single profile. Its gain over independent predictions was
near zero in both transcriptions. Neither profile model
cleared the registered joint criterion. This leaves the
timing of q-profile changes unresolved under the tested law.
A direct local interaction could give a different result.
The next candidate compares attraction and avoidance at
immediately adjacent positions with the same individual
probabilities as the independent forecast.

## Frozen results

Equal physical-group bits per scored q-onset target, with
paired 95% resampling intervals.

| Contrast | ZL EVA | IT EVA |
| --- | ---: | ---: |
| Redraw minus persistent | +.005072 [−.000325, +.014988] | +.001265 [+.000122, +.003025] |
| Redraw minus independent | −.000557 [−.002393, +.000647] | +.000097 [−.000766, +.000838] |
| Persistent minus independent | −.005629 [−.016074, +.000426] | −.001168 [−.003264, +.000433] |

Both witnesses pass the support gate. ZL retains 541 of 682
lines, with 3,951 scored positions, 849 q onsets, 40 groups
and 2,349 candidate gaps. IT retains 1,345 of 1,575 lines,
with 10,448 scored positions, 1,933 q onsets, 42 groups and
6,458 candidate gaps. Held-out groups never contribute to
their own probability tables. Training uses the other folds,
including eligible positions on short lines. The held-out
groups are part of reused TRAIN evidence.

The owned fixture enumerated every binary sequence, verified
normalization and matching marginals, and tested that two
physical gaps inducing the same split are counted separately.
The log-space prefix/suffix producer and exact rational audit
agree on all slot probabilities, line scores, support and
group summaries within the frozen tolerance. Four derived
TRAIN passes closed. Producer 0.64 seconds, auditor 2.38
seconds. No protected data were used.

This comparison concerns a binary transcription sign at a
supplied set of positions and two fixed profile strengths.
The related witness results do not establish a historical
writing rule, language, reading or intermediate breakthrough.

[Protocol](../experiments/E1459_WITHIN_LINE_Q_PROFILE_PROTOCOL.md) · Closure
