# E1953 - The repeat deficit persists with the actual familiarity labels

## In plain language

The previous model produced unfamiliar spellings too often and
exact repeats too rarely. We checked whether the first problem
could explain the second. One test gave the model the number of
familiar words in each small group of comparable positions.
Another gave it the correct familiar-or-unfamiliar label at every
position. Neither supplied the missing spelling. Both used the
grammar's original relative probabilities within each class.

Exact repeats remained too rare in both tests. Nearly all the
remaining gap was among spellings already seen in other groups.
The next question is whether the grammar gives those familiar
spellings the right relative probabilities, or whether their
repetition also depends on links between slots.

## Frozen evidence

All gaps are actual minus expected per thousand eligible
different-line pairs on the same literal page. The familiar
and unfamiliar contributions have the same denominator.

| Witness and fixed side | Grammar total gap | Supplied class counts total gap | Supplied slot class total gap | Slot familiar gap | Slot unfamiliar gap |
|---|---:|---:|---:|---:|---:|
| ZL heads | 2.326 | 1.917 | 1.834 | 1.837 | −.003 |
| ZL tails | 3.103 | 2.493 | 2.460 | 2.453 | +.007 |
| IT heads | 1.952 | 2.046 | 1.962 | 1.974 | −.013 |
| IT tails | 2.922 | 2.625 | 2.625 | 2.630 | −.005 |

The slot-class shortage meets the frozen directional criterion
in every panel. All point and deletion gaps exceed one and the
lower group-range endpoints exceed zero. Observed familiar and
unfamiliar exact repeat rates respectively are 7.409 and .0664
in ZL, 7.537 and .0184 in IT. These are absolute contributions
per thousand opportunities, so the small unfamiliar difference
does not establish agreement on a relative scale. Correct status
counts are an input, so neither intervention earns an unfamiliar
forecast. All primary support gates pass. Cells with both actual
classes across lines cover 724–2,648 slots in 26–42 groups.
Outcome FAMILIARITY_CLASS_RECURRENCE_RESIDUAL_SHORTAGE.

## Audit and next step

Freeze bad40302bd0d493491c40ba11e4d5d1edd1eb2d9.
The original literal-page stocks, counts, grammar odds and
both summed E1950 moments agree on all 366 panel-pages.
Rounding-adjusted recurrence decomposition differs at most
1.01×10^−10 in expected counts. Archives are byte-identical.
Phases took 24.54 and 27.80 seconds under 160 MiB.
Two E008 TRAIN and two compiled DFA passes used and closed.
No raw text, images, protected values or outside rule body
accessed.

The result tests one within-class assignment law at given
recorded halves, width and layout. Reused TRAIN and related
recordings remain. No language, historical process, meaning
or certified intermediate breakthrough. Next compare matched
whole-word and sign memories within familiar forms only, with
the exact same status and unfamiliar probabilities left in all arms.
[Protocol](../experiments/E1953_FAMILIARITY_CLASS_RECURRENCE_PROTOCOL.md) |
Closure.
