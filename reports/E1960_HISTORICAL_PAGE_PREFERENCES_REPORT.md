_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1960 - Same-page spelling information in known writing

## In plain language

Could the same-page spelling pattern seen in Voynich occur in a manuscript
records the same words with marked abbreviations intact and expanded.
We gave the models the length and one half of a word. They predicted the
other half using either words elsewhere in the manuscript or words from
other lines of the same page. Both sources of clues received the same
weight. The same-page clues helped in both editions. Expanding marked
abbreviations changed that advantage by less than the study's practical
threshold. This shows that same-page spelling predictability alone cannot
identify a Voynich writing process. A useful next question is whether
near and distant lines on a Voynich page offer equally good clues under
the same amount of page memory.

## Frozen outcome

**HISTORICAL_PAGE_PREFERENCES_STABLE_LOCAL_GAIN**, exact audit.
There were 20,050 eligible paired positions on 123 page events. The same
11,285 positions were jointly familiar in the off-fold vocabularies,
including 3,057 with marked spelling changes. Each side of the alternating
line split was held once. Cells with different local and off-page memory
had 2,414–3,687 slots across 122–123 page events per form and orientation,
clearing the 200-slot and 25-event support floors.

Equal-page bits per jointly familiar slot, with fixed 95% page ranges
for the same-page advantage over equal-strength other-page memory.

| Visible half | Historical form | Local minus other-page | 95% range | Local minus join |
| --- | --- | ---: | ---: | ---: |
| Head | Abbreviated | .07238 | [.05911, .08624] | .10161 |
| Head | Expanded | .06143 | [.05058, .07345] | .08796 |
| Tail | Abbreviated | .03462 | [.02786, .04174] | .05477 |
| Tail | Expanded | .03758 | [.03080, .04496] | .05825 |

All four local gains beat both controls by more than .02 at the point
and in all page deletions. The paired abbreviated minus expanded change
was +.01095 bits with head fixed, 95% [.00603, .01609], and −.00296 with
tail fixed, [−.00505, −.00086]. Both pass the frozen practical equivalence
criterion. Equivalence permits small differences. Other-page memory
over join separately misses the .02 threshold in some deleted tail panels.

## Interpretation and limits

In this known source page history predicts familiar identities even
without a Voynich grammar and after explicit expansion. Width, one true
half and off-fold familiarity were supplied. Memory weight was matched
between competing laws within each form, and may differ between forms
for the same record. The known paired recovery restricts the cohort to
a subset of this edition. Page vocabulary, topic, scribal practice and
other sources of co-location remain possible contributors. The historical
numbers and Voynich E1955/E1959 use different populations, conditioning
and denominators. This study neither calibrates their numerical gap nor
assigns a meaning or writing mechanism to Voynich.

## Verification and scope

Both result archives are byte-identical at the frozen hash. All original
E013 dispositions and E1940 paired lineage agree, including 63,226 total
and 59,158 accepted lexical records. Each orientation retained identical
page-event lines, slots and jointly familiar identity digests.
Native producer and auditor took 9.2 and 10.2 seconds with approximately
256 MiB peak each. Both exact passes on the one paired historical derived
ledger are closed. No Voynich, protected data, images, raw historical
edition or external source was opened.

[Protocol](../experiments/E1960_HISTORICAL_PAGE_PREFERENCES_PROTOCOL.md) |
Closure
