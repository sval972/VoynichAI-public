_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2049 — Where a documented abbreviation expands

## Plain-language summary

Can other handwritten words help locate an abbreviation whose place in the
word is hidden? We supplied the fact that a marked change occurred and
compared three forecasts of its location. One used common replacement
fragments, one used insertion fragments, and one used full written words
with a model for spellings unseen in the fitting pages. A fourth forecast
used the earlier rarity reference. The replacement forecast put more
probability on the documented site than all the comparison evidence
considered across E2046 and E2049. In this study it found 6,368 of the
9,231 annotated sites. The finding also held when the shorter word was
absent from the other fitting pages.

The full-word model performed worse than the rarity reference. The Voynich
comparison used separate written words as its answers. The historical
comparison used a real mark in the same occurrence. The next test will
measure whether the site implied by a separate longer word actually points
to a documented mark in the historical text.

## Registered result

The producer and auditor agree exactly. Site scores were forecasts for
held pages using only written forms in the other folds. Every forecast
received the written shorter form and the fact, direction and width of the
change. The location and resulting characters were withheld. The baseline
mixes complete word page-incidence and an add-one first-order spelling
probability, using the spelling component alone when no written candidate
is available. E2046's rarity and fragment definitions were retained.

Differences are mean page-weighted log probabilities at the documented
site in bits. Brackets show the frozen 95% page resample range.

| Contrast | All 9,231 occurrences | 1,507 absent shorter types |
|---|---:|---:|
| Replacement minus whole word | +0.1798 [+0.1598, +0.2004] | +0.3821 [+0.3034, +0.4637] |
| Replacement minus insertion | +0.7814 [+0.7348, +0.8300] | +1.5435 [+1.4010, +1.6818] |
| Insertion minus whole word | −0.6016 [−0.6391, −0.5663] | −1.1613 [−1.2737, −1.0560] |
| Whole word minus rarity | −0.0934 [−0.1357, −0.0538] | −0.7148 [−0.8432, −0.5869] |

All comparisons clear the registered support gates in both cohorts, each
with 123 page groups. Deleting any page keeps both required positive point
effects above +0.02 bits. Outcome `SITE_SIGNAL`. This holds after adding
a full spelling model. Its measured disadvantage against rarity is a
separate result and limits claims about the relative strength of the
historical and native comparisons.

There were written candidates at 7,967/616 sites-of-change cases, with
more than one possible site in 5,546/224. The exact longer spelling appeared
in the other-page written stock for 5,562/159 cases. First-choice site
counts (all/absent) were replacement 6,368/816, whole word 5,645/677,
insertion 4,758/424, and rarity 5,682/782 with 277/74 abstentions.
These counts are diagnostic. The page-weighted score retained six
unknown emitted characters in the full cohort.

## Scope and verification

This is a measurement of documented locations conditional on change and
width, with no independent confirmation, reconstruction of the source
language, native annotation, or decipherment. E2048 still shows a native
IT loss on its separate-word target. A difference in target definition
could contribute to that disagreement.

The registered new producer and auditor passes both completed and close.
They used only the frozen E013 projection and reconciled 59,158 accepted
records, 4,068 excluded, 21,275 marked changes and 37,883 unchanged.
Runtime was 15.26/21.46 seconds. The compressed ledgers agree byte for
byte, SHA256 `61827e4808ca1a88967884600ff71d263b397ec2cc9d0e7357a603a28f8b98eb`. The exact prior phases, protected material
and source documents stayed closed. [Protocol](../experiments/E2049_HISTORICAL_WHOLE_WORD_SITE_PROTOCOL.md)
and closure.
