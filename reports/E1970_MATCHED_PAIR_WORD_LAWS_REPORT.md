# E1970 - Held complete spellings at identical pair probabilities

## In plain language

We fitted sharing strengths from other manuscript groups, then
used them to predict groups left out of fitting. Both models
gave each word and every pair of words exactly the same
probabilities. They differed on longer sets of words. One
sometimes chose a single spelling for a whole category, and the
other let words share graded preferences. Fitting the strengths
brought the repeat rates closer at their central estimates.
The longer-sequence scores favored different models in the two
transcriptions. The frozen accuracy requirements were not met.
A useful next question is how much the prediction relies on
being told the target word's length.

## Frozen evidence

**MATCHED_PAIR_WORD_LAWS_OPEN**, exact audit. No fitted strength
was clipped. Donor-absent fits range from .06522 to .10292 in
ZL and .03595 to .05242 in IT. Donor-present fits range from
.17957 to .48579 in ZL and .11891 to .18677 in IT. All ten
outer fits used at least 19 separate eligible inner groups
per category, and none of their own held groups entered.

| Witness | Dirichlet over coin, bits | Dirichlet over independent, bits | Coin over independent, bits |
| --- | ---: | ---: | ---: |
| ZL EVA | −.00507 [−.03109,.02086] | −.02128 [−.05255,.01297] | −.01621 [−.02574,−.00493] |
| IT EVA | +.01697 [.00032,.03470] | +.01841 [−.00077,.03931] | +.00144 [−.00765,.01520] |

Scores are equal-group bits per familiar slot, with fixed 95%
ranges. IT's Dirichlet over coin comparison is positive in
range but misses the .02 point and deletion margins. The
opposite directions in ZL do not establish a winner either.
There are 2,528 informative slots in 29 ZL groups and 8,880
in 42 IT groups, satisfying the original requirement.

| Witness | Repeat gap, independent to pair-matched | Donor-absent gap, independent to pair-matched |
| --- | ---: | ---: |
| ZL EVA | 10.059 to −1.643 | 5.061 to −.402 |
| IT EVA | 5.972 to −.734 | 2.034 to −.040 |

Residuals are observed minus expected per thousand distinct-line
familiar pairs. A negative residual indicates overprediction.
The smaller point residuals miss equivalence once group ranges
and deletions are included. The two candidate mechanisms have the
same per-part expected rates, including every category-specific
term. Higher-order variation is the only distinction affecting
their observed full-vector scores once strengths are set.

## Verification and limits

All held totals reproduce the established frame, including
3,732/11,104 words, 99,015/730,204 pair opportunities, and
362/862 donor-absent repeats. The independently checked fold
receipts exclude the outer fold. The exact held archives match. Producer ran in 119.4 seconds,
auditor in 117.6 seconds, each at about 99 MiB peak.
Two E008 strict TRAIN passes close. No historical aggregate,
protected data, grammar file, raw material, image or external
source opened.

These are related observations from adaptive TRAIN. Both models
receive actual widths and positions, other-fold familiarity
and other-line donors. A closer central repeat rate does not
establish a joint forecast improvement, a production process or
a reading of the manuscript.

[Protocol](../experiments/E1970_MATCHED_PAIR_WORD_LAWS_PROTOCOL.md) |
Closure
