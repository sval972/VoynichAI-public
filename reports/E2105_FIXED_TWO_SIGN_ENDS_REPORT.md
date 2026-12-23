# E2105 — Longer literal context improves the middle after both ends are fixed

## In plain language

We gave two word models the first two signs, last two
signs, exact length and whether a word was familiar
from fitting. The models then had to predict the
entire missing middle. One model used one previous
sign. The other used two. The supplied ends and length
leave starting and stopping probabilities constant
within each set of possible spellings.

The extra sign improves the middle forecast in both
transcriptions, for both familiar and unfamiliar
words. Giving the first missing sign to both models
still leaves a clear advantage in predicting what
remains. This shows that the whole-word advantage
is not confined to selecting the word ends or
the first middle sign. Next test whether grouping
adjacent literal signs changes how much local history
the model needs.

## Frozen results

**LONGER_CONTEXT_INSIDE_FIXED_ENDS**. Condition on
exact typed width, two literal signs at each end,
original noninitial role and fitting membership.
The order-two and order-one laws give proper
probabilities within all such alternatives.
Known support is exactly the finite fitting stock.
Unfamiliar support subtracts that stock from the
complete set of possible unfilled middles. Both
starting constants and final STOP factors cancel.
Transitions from an unknown middle into a fixed
end may still inform the prediction.

The gain is order two minus order one in bits per
informative held word. The full middle score splits
exactly into the score of the first free sign and the
score of the remaining signs given that first free sign.
Remainder rows restrict to words where at least two
different continuations still exist after that first
free sign. Equal physical-group weighting, 2,000
paired resamples and all deletions. The sole OPEN
companion is ZL's first free sign for familiar words.

| Cohort | Words / groups | Full middle | First free sign | Remaining signs |
| --- | ---: | ---: | ---: | ---: |
| ZL All | 2807 / 43 | +0.4067 [+0.2758, +0.5313] POSITIVE | +0.1952 [+0.1052, +0.2820] POSITIVE | +0.2115 [+0.1253, +0.3053] POSITIVE |
| ZL Unfamiliar | 1118 / 43 | +0.4820 [+0.2934, +0.6602] POSITIVE | +0.2272 [+0.1181, +0.3373] POSITIVE | +0.2548 [+0.0725, +0.4059] POSITIVE |
| ZL Familiar | 1689 / 42 | +0.2747 [+0.0624, +0.4774] POSITIVE | +0.1240 [−0.0563, +0.2888] OPEN | +0.1507 [+0.0474, +0.2555] POSITIVE |
| ZL Variable remainder | 1463 / 42 | +0.8007 [+0.5940, +0.9915] POSITIVE | +0.4170 [+0.2720, +0.5815] POSITIVE | +0.3837 [+0.2017, +0.5428] POSITIVE |
| IT All | 6732 / 45 | +0.5156 [+0.3908, +0.6355] POSITIVE | +0.2678 [+0.1847, +0.3368] POSITIVE | +0.2478 [+0.1636, +0.3306] POSITIVE |
| IT Unfamiliar | 2235 / 45 | +0.8019 [+0.6629, +0.9528] POSITIVE | +0.3568 [+0.2785, +0.4377] POSITIVE | +0.4452 [+0.3066, +0.5960] POSITIVE |
| IT Familiar | 4497 / 45 | +0.2805 [+0.1281, +0.4153] POSITIVE | +0.1474 [+0.0433, +0.2458] POSITIVE | +0.1331 [+0.0535, +0.2181] POSITIVE |
| IT Variable remainder | 3445 / 45 | +0.9811 [+0.7989, +1.1812] POSITIVE | +0.5067 [+0.4003, +0.6148] POSITIVE | +0.4743 [+0.3277, +0.6272] POSITIVE |

Of 5,000/12,676 original noninitial words, 1,592/4,475
are too short and 601/1,469 have only one possible
spelling within the complete conditioning class.
Those counts remain in the census. The primary
2,807/6,732 words include 1,118/2,235 unfamiliar
spellings. There are 1,344/3,287 deterministic
remainders after supplying the first free sign.
They add exactly zero conditional remainder gain.

Holding actual edges and width answers a conditional
spelling question. The process that creates those ends,
word lengths, repetitions or meaning is still open.
The typed signs and adaptive correlated witnesses do
not independently establish physical units, a language
or an intermediate breakthrough.

## Verification and closure

Freeze `3c396a0659a71f194b0b7c557f6b443af1db5310`. Producer SHA256
`fb3a6ab4cbcbe4117ef796472415388a9a4a3eac4e333fdfaac6c99da412901a`. Exact finite alphabet enumeration
verifies both stocks, both dynamic directions, and
the full/first/remainder score split. The full invented
familiar cohort is unassessable. Its probability
calculations also pass the separate exhaustive known
stock control. Both current native phases and output-only
verification pass within 2.345e−13. Producer 5.506 s,
auditor 6.284 s, both under 136 MiB and
101,963 decoded bytes.
Both exact strict TRAIN passes close. No older result
body, raw, image, external or protected data access.

[Protocol](../experiments/E2105_FIXED_TWO_SIGN_ENDS_PROTOCOL.md) |
Closure
