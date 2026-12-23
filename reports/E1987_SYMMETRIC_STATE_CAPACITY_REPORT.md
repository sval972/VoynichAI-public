# E1987 - Balanced shared spelling shifts are too weak at the fixed probabilities

## In plain language

A shared vocabulary can vary in a balanced way. A preference
that increases some spellings in one state can decrease them
by the same amount in another. That keeps the three-word
effect small. It also limits how far the probabilities can
move without going below zero. We calculated the most exact
repetition any such balanced state could explain. The
Voynich pair excess is larger in both transcriptions, even
when different line roles can shift differently.

## Frozen evidence

**COMMON_EXCLUDED_ROLE_SPECIFIC_EXCLUDED** with exact
independent audit. The tests use the existing numeric
results in two distinct populations. Units are incidences
per thousand pair opportunities with equal group weights.

| Scope | Witness | Observed | Generous ceiling | Excess [95% group range] |
| --- | --- | ---: | ---: | ---: |
| Centered pair on three-line opportunities | ZL EVA | 6.030 | .504 | +5.525 [2.631,8.559] |
| Centered pair on three-line opportunities | IT EVA | 6.152 | .586 | +5.566 [3.806,7.719] |
| Exact equality across different roles | ZL EVA | 13.472 | 5.086 | +8.386 [1.091,20.145] |
| Exact equality across different roles | IT EVA | 8.545 | 5.301 | +3.244 [.864,5.905] |

The smallest group-deletion excesses are 4.675/5.029
for the common shifts and 3.607/2.614 for the role-specific
states. All pass the frozen margin of one. The common
panel retains 1,971,440/39,207,472 triple opportunities in
28/38 groups. The broader panel retains 30,633/220,169
different-role pairs in 30/42 groups. The broader
substitution, indel and combined diagnostics do not pass
a joint ceiling-exceedance conclusion. Exact equality is
the decisive necessary condition.

## Verification and limits

Freeze 17895b21ee. Both archives are byte-identical.
Four exact new numeric passes close, one per file per
phase. Producer .17 and auditor .31 seconds, peak about
53 MiB. Final accounting uses only these new results
and their receipts. Neither earlier source received any
additional read beyond its two registered passes. No
native corpus, protected, raw, images or outside input.

The upper limits condition on the fixed local word laws.
More general asymmetric shared states can still have
small aggregate skew. Direct cross-role dependence and
different single-word marginal laws remain possible.
The probabilities concern typed familiar words under
supplied roles and donor examples. There is no historical
mechanism, language or meaning determination. Next compare
explicit cross-role copy and edit couplings prospectively
on held groups at matched equality probability.

[Protocol](../experiments/E1987_SYMMETRIC_STATE_CAPACITY_PROTOCOL.md) |
Closure
