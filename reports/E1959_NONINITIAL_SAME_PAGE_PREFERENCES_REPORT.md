# E1959 - Same-page skill remains positive after omitting first words, with a weaker matched result

## In plain language

The first word of a Voynich line behaves differently from
other words in earlier tests. We asked whether a same-page
predictor still helps after removing those words everywhere.
The model learned from one set of lines and predicted another
set, using the remaining recorded positions and the same known
familiarity labels as before.

It still predicted held spellings better than the grammar
alone in all four comparisons. It also beat matched memory
from other groups at all four point estimates. In two
comparisons, removing one physical group pushed the advantage
below the planned margin. The complete applicability test
therefore stays open. The original whole-line result remains
at its original scope. No protected records were needed.

## Frozen evidence

Scores are bits per retained original word slot. Rates are
observed minus expected exact cross-line repeats per thousand
all-width pairs inside one held parity of a literal page.

| Witness and fixed side | Same page over matched other groups [group range] | Minimum deletion gain | Same page over grammar | Same page exact deficit |
|---|---:|---:|---:|---:|
| ZL heads | +.03762 [.02168,.05584] | +.03291 | +.03863 | 2.362 |
| ZL tails | +.02481 [.01132,.04214] | +.01843 | +.02689 | 3.843 |
| IT heads | +.03082 [.02013,.04220] | +.02858 | +.03663 | 2.798 |
| IT tails | +.02167 [.01303,.03141] | +.01953 | +.02976 | 3.181 |

Both tails-fixed comparisons miss the .02 deletion rule
against matched memory from other groups. Against the grammar
alone the four comparisons pass their score criteria. The
local model remains short of exact repeats in every panel.
Unfamiliar contributions agree across the models. All
support criteria pass with 1,794–6,542 affected target slots
across 29–42 groups. Outcome NONINITIAL_SAME_PAGE_PREFERENCES_OPEN.

## Verification and next question

Freeze 9c3a96557b09286ac5c2b37423e4635942476fe8.
Both witnesses retain all 682/1,575 strict lines and the
5,000/12,676 noninitial words expected from E1937.
All 366 original page dispositions and 504 held parts
match E1955 after counting the removed first positions.
The two native archives are byte-identical. Local phases
took 30.66 and 34.08 seconds below 153 MiB. Two E008 TRAIN
and two compiled DFA passes close. No E1111, protected,
raw, image or outside payload accessed.

This holds one real half, recorded geometry, correct
familiarity and real donor words from other lines. The
changed projection also changes training and vocabulary.
The two witnesses and TRAIN cases remain related.
Neither a reading, historical mechanism nor a certified
intermediate breakthrough follows. Do not use this to
authorize a protected transport. Next compare the same-page
identity advantage between abbreviated and expanded versions
of the same known medieval writing, using a shared spelling
baseline without a Voynich-specific compiled grammar.
[Protocol](../experiments/E1959_NONINITIAL_SAME_PAGE_PREFERENCES_PROTOCOL.md) |
Closure.
