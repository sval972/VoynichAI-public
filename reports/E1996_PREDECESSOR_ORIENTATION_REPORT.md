# E1996 — Including the previous word leaves the role-odds deficit

## In plain language

Earlier tests found that ordinary spelling probabilities predict
too strong a preference for assigning two related words to
particular line positions. We checked whether the models were
missing clues from the immediately preceding word. All forecasts
gave the same probabilities to word lengths. One ignored the
ending, one used the known y-to-q cue, and one used a broader
model of the next word's first two signs.

Adding that context did not reliably improve whole-word prediction.
All three forecasts still overstated the role preference. These
tested contexts do not explain the gap. A narrower next question
is whether any shared state whose choices each contain at most two
spelling variants could reproduce the balance of exact and near
matches. That comparison can use the already recorded counts.

## Frozen evidence

**PAIR_SCORE_OPEN.** Both views pass all support gates.
Bits saved per familiar word, equally weighted by group:

| Witness | QY − BASE | PAIR − BASE | PAIR − QY |
| --- | ---: | ---: | ---: |
| ZL EVA | +.00383 [−.01111, +.01982] | +.01268 [−.01320, +.03881] | +.00884 [−.01767, +.03486] |
| IT EVA | −.00423 [−.01508, +.00728] | −.00587 [−.03707, +.02413] | −.00165 [−.02894, +.02589] |

The required joint PAIR gain fails. The QY rule is normalized
within each candidate width to hold these width probabilities
fixed, whereas the E1720 gain uses a different complete law.

Observed minus expected signed role orientation per thousand
different-role opportunities:

| Witness | BASE | QY | PAIR |
| --- | ---: | ---: | ---: |
| ZL EVA | −10.999 | −11.367 | −10.987 [−24.488, −1.948] |
| IT EVA | −7.581 | −7.777 | −7.675 [−11.461, −3.870] |

All six deficits pass the negative rule and all group deletions.
The exact original word counts and categories reproduce. There
are 3,732/11,104 familiar slots, 3,108/9,192 changed-law slots in
30/42 groups, and 30,633/220,169 different-role opportunities.
The longer predecessor context is available at 3,204/9,390 slots.
No observed near-pair odds denominator is missing.

## Verification and limits

Exact byte-identical AUDIT_PASS at SHA256
`ce56150c1c77f0fc9f06f4e578dffa4db531faee7b2405c69fecdda2b2defbe5`.
The native phases take 301.70/302.60 seconds and close two exact
strict TRAIN passes. Reconstruct grouped orientation and all
event denominators from the new outputs and verify the journals
with zero input rereads. Two initial invented failures, one
overstated prior effect and one insufficiently varied fixture,
preceded the final source-free qualification.

Per-word forecasts condition on actual prior context, and role
odds additionally condition on a supplied unordered edit pair.
This does not establish an adequate complete generator or a
causal direction. No language or intermediate breakthrough claim.

[Protocol](../experiments/E1996_PREDECESSOR_ORIENTATION_PROTOCOL.md) |
Closure
