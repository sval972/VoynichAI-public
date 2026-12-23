# E1747 — Earlier-line role reuse leaves local recurrence unexplained

## In plain language

We compared two rules that reuse exact spellings from earlier
lines of the same page. They saw equal numbers of examples from
the very same lines. One reused words from the same line role,
such as a second word at another second-word slot. The other
used examples from different roles. Neither won the prediction
test. Then we let each rule generate its own words, giving it
only the line layout. All three models generated too few
adjacent repeats and too few adjacent one-edit neighbors,
despite reproducing the unfamiliar-word rate.

The next test asks whether these two local shortfalls can be
explained by the reuse weight. It will allow the model to pick
different weights at each position while giving it the actual
earlier lines and restricting the target comparison to familiar
words. This is a test of a broader family of independent draws.

## Complete-word forecasts

UNRESOLVED_FORECAST. Support passed in both views. Equal-group
bits per comparable word and paired fixed-fit ranges:

| View | Comparable words/groups | Union hits/groups | SAME − CROSS | SAME − FRESH |
| --- | ---: | ---: | ---: | ---: |
| ZL | 4,317 / 40 | 603 / 29 | .04097 [−.00310, .08521] | .02231 [−.02002, .06723] |
| IT | 11,881 / 43 | 2,428 / 40 | .01610 [−.00803, .03776] | .00430 [−.02074, .02989] |

SAME and CROSS have identical union mass, and neither uses
the target line. SAME underperforms FRESH on unfamiliar words
by .07543/.09294 bits with both paired ranges below zero.

## Own-history generation

No law passes jointly. Both witnesses pass the novel rate in
all models. All miss the range for width, page repeats and the
two adjacent measures. Observed values and medians:

| View / metric | Observed | FRESH | SAME | CROSS |
| --- | ---: | ---: | ---: | ---: |
| ZL page repeat | .14262 | .07530 | .11641 | .11641 |
| IT page repeat | .22262 | .15117 | .19841 | .19841 |
| ZL adjacent repeat | .01199 | .00360 | .00504 | .00457 |
| IT adjacent repeat | .01124 | .00433 | .00493 | .00470 |
| ZL adjacent one edit | .04470 | .01576 | .01749 | .01676 |
| IT adjacent one edit | .04531 | .02052 | .02201 | .02170 |

The scope supplies line roles, retained slot counts and order.
This is evidence about these predictive laws and a conditional
generation task. It gives no historical order, language or
intermediate-breakthrough result.

AUDIT_PASS, maximum difference 2.132e−14 and all 114 cohort
hashes agree. Producer 29.23 s and auditor 30.09 s, both under
118 MB. Two exact E008 TRAIN passes closed. No protected access.
[Protocol](../experiments/E1747_EARLIER_LINE_ROLE_REUSE_PROTOCOL.md)
and closure.
