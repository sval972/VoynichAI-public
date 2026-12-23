# E2067 — Recorded order raises the minimum fresh-start cost of local one-edit copying

## In plain language

Imagine forming the recorded vocabulary of a page by copying
earlier words, with at most one written sign changed, added
or removed at each new spelling. We counted the smallest
number of spellings that have to start independently. We
first let the copying rule choose any order. Then we kept
each spelling on the first recorded line where it appears.
Finally we kept the exact recorded word order.

With an empty start on each page, the recorded order raised
the minimum by about six to twelve percentage points across
the two transcriptions and two ways of counting signs. Most
of the increase came from keeping each type on its own line.
When we gave the copier every recorded spelling available
from other training groups, that order penalty nearly vanished.
This shows exactly how much the answer can depend on the
assumed donor stock. It gives no historical copying order.
Next compare equally sized supplies taken from the earlier
and later neighboring admitted lines.

## Exact minima and held-layout sensitivity

All eight witness/map/stock arms pass the frozen support
requirements. Roots count distinct first type appearances
per literal page. The order cost is the equal physical-group
mean percentage-point difference between fixed word order
and unrestricted page order. Exact count columns are pooled.

| Witness and units | Page types | Local minimum, page / line / word order | Local total order cost [group range] | Outside-supplied minimum, page / line / word order |
| --- | ---: | ---: | ---: | ---: |
| ZL TYPED | 4,328 | 2,132 / 2,534 / 2,577 | +6.22 [4.66, 7.86] | 317 / 319 / 319 |
| ZL CANONICAL | 4,328 | 1,705 / 2,207 / 2,263 | +8.89 [7.11, 10.66] | 248 / 252 / 253 |
| IT TYPED | 9,429 | 3,551 / 4,679 / 4,750 | +9.63 [8.22, 10.90] | 573 / 581 / 581 |
| IT CANONICAL | 9,429 | 2,786 / 4,009 / 4,092 | +11.87 [10.59, 13.02] | 460 / 468 / 468 |

The primary LOCAL_ORDER_COST holds in all four panels.
Fixing lines contributes 5.34 to 10.77 percentage points
and is positive in each panel. Further fixing the word
order inside lines costs 0.85 to 1.45 points, within the
frozen five-point equivalence threshold in every panel.
Supplying the hypothetical cross-group stock reduces the
total order cost to 0.016–0.063 points across the panels.
The number of necessary independent introductions still
ranges from 253 to 581 in that generous fixed-order arm.

Both stocks grant all qualifying donor choices and unrestricted
reuse. One hidden intermediate, a larger edit, external missing
stock, or a different physical or transcription order can change
the minima. Recorded text fixes the inventory and first observed
locations. The test does not assign probabilities to source words,
decode a historical word, identify a language, or independently
confirm an intermediate breakthrough.

## Audit and disposition

Freeze `55b73990072a5338def65e1fc2eca68f21affbe3`. Exact audit hash
`e378209b7cf6bcd46f13abe034992289729e759664ef8000b1c121372da1b31f`. Producer 2.721 s and auditor 13.915 s,
both under 102 MiB. The actual encoded result is
1,406,420 bytes, below the frozen 8 MiB bound.
A maximum-cardinality invented ledger verified the bound
before native access. The audit uses direct edge enumeration
and graph search. Independent exhaustive four-vertex
controls verify the order minima under every allowed initial
anchor set. Output checks reconstruct the recorded roots,
both strict rosters and every group comparison. Both exact
strict E008 TRAIN phases close. No previous assignment result,
raw, protected, image or outside access entered this study.
[Protocol](../experiments/E2067_ORDERED_FRESH_STARTS_PROTOCOL.md) |
Closure
