# E1729 — The recorded triples contradict three high-rate optional width rules

## In plain language

A simple optional-width code reproduced three Voynich summaries
on known historical writing. We checked a different prediction
on the manuscript. If an entire run of three can double, the
model must sometimes produce six marks. If each source sign
doubles independently, three marks must compete with four and
other longer outputs.

In ZL there are 25 internal triples and no longer runs. IT has
57 triples, one run of four, and no sixes. All three tested
rules give too little probability to this concentration of
triples. The result survives removing any one physical group.
The calculations allow different doubling rates between 60%
and 80% and arbitrary source run lengths. The line-shared rule
is tested by line rather than treating words on a line as
independent.

The result narrows the explanation for the recorded pattern.
It leaves open rules that double selectively, depend on other
choices or use different physical units. The previous historical
control shows why the three summary features alone would have
missed this contradiction. This is a mechanism constraint on
reused training evidence. It establishes no reading or meaning.

The next test will check the same frozen predictions on the
exact previously used validation roster, keeping those results
separate from further training design.

## Frozen evidence

`ALL_THREE_TAIL_BOUNDS_CONTRADICTED`. Upper bounds are exact
binomial tails, with the worst deletion recomputed for every
physical group. The cutoff is 1/300 in both views.

| Law | View | Successes / admitted units | Groups | Full upper bound | Worst group deletion | Success flips to exceed cutoff |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Whole run per word | ZL | 25 / 25 | 12 | 1.126e−10 | 2.749e−8 | 8 |
| Whole run per word | IT | 57 / 57 | 19 | 2.077e−23 | 7.737e−18 | 24 |
| Whole run per line | ZL | 22 / 22 | 12 | 1.759e−9 | 4.295e−7 | 7 |
| Whole run per line | IT | 52 / 52 | 19 | 2.028e−21 | 1.209e−16 | 22 |
| Independent marks | ZL | 25 / 25 | 12 | 8.396e−7 | 2.411e−5 | 4 |
| Independent marks | IT | 57 / 58 | 19 | 3.566e−13 | 6.883e−10 | 14 |

The agreed complete-tail subset has 441 lines and 549 typed
runs, including 15 triples and no longer runs. It is descriptive
and shares the source evidence. The sensitivity counts flip
admitted outcomes and do not quantify actual reading errors.
The short observed tail was already documented in E1621. The
new contribution is the exact bound for explicit alternative
mechanisms, rather than an independently discovered pattern.
No certified intermediate breakthrough.

## Verification and closure

The independent integer binomial recurrence and line grouping
reproduce the full payload byte for byte. Invented controls
enumerate heterogeneous rates and line-shared choices. Both
exact derived TRAIN passes closed, under 2.05 seconds and
98 MB. No raw, images, protected, outside input or retry.
[Protocol](../experiments/E1729_OPTIONAL_WIDTH_TAIL_BOUNDS_PROTOCOL.md)
and closure.
