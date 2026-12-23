# E1967 - Independent, line-only and page-shared word forecasts

## In plain language

We kept each familiar Voynich word's individual probability the
same. One model predicted every word independently. A second let
words share a preference inside a line. A third let separate lines
on the same page share that preference. The page model predicted
familiar spellings somewhat better and recovered some of the missing
repeats. It could not meet the required score and repeat-rate rules
in both transcriptions. It helped the most on repeats of spellings
that were absent from the donor lines. The next test will check
whether changing the strength of this sharing alone could make
both kinds of repeat comparison fit.

## Frozen evidence

**SHARED_WORD_PREFERENCES_OPEN**, byte-identical audit.
The local one-slot probabilities and candidate support are exactly
E1962's. LINE and PAGE also have the same joint probability for any
one line. Scores cover the entire familiar word vector in each held
parity. Word width, indexed role, actual familiar status and donor
identities on the other parity remain supplied.

| Witness | PAGE over independent, bits | PAGE over line-only, bits | Total repeat gap, independent to page | Donor-absent gap, independent to page |
| --- | ---: | ---: | ---: | ---: |
| ZL EVA | .02182 [−.00074,.04471] | .01505 [−.00264,.03432] | 10.059 to 5.254 | 5.061 to 1.454 |
| IT EVA | .03503 [.01617,.05669] | .02136 [.00467,.03980] | 5.972 to 1.882 | 2.034 to −.723 |

Scores are equal-group bits per familiar target with fixed 95%
ranges. IT beats independence but misses the minimum .02
PAGE-over-LINE deletion rule, with a minimum of .01764.
Neither positive score criterion passes in ZL. Repeat gaps
are equal-group observed minus expected per thousand different-line
familiar pairs. Positive means a shortage. The PAGE residuals fail
practical equivalence for total and donor-absent rates in both
witnesses. Donor-present excess remains 3.800 and 2.605.
LINE and independence have the same cross-line expectations.

The same-cell support is 15,084 pairs in 30 groups and 105,301
pairs in 42 groups, above the frozen 200 and 25 minima.
There are 3,732 and 11,104 familiar words in the held data.
Sharing a fixed distribution across lines raises repeats in the
registered role-width cells. It supplies no additional dependence
between different roles or widths.

## Verification and conclusion

All 183 original page records, 252 held parts, observed repeat
categories and population digests agree with E1962/E1963. The
independent complete-word scores and cross-line moments match
at stored precision. The invented complete joint normalization and exact cross-line
pair checks passed. Producer and auditor ran in
39.3 and 39.9 seconds, at about 98 MiB peak. Two exact E008
TRAIN passes close. No protected, raw, compiled grammar, image,
external or historical source opened.

The page-sharing point gains do not choose a production process
for the manuscript. They apply to selected familiar spellings
under supplied donor records and geometry. The stronger question
after this experiment is whether the allocation of its repeat
increase between donor-visible and donor-absent identities can be
fixed by a single change in sharing strength.

[Protocol](../experiments/E1967_SHARED_WORD_PREFERENCES_PROTOCOL.md) |
Closure
