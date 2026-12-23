# E1399 — Learned length-order rules miss the fixed-transition comparison

Cycle 65 block 4. `UNRESOLVED` in both representations.
Independent audit passed.

## Plain-language account

We asked whether two rules could predict the observed order of word lengths
better than giving each compatible order equal weight. One rule learned from
the two previous lengths. The other learned from the previous length and
whether the target was early or late. All alternatives kept the same first
and last lengths and exact counts of neighboring length pairs. The models
learned on different manuscript groups from the ones they scored.

Neither rule passed the joint win criterion. The rule using two previous
lengths scored below equal weighting on average in both transcriptions and
both counting conventions. The position rule's ranges all crossed zero.
This limits the tested predictors and leaves other kinds of ordering open.
The next test can ask whether neighboring lines share a similar mix of short
and long words, given each line's word count and total glyph count.

## Frozen evidence

Values are equal-group gains in bits per mutable line and their paired
resampling ranges. All support gates passed.

| View and units | Mutable lines / groups | TRIGRAM minus UNIFORM | POSITION minus UNIFORM | TRIGRAM minus POSITION |
| --- | ---: | ---: | ---: | ---: |
| ZL literal | 255 / 28 | -.261491 [-.501286, -.059024] | -.083282 [-.170541, .012869] | -.178209 [-.457782, .054909] |
| IT literal | 733 / 39 | -.117032 [-.292712, .020280] | -.008081 [-.070040, .065810] | -.108952 [-.270849, .026510] |
| ZL grouped | 274 / 30 | -.140534 [-.257541, -.046130] | +.002696 [-.077902, .081776] | -.143231 [-.319200, .006508] |
| IT grouped | 707 / 36 | -.082615 [-.151266, -.015068] | -.025007 [-.055967, .007685] | -.057608 [-.129066, .009113] |

UNIFORM had the highest point score in both literal views, but the positional
comparison prevents a joint win. Some mutable classes have a fixed return
count and were outside E1398's primary comparison. Those classes enter here.
The test conditions on each line's actual adjacent length counts and neither
predicts those counts nor shows they are sufficient for full production. The
result falls short of an intermediate breakthrough and supports no reading.

## Verification and closure

The producer used stable log normalization and direct fitting-fold counts.
The auditor used exact rational normalization and subtracted each query fold
from the total. Both matched the original sequence classes and histograms,
including the earlier cap and unit exclusions. Four numeric archive passes
closed under `1fc1bd8043`.
