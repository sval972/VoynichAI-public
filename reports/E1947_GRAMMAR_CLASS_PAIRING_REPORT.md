# E1947 - Grammar class accounts for most of the learned pairing gain

## In plain language

The previous study predicted how the word pieces actually used on
each page fit together. A model using complete pieces did better
than a model using only the two signs at the join. Here we measured
how much of that gain came from predicting whether the combined
spelling belonged to a class defined by the existing word grammar.

Most of the gain came from predicting the class. When we gave
both models the actual class and asked them to choose among words
in it, remaining gains were within the predeclared tolerance in
three of the four comparisons. The fourth, IT with tails fixed,
has a positive estimate below the practical threshold and a range
that extends above it. The joint verdict stays open.

Giving the sign model the correct class is an optimistic upper
bound for changes that only shift class probabilities. The richer
model falls short of this bound throughout. The next step is to
learn the class preferences away from the page being scored and
see how much they recover without that answer.

## Frozen assignment scores

Bits per original word slot, equal physical-group weighting.
Intervals describe 2,000 fixed-score group draws. Classes are
outside source alphabet/length, inside that support but rejected
by the combination rules, and accepted.

| Witness and fixed side | BOTH gain | Class contribution | Within-class contribution and range | Class-only upper bound |
|---|---:|---:|---:|---:|
| ZL heads | +.02814 | +.02886 | −.00072 [−.01222,.00997] | +.12705 |
| ZL tails | +.03593 | +.03260 | +.00333 [−.00717,.01444] | +.10887 |
| IT heads | +.04438 | +.04470 | −.00031 [−.01281,.01159] | +.14360 |
| IT tails | +.05876 | +.04181 | +.01695 [.00453,.02926] | +.13955 |

The class contribution is positive in all four panels with
means and deletions above .02 and ranges above zero. It
accounts for 71% to just over 100% of the point gains. The
within-class contribution is slightly negative in the latter
cases. No panel meets the frozen positive within-class
criterion. The accepted-only contribution has the same
mixed conclusion. The full model trails the class-only
upper bound by .07294–.09922 bits per slot. The bound
receives the actual class so these are not attainable
forecast scores by a fitted class model.

All within-class support gates pass with 3,546–10,834
informative slots and 41–44 groups per panel. Across both
orientations the class counts are 18/225/5,439 ZL and
33/681/13,537 IT in the order above. Out-of-alphabet and
grammar-rejected words retain positive scores and remain
in the denominator. Result GRAMMAR_CLASS_PAIRING_OPEN.

## Verification and next step

Freeze ca1f863439a8a63de74a19bc8cc2084c649e5007.
All 366 literal panel-page input stocks and both raw scores
are exact E1946 matches after storage rounding. The between-
and within-class components sum to the total. Both native
archives are byte-identical; local phases took 10.00 and
13.70 seconds below 101 MiB. Two exact E008 TRAIN and two
compiled E1495 DFA passes consumed and closed. No external
source page, examples, published frequencies, raw text,
images or protected data inspected.

The fixed grammar already incorporates manuscript knowledge.
Inputs include both actual fragment inventories and line
geometry. The calculation supplies no physical boundary,
decipherment, language or certified intermediate breakthrough.
Next compare equally small off-fold class adjustments based
on the source alphabet alone and on the combination grammar,
then reassess their jointly generated repeat and novelty rates.
[Protocol](../experiments/E1947_GRAMMAR_CLASS_PAIRING_PROTOCOL.md) |
Closure.
