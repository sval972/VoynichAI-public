# E1646 — Simple start and end cues fail to repair width predictions

## Plain-language account

We gave three models the same spelling pieces and the same
possible widths. One used the original width frequencies.
The others adjusted them using the word's distance from the
start or end of its line. Both position rules received two
nearby positions on each qualifying line. They had to predict
complete words without seeing their actual piece boundaries.

The original rule scored better than both position rules on
average in each comparison. One difference was below the
preset margin, so there is no registered winner. Neither
position rule closed the expected ii gap, even under the
generous bound allowing pieces to interact however they like.
All three generated too few adjacent repeats and near variants.
This narrows two layout explanations and leaves other width
predictors and physical grouping open.

## Frozen evidence

Both support gates pass. There are 3,287 and 8,965 affected
BODY words in ZL and IT, including 780 and 1,666 unfamiliar
forms. HEAD and TAIL distributions differ on 3,229 and 8,865
words overall, and 777 and 1,665 unfamiliar words. Complete
literal predictions sum all width paths.

| View and cohort | HEAD − BASE [range] | TAIL − BASE [range] |
| --- | ---: | ---: |
| ZL all | −.06008 [−.11279,−.01193] | −.06129 [−.11009,−.02056] |
| IT all | −.01835 [−.03052,−.00673] | −.02110 [−.03478,−.00660] |
| ZL unfamiliar | −.18133 [−.33821,−.05677] | −.14020 [−.32805,−.01104] |
| IT unfamiliar | −.05046 [−.09242,−.00969] | −.04457 [−.07862,−.01051] |

Units are equal-group bits per word. All direct HEAD versus
TAIL ranges cross zero. BASE misses the joint .02 practical
margin against HEAD on all IT targets. Both contextual rules
miss against BASE. The range estimates describe adaptive TRAIN.

The expected ii upper-limit gaps for BASE, HEAD and TAIL are
36.097, 35.239 and 35.305 per 1,000 words in ZL. In IT they are
31.126, 31.652 and 31.359. The single-i and ii requirement,
run-duration test and both adjacency checks fail for all
laws. BASE exactly reconstructs E1643's original expected
bounds. The tests hold word lengths and layout fixed.

The first owned fixture used six retained words, making its
near and far bins symmetric in the fitting sample. We preserved
it and added middle positions before any manuscript access.
Full-size invented forecasts 87.37/83.57 s passed. Native
51.43/53.17 s, below 175 MB. All 234 complete cohort hashes
agree, and maximum score-audit difference is 2.221e-16.
Both exact TRAIN passes closed. No E1645 partial, protected,
raw, image or outside access. No certified breakthrough.

Park the specified start and end models. The next candidate
asks whether a word-wide sign preference improves a different
observable, joint i/e presence, with piece margins fixed.
[Protocol](../experiments/E1646_POSITION_WIDTH_PROTOCOL.md)
and closure.
