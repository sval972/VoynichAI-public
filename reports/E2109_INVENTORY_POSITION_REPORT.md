# E2109 — Sign history helps order a fixed inventory, with a mixed longer-history result

## In plain language

For each word, both forecasting models knew the first
and last two signs and which signs occurred in the middle,
including how many times each occurred. Both also used
the same learned preferences for individual positions.
They had to predict the order of those middle signs.

Models using either one or two signs of history scored
better than the position-only model in both transcriptions.
The extra benefit from the second sign was clear in IT
and uncertain in ZL across the full sample. Among
unfamiliar spellings the second sign helped in both.
Removing all words with a free i or e still left a clear
benefit from either history over the position-only model,
but the advantage of two signs stayed clear only in IT.

The test rules out the fitted independent position law
as a sufficient account of ordering on this roster.
Some words had only one possibility after the supplied
information, and this study scored words with genuine
choices. A follow-up can use the same words to separate
gains in predicting which signs occur from gains in
predicting their order. The comparison leaves the
physical units, language and meaning open.

## Frozen results

**OPEN_OR_MIXED.** The primary longer-choice contrast
meets the full gate for IT and remains open for ZL.
Bounds use equal physical-group means, 2,000 paired
draws and the .02-bit point and deletion margin.
Both history models share the fitted role/width/slot
position factor and E2108's longer continuation.
All four models share exact width, the literal two
signs on each edge, role, the interior sign bag and
membership of the off-fold stock. The exact support
contains only unique orders of the same inventory.

| Full comparison in bits per held word | ZL [range] | IT [range] |
| --- | ---: | ---: |
| LONGER_CHOICE | 0.10933 [-0.07388, 0.25546] OPEN | 0.26543 [0.12755, 0.38981] POSITIVE |
| LONG_OVER_POSITION | 1.54821 [1.20536, 1.86329] POSITIVE | 1.62520 [1.46420, 1.77980] POSITIVE |
| POSITION_OVER_UNIFORM | -0.05031 [-0.20879, 0.09096] OPEN | -0.02869 [-0.11605, 0.05828] OPEN |
| SHORT_OVER_POSITION | 1.43887 [1.16639, 1.68864] POSITIVE | 1.35977 [1.17392, 1.52393] POSITIVE |

Both primary word and group support gates pass, with
947 words in 42 ZL groups and 2,126 in 45 IT groups.
The entire simple next-sign-order uplift relative to a
position-only law need not come from the additional
sign of history. Selected roster companions are below.

| Companion | Words ZL / IT | Longer-choice ZL [range] | Longer-choice IT [range] |
| --- | ---: | ---: | ---: |
| UNFAMILIAR | 791 / 1642 | 0.13119 [0.01965, 0.23720] POSITIVE | 0.28722 [0.16872, 0.40710] POSITIVE |
| FAMILIAR | 156 / 484 | 0.33601 [-0.33310, 0.89160] OPEN | 0.34097 [-0.07974, 0.78196] OPEN |
| WITHOUT_FREE_I_E | 343 / 897 | 0.09380 [-0.13475, 0.28687] OPEN | 0.23224 [0.01086, 0.43280] POSITIVE |

Of the original 5,000/12,676 strict slots, 2,959/7,865
are shorter than six signs and 152/381 have just one
order before membership. Another 935/2,296 are singletons
within their stock-membership category. The fixed
4096-order computational cap censors 7/8 words in 5/6
groups, before any membership decision. No censor is
counted as a singleton or a failed scientific prediction.

The next study should compare inventory and order
on the same admitted words. E2108 and E2109 changed
both observations supplied to the models and which words
are informative. Their aggregate score differences
cannot measure the effect of either change. The present
data are extensively reused TRAIN and the two views
are correlated. There is no certified intermediate
breakthrough or translation.

## Verification and closure

Both distinct exact strict E008 producer and auditor
passes were consumed and close. No protected, outside,
image, raw or prior result body. Both unique-permutation
paths and exhaustive owned coverage passed with 84
regressions. Producer 6.430 s, auditor 6.015 s, 80,473
encoded bytes. Independent output verification reproduced
full source and result hashes, physical folds, all roster
counts, support, scores and deletions. Native audit
difference 5.684e−14. No native repair.

[Protocol](../experiments/E2109_INVENTORY_POSITION_PROTOCOL.md) |
Closure |
[Portfolio review](RESEARCH_REVIEW_20261117_CHOICE_AND_INVENTORY.md)
