# Similar words cluster for different reasons in two readable medieval texts

## Plain-language account

When words differing by one character occur together more often than expected, do different forms of the same dictionary entry account for most of the extra pairs? In the Gothic New Testament corpus, words with **different headwords** accounted for the surplus. In the Latin corpus, both kinds contributed, and omitting just one block could bring the difference below the required margin. The two texts give no common answer about inflection.

We kept words on the same 100-sentence stretch and compared their actual placement with rearrangements that kept word length, part of speech and final position. We then repeated the comparison preserving the full annotated grammatical feature bundle. This removed much of the excess in both texts. The weaker result in Gothic under the tighter comparison also depended on which block was omitted. These results give a concrete reason to separate kinds of local resemblance before interpreting the one-character surplus in Voynich. They do not supply the missing manuscript headwords.

## Signed excess per 1,000 eligible equal-length word pairs

| Corpus and slot rules | Opportunities | Shared headword | Distinct headwords | Total | Shared minus distinct, range after omissions including full corpus |
|---|---:|---:|---:|---:|---:|
| Latin, part of speech | 321,651 | 1.041 | 0.533 | 1.574 | 0.464 to 0.605 |
| Latin, plus features | 321,651 | 0.382 | 0.372 | 0.754 | −0.028 to 0.096 |
| Gothic, part of speech | 35,018 | −0.543 | 2.594 | 2.051 | −3.528 to −2.357 |
| Gothic, plus features | 35,018 | −0.615 | 1.426 | 0.811 | −2.507 to −1.262 |

There were 8,799 observed substitution pairs in Latin, including 2,450 sharing a headword. Gothic had 1,254 pairs, including 139 sharing a headword. Counting observed pairs alone would miss the relevant difference in expected placement. In Gothic under the primary comparison, the distinct-headword contribution breaks down to 0.226 with identical supplied Case and Number and 2.368 in the remaining category. The annotations do not determine *why* those words occurred together. In Latin, different headwords were much more frequent among the observed pairs, yet the estimated shared-headword excess was larger under the primary comparison.

The total surplus cleared its +0.5 floor after every block omission under both Latin comparisons and the primary Gothic comparison. The Gothic full-feature total ranged from 0.007 to 1.136. Latin's primary shared-minus-distinct full value of 0.508 cleared +0.5, but its range did not. The predeclared joint result is therefore unresolved. These data are edited, converted annotations in the Index Thomisticus Treebank and the PROIEL Gothic Bible. Different texts, genres, editorial divisions and annotation practices rule out generalizing this contrast to language families. Sentences and manuscript lines also have different functions.

## Verification and next action

Both source passes per corpus closed. The two implementations agreed exactly on 228 Latin and 34 Gothic block ledgers, including rational expectations. Latin SHA256 d108afbd02b121df47bdd29579852f8f66baa5c1e022c85e1ebf463d417d52e9; Gothic 60dc150279bd2b15f093d290d91634bcf51eeef1120eb8fb5638ca10e0a265a3. Freeze 682eacf1642998343a685a7efe307b49a76bf6b6. Qualification independently enumerated the randomization on a small complete example. The original releases, case, separate headwords and exclusion masks were preserved. No Voynich record was opened for this comparison. [Protocol and source identities](../experiments/E2264_ANNOTATED_SUBSTITUTION_SURPLUS.md)

Return to the matched Voynich training locations. Determine how much same-line substitution evidence is recognized at the same word ranks by the historical FSG notation and both EVA readings, and how much of its placement survives a shuffle preserving the three-reading word correspondences.
