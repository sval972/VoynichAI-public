# Does scribal abbreviation make the three stocks smaller?

The written abbreviations **shortened the words and increased the number of distinct spellings** in these eight Latin charters. Whether they reduced the smallest possible three-stock dictionary remains unresolved. On exactly the same 1,714 token locations, the certified width was **176–231** in the diplomatic text and **149–205** after expansion. The written-minus-expanded optimum could therefore range from **−29 to +82 entries** in the largest stock.

### The same passage in two readings

The sample was the first eight charter image IDs in the frozen hash order. Of 1,754 word elements, 1,714 met the published whole-word and editorial-certainty filters. All 1,714 admitted locations had both usable readings. In 744 words, 810 explicit TEI choices changed the spelling. The other 970 words stayed identical. Mean length went from 5.75 expanded units to 4.96 written units, while distinct types rose from 908 to 994.

The written side uses the characters inside the edition's abbreviation element and preserves the surrounding letters. For example, the editor records *Gauteri⁹* / *Gauterius* at `w_Fontenay_18943`, *⁊* / *et* at `w_Fontenay_16957`, and a tilde on the final letter of *notũ* / *notum* at `w_Fontenay_11780`. A base with attached combining marks counts as one unit. The 74 Tironian et signs, 41 semicolon-shaped signs and 11 ampersands stayed in the word stream. These are diplomatic character choices backed by an edition. The study did not independently grade the ink. Every enrolled word contained only word text, paired abbreviation/expansion choices, or typographic highlighting. [Fontenay v1.0, Dominique Stutzmann, CC BY 4.0](https://zenodo.org/records/6507963) · Original source receipt

| Comparison | Diplomatic types | Expanded types | Diplomatic width | Expanded width | Possible difference |
|---|---:|---:|---:|---:|---:|
| Same 1,714 occurrences | 994 | 908 | 176–231 | 149–205 | −29 to +82 |
| Equal number of distinct types | 908 | 908 | 168–215 | 149–205 | −37 to +66 |
| Equal counts at every type length | 801 | 801 | 164–222 | 135–180 | −16 to +87 |

The last two comparisons selected types by a fixed hash. Length matching removed 193 diplomatic and 107 expanded types; mean length was then 6.42 on both sides. All intervals come from exactly reconstructed covers and independently replayed lower certificates. All eight individual charter comparisons also span zero. The most tightly bounded, 15 H 120 image 0010, ranges from −2 to +4. These are mathematical bounds for finite inventories, without a sampling confidence interpretation. The detailed table reports every charter, exclusion, verified example and certificate. Results · [Sampling and proof code](../tools/fontenay_stock_pairs.py)

**Decision.** Abbreviation materially altered the inventory even at the same token locations. The best dictionaries found had a larger maximum stock on the abbreviated side, but the certified intervals do not establish which optimum is smaller. Caesar and Vitruvius lack paired diplomatic readings at their sampled locations. They cannot isolate the effect of abbreviation in the earlier Voynich comparison. The locally available Psalm edition shares Stutzmann's editorial lineage, and the independently edited BnF français 24432 offers French rather than Latin. This result describes one Latin charter collection.
