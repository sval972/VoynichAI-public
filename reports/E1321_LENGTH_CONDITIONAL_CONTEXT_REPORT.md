# E1321 — Context improves spelling prediction at exact word lengths

4 November 2026. Cycle 50 block 1. Freeze `d438580356`.
Outcome `CONTEXT_ADVANTAGE_AT_EXACT_LENGTHS`. Independent
`AUDIT_PASS`.

## Plain-language account

We asked whether differences in local sign context still
help predict spellings once every word length is supplied.
Both models use the same two profile classes. One allows
each class to have its own context rules. The other uses
shared context rules and changes only each sign's overall
weight. Both omit the first word by averaging over its
possible spellings.

The context profiles improved prediction by .051 bits per
tail sign in ZL and .062 in IT, with positive uncertainty
bounds in both. Those gains are close to the earlier result
that also scored the length patterns. The earlier advantage
therefore survives when these fixed models receive the
lengths. This constrains the tested constant sign-bias
explanation. Other mechanisms, the origin of the profiles,
and the meaning of the text remain open. The results use
previously studied TRAIN leaves and meet no intermediate
breakthrough standard.

Next qualify the exact length-conditioned comparison within
the standing reused-validation scope. The original E1151
five-fit mixture is the natural reference if it fits the
frozen computation budget. The test would integrate the
spelling and length probabilities separately before taking
their ratio, retaining the count law inside each mixture.

## Frozen evidence

| FULL minus EMISSION, bits per tail glyph | ZL mean [95% range] | IT mean [95% range] |
| --- | ---: | ---: |
| Spelling at exact lengths, primary | +.05086 [+.02767, +.07446] | +.06220 [+.04117, +.08387] |
| Joint spelling and lengths | +.05161 [+.02824, +.07515] | +.06456 [+.04393, +.08644] |
| Lengths alone | +.00075 [−.00062, +.00232] | +.00236 [+.00142, +.00340] |

Means weight the physical groups equally. Pooled conditional
gains are +.01507 and +.01793. The joint point values reproduce
E1150 before conditioning. The primary result clears the
.005-bit margin in both. All 2,257 lines and 88 witness-specific
groups remain. The score mixes the latent classes before
dividing by the probability of the observed lengths.

Twenty checks and both preflights passed. Producer 34.87
seconds and auditor 16.30 seconds. The two length recursions
and mixture paths agreed within tolerance. All 9,032 exact
TRAIN output file passes are closed. See [the protocol](../experiments/E1321_LENGTH_CONDITIONAL_CONTEXT_PROTOCOL.md)
and the exposure and closure record.
