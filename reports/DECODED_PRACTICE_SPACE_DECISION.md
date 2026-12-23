# Released French and Latin letter readings predicted editorial spaces

**Nominate the facing-letter rule for a later cross-work boundary test.** On all four Guizot and all four Sallust practice suffixes, adjacent decoded letters assigned probabilities to spaces more accurately than any of the three controls. The advantage survived omission of each suffix from its author. These eight previously exposed cipher passages support a nomination. New work would need independently withheld space grades.

Every one of the eight 144-letter suffixes and all 72 reference segments round-tripped exactly to the earlier normalization. There were 118 spaces among 572 assessable Guizot positions and 91 among 567 assessable Sallust positions. Five Latin layout gaps were retained as ambiguous. The source is the cached digital edition. The result grades whitespace in that edition, including punctuation next to a space, and does not establish manuscript or printed-page ink. No segment seams entered the calculation.

Each table entry is a mean squared probability error (Brier score, lower is better). The reference table came from twelve triples in Voltaire for French or Livy for Latin. A pair rate used eight prior observations at the reference-wide rate. A missing or unknown pair took that global rate. The forecast vector was committed before retrieving suffix whitespace.

| Author / suffix | Own decoded | Global | Other reference | Shifted own | Own on gold letters |
|---|---:|---:|---:|---:|---:|
| Guizot 1 | 0.09971 | 0.15762 | 0.14847 | 0.23095 | 0.10015 |
| Guizot 2 | 0.13230 | 0.16578 | 0.14971 | 0.22294 | 0.13231 |
| Guizot 3 | 0.10216 | 0.16578 | 0.14014 | 0.25652 | 0.10216 |
| Guizot 4 | 0.09722 | 0.16578 | 0.12690 | 0.23557 | 0.09722 |
| **Guizot mean** | 0.10785 | 0.16374 | 0.14131 | 0.23649 | 0.10796 |
| Sallust 1 | 0.06926 | 0.13574 | 0.10391 | 0.18639 | 0.06906 |
| Sallust 2 | 0.07578 | 0.12155 | 0.09634 | 0.15766 | 0.07578 |
| Sallust 3 | 0.09246 | 0.13101 | 0.11278 | 0.17538 | 0.09246 |
| Sallust 4 | 0.10959 | 0.15080 | 0.12936 | 0.20123 | 0.11152 |
| **Sallust mean** | 0.08677 | 0.13478 | 0.11060 | 0.18017 | 0.08721 |

The own model used fallback on six assessable Guizot positions and four Sallust positions. Of these, three and two respectively touched an abstained letter. The nearest rival for each author was the other language’s pair table. Across the four leave-one-suffix-out comparisons the smallest mean advantage over that rival was 0.02836 for Guizot and 0.02021 for Sallust. Gold letters were used only to check the source mapping and to calculate the separately labelled diagnostic.

E1860 used one removed break in a controlled known-word comparison. E1901 graded complete editorial partitions subject to word-length information. E102, E1137 and the practice twins established that preserving trigram counts can preserve decoder scores under rearrangement. Here the ordered decoded letters were already locked, and a second field from the historical edition supplied the grade. The comparison measures probabilistic boundary prediction, with one practice author per language.

[Frozen rule](../experiments/DECODED_PRACTICE_SPACE_RULE.md) · All scores, exclusions and one-suffix omissions · Forecast commitment · Source editions and licences · [Trigram-twin comparison](PASSAGE_DECODER_EXACT_TWINS.md)
