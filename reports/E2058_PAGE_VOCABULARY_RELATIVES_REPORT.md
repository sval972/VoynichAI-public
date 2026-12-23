# E2058 — Related spellings in the same page vocabulary

## Plain-language summary

We asked whether spelling relatives occur on the same page more often
than expected from the words available across its physical group.
The calculation gives each page its actual mix of word widths and
line roles, then calculates how often a pair of word types would
appear together under independent allocation of the group's stock.
One typed reading shows excess replacement relatives. The other
typed reading shows excess insertion relatives. None shows a
reliable replacement advantage over insertion. The next comparison
will additionally fix each page's recorded opening and ending symbols.

## Frozen result

The strict source has 5,682 and 14,251 words on 87 and 96 literal
pages in ZL and IT. Respectively 35 and 40 physical groups have
more than one represented page. An observation is a related pair of
different complete word types on one page. Repeated tokens of a type
are not added as extra type-pair events. Each type's exact presence
probability comes from sampling its stock without replacement in its
role and joint-width cells. The two related types use disjoint cells.
All tests pass their count and physical-group support gates.

The effect is observed minus expected events per thousand mobile
type-pair page opportunities, with equal physical-group weights.

| Witness and units | Replacement | Insertion | Replacement minus insertion on common groups |
|---|---:|---:|---:|
| ZL typed | +51.05 [+5.34, +106.99] | +43.65 [−1.36, +89.11] | −5.35 [−55.59, +45.69] |
| ZL canonical | −0.92 [−28.33, +29.89] | +14.17 [−41.93, +68.54] | −16.34 [−82.20, +47.96] |
| IT typed | +1.51 [−40.49, +35.19] | +20.56 [+0.56, +42.73] | −19.05 [−54.09, +10.33] |
| IT canonical | −7.00 [−35.28, +14.06] | +17.75 [−13.98, +54.23] | −12.39 [−35.35, +6.40] |

Central 95% ranges resample physical groups. Typed ZL replacement
passes with all one-group deletions between +37.02 and +58.46.
Typed IT insertion passes with deletions between +14.77 and +24.39.
The other assessments stay open, including every comparison between
the relation classes. The joint verdict is **OPEN**. Differences between
reading estimates and decisions do not provide a tested map interaction.

The rule permits each group its exact lexical stock and each page its
exact slot layout by role and widths. Local word-type preferences,
orthography, subject matter and repeated phrases can still change
page membership. The two positive effects do not identify a mechanism
or establish that the written pairs are forms of one word.

## Verification and scope

Outputs agree at SHA256
`5e764f77a232c45ed79cebfb442ad4e6b6327084ed32d86fa4a8420cf578afec` under freeze
`a49d46fbb8f34f0d7cfe86273810157f6cec094e`. Both exact E008 strict TRAIN
passes consumed and closed. Producer 4.33 s, auditor 5.86 s,
peaks below 102 MiB. Output-only verification reproduces stored
presence rates, mobile/forced counts, effect summaries and all
receipts. No raw, protected, external or image data entered.
The related transcription witnesses and adaptive TRAIN scope
supply no independently confirmed intermediate breakthrough.

[Protocol](../experiments/E2058_PAGE_VOCABULARY_RELATIVES_PROTOCOL.md) |
Closure
