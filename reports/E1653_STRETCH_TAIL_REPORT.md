# E1653 — Adjacency predicts multiple-stretch masks better at a matched first split

## Plain-language account

We marked every word position occupied by i or e. Both
models agreed on how often these positions should form
one stretch. For the remaining words, one model gives
every extra stretch a constant odds factor. The other
treats every mask with multiple stretches alike.

The adjacency rule did better on the informative masks
in both transcriptions. This distinguishes the two rules
after the chance of one stretch is matched. Only four
and six masks in the two readings have three or more
stretches, and those observations remain in the test.
Neither rule matches the overall rates, so the result
concerns the conditional shape of multiple stretches.
Next test whether this specific advantage carries to
the authorized, previously used validation scope.

## Frozen evidence

| View | Informative masks / groups | Three or more | CHAIN minus ONE bits [range] |
| --- | ---: | ---: | ---: |
| ZL EVA | 84 / 23 | 4 | +.11204 [.05045,.17420] |
| IT EVA | 172 / 26 | 6 | +.20040 [.13402,.26428] |

Both gates pass. The primary cohort supplies the number
of occupied signs and the multiple-stretch event, then
scores complete conditional masks. Both comparisons clear
the .05 mean and positive-lower rules. On unfamiliar
literal forms, descriptive pooled gains are +.08646 on
68 masks and +.14640 on 123 masks. They have no separate
decision status. Whole-mask CHAIN gains over UNIFORM are
+.24457 and +.25506 bits, with ONE close at +.24262 and
+.25255. Those complete scores use the same learned
occupied-count distribution.

All models predict too few zero-stretch words. The observed
rates are 513.333/518.294 per 1,000, against the common
429.947/440.495. No law passes the broader geometry panel.
The conditional gain does not identify the writer's
mechanism, physical letters, language or meaning. No
certified intermediate breakthrough.

Producer 2.77 s and auditor 2.87 s, below 111 MB. All
exact masks and support agree. Maximum resample difference
1.111e-16. Two derived TRAIN passes closed. No E1652
partial, raw, protected, images or outside input.
[Protocol](../experiments/E1653_STRETCH_TAIL_PROTOCOL.md)
and closure.
