_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can two written letters recover alternating verse endings?

**Yes on the historical control.** Across 152 sonnets, 43.24% of alternating pairs shared their last two letters, compared with 2.60% for the stronger competing arrangement. Deliberately reordering the very same ending words reduced the advantage to 1.13 percentage points, below the original 3-point gate. This supports asking a bounded positional question on the development transcripts. E2341 itself closed at an HTTP 503, before receiving any text. [Original protocol](../experiments/E2341_LINE_ENDING_ALTERNATION.md) · [Original decision](E2341_LINE_ENDING_ALTERNATION_REPORT.md)

The Folger TXT was produced July 31, 2015, from FDT 0.9.0.1, edited by Barbara Mowat and Paul Werstine with Michael Poston and Rebecca Niles. Its SHA-256 is 4edceb55d15b87236a5e46069a1edf813864def60497b9fbd6afb0a6a47cdb6e. The publisher permits noncommercial use. Of 154 numbered poems, 99 supplied 15 verse lines and 126 supplied 12. Both were excluded. The separate 1599 versions of 138 and 144 were outside the numbered sequence. Short-meter and other formally unusual poems remain if the text has 14 identifiable line-end words, including 145 and 146. Only actual surviving lines enter. [Edition and downloads](https://www.folger.edu/explore/shakespeares-works/shakespeares-sonnets/read/) · [Use conditions](https://www.folger.edu/explore/shakespeares-works/download/)

For each eligible poem use the first 12 verse lines, take the last alphabetic word with internal apostrophes permitted, case-fold and ignore surrounding punctuation. Count two opportunities per quartet in each of the three arrangements. Exact word repeats have their own control and earn no two-letter match. Each poem carries equal weight. The concealed-phase comparison uses all nine consecutive windows, including windows that cross quatrains. Its one fixed negative control orders the twelve indices by SHA-256 of the UTF-8 string `folger-e2341-null-v1/{sonnet}/{index}`, with 1-based sonnet and 0-based decimal index. One reorder supplies a negative example, not a population false-positive estimate.

| Same endings under each comparison | Windows | Adjacent | Alternate | Nested | Alternate lead | Lead minus initial-two lead |
|---|---:|---:|---:|---:|---:|---:|
| Three known quatrains |456|2.52%|76.21%|2.63%|73.57 pp|74.45 pp|
| Concealed phase |1,368|2.45%|43.24%|2.60%|40.64 pp|40.97 pp|
| Fixed reorder, concealed phase |1,368|9.25%|10.38%|8.85%|1.13 pp|1.57 pp|

The original thresholds were at least 60 poems, a 3-point suffix lead and a 2-point excess over the corresponding prefix lead. The sliding prefix rates were 1.10%, 0.77%, 1.06% in the same column order. Exact-word rates were 0.00%, 0.26%, 0.04%. Under any single-poem omission, the two real margins remain at least 40.51 and 40.77 points. The software independently tallies edges and perfect pairings. Synthetic alternating, adjacent, exchangeable, identical-word and physical-barrier cases retain their original outcomes. [Executable control](../tools/folger_sonnet_feasibility.py) · Unrounded results

**What concealed phase permits.** Moving one position along repeated AABB gives ABBA, then BBAA, then BAAB. Consequently AABB and ABBA have identical orbits under free starting phase. Repeated ABAB keeps distance-two pairing at every shift. Without independent stanza boundaries, an adjacent-versus-nested difference in finite windows may describe an imbalance in the sampled phases. It cannot identify either scheme.



| Upper bound | Quartets | Original physical groups | Parchment sheets | Smallest remaining quartet count after one sheet omission |
|---|---:|---:|---:|---:|
| IT |664|36|32|569|
| ZL |657|37|32|556|
| Common four addresses |627|36|32|535|

Keep the original equal physical-group weighting and at least 12 contributing groups and 100 quartets. Show every group, sheet and missing-support reason. Require the alternating lead of at least .03 and its excess over the initial-two lead of at least .02 separately in the common, IT and ZL panels, throughout single-group omissions. Also require survival of each whole-sheet omission for a claim across sheets; report both sensitivities. Keep whole-word matches and the original optimistic within-quartet rearrangement ceiling. Neighboring windows share up to three lines. No independent-window test. If the assessed roster falls short or either margin fails, record the outcome with its denominator. Apply the original adjacent calculation descriptively; only independently established stanza boundaries could justify an adjacent/nested interpretation. A passing result would locate recurring alternation in written line endings. A failed result would constrain this two-character diagnostic. Neither assigns sounds or identifies a language.

