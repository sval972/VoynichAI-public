# E1950 - Grammar helps predict missing halves without the actual stock

## In plain language

Earlier models knew the complete set of word pieces available
on each page. Here the models had to supply those pieces.
They still knew one actual half of every word, its length
and its position within the line. They learned how to fill in
the missing halves from other groups. Every possible half at
the required length had a positive probability.

The full grammar predicted the missing halves substantially
better than an equally small model using just the listed
characters and lengths. It also generated fewer unfamiliar
words in expectation and brought the repeat rate closer to
the manuscript. The models still missed both rate criteria.
The grammar can predict some of the missing spelling
information without the actual page stock. It leaves
substantial spelling and recurrence effects unexplained.

## Frozen evidence

Score gains are bits per original slot. Exact gaps are observed
minus expected per thousand cross-line opportunities. Unfamiliar
excess is expected minus observed per thousand original word
slots, using the other-fold vocabulary. Expectations use the
independent slot laws and exact finite probabilities.

| Witness and fixed half | Grammar over alphabet [group range] | Exact gap, alphabet → grammar | Unfamiliar excess, alphabet → grammar |
|---|---:|---:|---:|
| ZL heads | +.27753 [.22567,.33031] | 3.152 → 2.326 | 141.353 → 53.506 |
| ZL tails | +.29984 [.25847,.34242] | 3.788 → 3.103 | 158.126 → 64.699 |
| IT heads | +.17473 [.14945,.20079] | 2.531 → 1.952 | 112.702 → 43.618 |
| IT tails | +.18707 [.16377,.21068] | 3.412 → 2.922 | 116.456 → 47.521 |

All means and deletions clear the .02 score criterion and
all lower endpoints are above zero. Alphabet is practically
equivalent to the sign-only JOIN model despite markedly higher
candidate variation than in E1948. The conjunction of exact
repeat and unfamiliarity rates fails in all four panels.
Observed repeat rates are 7.476 ZL and 7.555 IT. Unfamiliar
rates are 284.730 ZL and 233.803 IT. Between 637 and 1,173
actual moving fragments per panel were absent from their
off-fold width-and-role occurrence counts and remained scored.
Frozen outcome OPEN_MOVING_HALF_SCORE_ONLY. These scores
condition on a different event from stock-supplied assignment,
so the absolute gain sizes answer different questions.

## Audit and next question

Freeze c61e6d27f96f630fb25d731fbd50c3655d35d1c6.
All 366 original literal panel-pages agree with E1948
in stock identity, original counts and denominators. The
independent exact paths produce byte-identical results.
Local phases took 19.05 and 24.84 seconds below 161 MiB.
Four exact TRAIN and compiled DFA passes are closed.
No raw transcription, original image, external grammar
body or protected material was accessed.

The laws still use the actual fixed half and recorded word
geometry. The grammar was originally informed by the
manuscript, the witnesses are correlated and TRAIN is reused.
No historical unit, language, meaning or certified intermediate
breakthrough. A dependence that preserves these one-slot
probabilities preserves their unfamiliar rates exactly. Next
test whether remembering complete words across other groups
improves the one-slot probabilities and both rates, against
a matched memory that knows only the fixed join sign.
[Protocol](../experiments/E1950_OPEN_MOVING_HALF_PROTOCOL.md) |
Closure.
