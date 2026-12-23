# E1288 — The page inventory explains most of the similar-word gap

## Plain language

The previous test showed that the words already on a line account
for most of the spelling model's underestimate of similar pairs.
We asked whether the same explanation works with words pooled
from the whole page. We kept the same target positions and
lengths, and calculated the chance of two words differing at one
or two glyphs when drawn from either the line or its page.

Pooling a page's words still accounted for about 60% of the
gap in ZL and 66% in IT. The line estimates were closer to the
observed counts, but the difference was uncertain across physical
groups. Both comparisons use words supplied from the manuscript.
The next test should ask whether words on earlier lines can
predict variants on a later line, without giving the prediction
access to that line's vocabulary.

## Registered comparison

Freeze `7507c51161`. Both gates passed. At 165 of 168 ZL targets
and 413 of 416 IT targets, the admitted page adds same-length
occurrences from another line. All targets remain in the estimates.

| Witness | Observed, both lags | Spelling model | Line | Page |
| --- | ---: | ---: | ---: | ---: |
| ZL | 89 | 54.275 | 84.181 | 75.259 |
| IT | 198 | 137.236 | 188.847 | 177.334 |

Within each witness, halve LINE or PAGE counts to obtain the
expected count at either lag. The line minus page equal-group
probability difference was +.02240 [−.01799, +.05581] in ZL and
+.00698 [−.01818, +.02927] in IT. Neither directional criterion
nor the joint within-margin criterion passed. The outcome is
`UNRESOLVED`. The pooled 60.43% and 65.99% gap reductions are
descriptive and use the page pool inclusive of the target line.

Two owned tests and both metadata preflights passed. The
weighted type producer (1.27 s) and labeled occurrence audit
(1.82 s) agreed. Four derived TRAIN frame and two numeric
archive passes closed. The analysis cannot isolate why related
spellings share a page or line. It provides no certified
intermediate breakthrough or reading.

See [the protocol](../experiments/E1288_PAGE_VARIANT_INVENTORY_PROTOCOL.md)
and the closure.
