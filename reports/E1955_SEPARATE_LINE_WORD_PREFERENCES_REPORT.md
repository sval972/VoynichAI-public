_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1955 - Separate lines carry page-specific spelling preferences

## In plain language

We asked whether the repeated spellings that the grammar misses
could come from page-specific word preferences. The model that
learns from one set of lines on a page predicted familiar spellings
on a different set. We compared it with a model that put the same
amount of weight on examples from other groups, and with the
grammar alone. Each received the same fixed half and the correct
familiar-or-unfamiliar label at every target position.

The same-page model predicted the held spellings better than
both rivals in all four comparisons. That shows the other lines
carry information about familiar spellings. It made only a small
improvement to the repeat rates. Independent predictions
using this page information still left too few exact repeats.

## Frozen evidence

| Witness and fixed side | Same page over other groups, bits/slot | Same page over grammar, bits/slot | Exact gap, grammar → same page |
|---|---:|---:|---:|
| ZL heads | +.03218 [.01834,.04789] | +.03325 [.02005,.04842] | 2.107 → 2.023 |
| ZL tails | +.02537 [.01201,.04019] | +.02720 [.01409,.04201] | 3.512 → 3.447 |
| IT heads | +.02810 [.01848,.03836] | +.03352 [.02290,.04476] | 2.476 → 2.361 |
| IT tails | +.02329 [.01382,.03347] | +.03062 [.02018,.04234] | 2.503 → 2.386 |

Each primary mean and deletion exceeds .02, with positive
lower group endpoints. The OTHER_GROUP versus GRAMMAR differences
are practically equivalent in all panels. Informative targets
number 1,892–6,957 in 29–42 groups. Fifty ZL and 76 IT literal
pages qualify, in 30 and 42 groups.

Gap rates are observed minus expected per thousand all-width
pairs from different lines in the same held set of a page. Both
line sets take turns as targets, and pairs across the sets never
enter the rate. The observed totals are 8.606 ZL and 7.655 IT
per thousand. None of the rate comparisons reaches equivalence.
The unfamiliar contributions are identical across all three
laws. Frozen result SEPARATE_LINE_WORD_PREFERENCES_SCORE_ONLY.

## Verification and next step

Freeze d90f8157ab5c014730a20213b7c8f09dd3ff355f.
All 366 original page dispositions and 504 held halves of pages
match the frozen E1954 and E1939 anchors. Both native archives are
byte-identical. Phases took 36.78 and 40.62 seconds under 162 MiB.
Two exact E008 TRAIN and two compiled DFA passes closed.
No raw, protected, image or external access.

The initial source-free assertion reversed the even and odd
available. Correcting the fixture recovered the known-answer
results without changing the native law or thresholds.

The same-page model receives actual donor spellings and the
correct target familiarity labels. It predicts hidden identities,
conditional on this input. The page split implies no writing
chronology, language, meaning or certified intermediate
breakthrough. Next compare what the independent and shared
identity laws predict about which spelling repeats given that a
repeat occurs, at the strongest same-page marginal.
[Protocol](../experiments/E1955_SEPARATE_LINE_WORD_PREFERENCES_PROTOCOL.md) |
Closure.
