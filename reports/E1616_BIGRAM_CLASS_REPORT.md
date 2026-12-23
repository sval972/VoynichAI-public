_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1616 — Adjacent sign counts leave some predictable word order

## In plain language

We made alternative spellings from each word by rearranging its signs
while keeping every adjacent pair, including repetitions, and the first
and last signs. A model using only those pair counts has to give each
alternative the same odds. One rival learned where a pair usually falls
in a word. The other learned which sign usually follows a two-sign run.

The two-sign-run model beat equal odds across all movable words in both
recordings. It also beat the position model in the IT reading, including
classes where no possible spelling was seen in training. The ZL reading
left both comparisons uncertain in the unseen classes. The audit
reproduced the results and the registered overall choice remains unresolved.
Most words have no legal alternative. This test isolates an order
constraint on the minority with multiple spellings and cannot decide
how the whole manuscript was written. Park this contest and seek an
independent observation that could distinguish spelling mechanisms.

## Frozen results

`UNRESOLVED_WITHIN_BIGRAM_CLASS_ORDER`, `AUDIT_PASS`, freeze
`a7264c07191e550cf462627e441fc6dc910a1a91`. The stationary first-order
tie holds exactly for every complete class. Both support gates pass.
ZL has 186 mobile words in 35 groups, including 106 unseen in 32.
IT has 468 mobile words in 41 groups, including 234 unseen in 39.
Immobile counts are 3,222 and 7,733. No class exceeded 128 spellings.
The length/alphabet exclusions are 1,592 and 4,475.

| View and cohort | CHAIN − UNIFORM | POSITION − UNIFORM | CHAIN − POSITION |
| --- | ---: | ---: | ---: |
| ZL all | +.372143 [.150331,.559595] | +.355212 [.111399,.552871] | +.016931 [−.080307,.120693] |
| IT all | +.489586 [.359747,.621450] | +.290373 [.035703,.510007] | +.199213 [.027844,.402698] |
| ZL unseen class | +.115495 [−.137010,.341963] | +.065652 [−.193873,.295924] | +.049843 [−.091817,.183279] |
| IT unseen class | +.245102 [.050061,.417811] | −.047675 [−.347954,.205909] | +.292776 [.072256,.544711] |

Numbers are equal-group gains in bits per query and descriptive 95% ranges.
The all-classes contrast with UNIFORM is informative about the conditional
adequacy of the supplied stationary first-order reference on this TRAIN
cohort. It is not a complete word model or the joint unseen result.
Repeated recorded words, contextual heterogeneity, transcription conventions
and the restricted movable cohort remain relevant. No physical alphabet,
language, meaning or certified intermediate breakthrough.

The complete audit agrees on all rational probabilities, menus, identities
and support. Maximum numerical difference 2.776e-16. Producer 4.02 s and
auditor 3.21 s below 103 MB. Two exact TRAIN passes consumed and closed.
