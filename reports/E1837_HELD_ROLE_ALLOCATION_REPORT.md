# E1837 — Held role forecasts fall short of the joint criterion

## In plain language

We gave each model the actual words on a page, their
widths and the number of slots of each role. The models
had to predict how the words were divided among roles.
One used even weights, another learned leading and
trailing marks, and the third also learned exact word
preferences. We scored the complete assignments and
sampled new assignments to check exact repeats.

The lexical model scored best at the point estimate in
both readings. Its advantage over the mark model was
smaller than the required margin. It also predicted too
many cross-role repeats in ZL. The joint evidence does
not establish that this model explains how words enter
the roles. Next test a more transferable prediction.
Can the inside of a word predict its role when the exact
spelling is absent from fitting and edge signs are known?

## Frozen evidence

**UNRESOLVED_HELD_ROLE_ALLOCATION**. All support gates
pass. ZL includes 5,000 words in 43 groups, with 507
informative cells and 3,474 informative occurrences.
IT includes 12,676 words in 45 groups, with 934 cells
and 10,327 occurrences. Gains are equal-group bits per
original word, with all deterministic cells included.

| Reading | Lexical − marks | Lexical − uniform | Marks − uniform |
| --- | ---: | ---: | ---: |
| ZL | +.006874 [+.002082,+.012142] | +.012711 [+.004856,+.020959] | +.005837 [−.002212,+.013288] |
| IT | +.012215 [+.007994,+.016759] | +.018903 [+.012061,+.025690] | +.006688 [+.001681,+.012278] |

The required gain is .015 against both comparators
through all deletions. Only IT lexical versus uniform
passes that individual criterion. The observed exact
cross-role rate is .010271 ZL and .012038 IT. The 39
lexical placement draws have median .011874 in ZL and
.012568 in IT. Their respective ranges are
[.011024,.012695] and [.012000,.013280]. Lexical passes
this calibration in IT only. Uniform and marks miss in
both readings. The page stock, paired widths, spelling
classes and slot totals remain supplied. These are
conditional assignments and do not predict the words,
historical language or meaning.

## Audit and closure

**AUDIT_PASS**, maximum delta 3.47e−18. Both paths agree
on 432,513 coefficient states, exact probabilities and
placement fingerprints. Producer 18.27 seconds and
auditor 20.66 seconds, under 100 MB. Both exact E008
TRAIN passes closed. No raw, protected, images or outside
data. Freeze `dab748dc19f48b21614f1aa184867854932476ec`.
[Protocol](../experiments/E1837_HELD_ROLE_ALLOCATION_PROTOCOL.md)
and closure.
