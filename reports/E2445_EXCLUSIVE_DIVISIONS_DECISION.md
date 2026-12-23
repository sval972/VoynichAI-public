_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2445 | A one-letter tolerance left every strict disagreement unmatched

22 December 2026 · Exploratory development · **Closed. Keep exact matching primary.** On rows where IT and ZL record identical letters without spacing uncertainty, 74 of 749 rows differ in spacing. There are 78 places where only one edition records a division. **None** has a division exclusive to the other edition one letter away. Even allowing doubtful spaces in a further 539 rows, the most favorable coherent assignment accounts for at most 66 of 228 exclusive divisions across the full inventory (28.95%). This is about the two recorded editions. It cannot show which reading is correct.

[Plan](cut_inventory/PLAN.md) frozen 85c67b082f · registration 20837a0eed · 372 aggregate summaries · exact receipt and attaining mixtures · completion

## What was compared

Use every eligible ordinary row at the same recorded address with the same complete letter sequence and known metadata. Keep the original indices. Set aside positions with identical answers, leaving them in place as barriers. Each link joins two opposite exclusive divisions one letter apart. Maximize the number L of such links without using a division twice. A majority requires 4L>D for D exclusive divisions. With D=0 the fraction is undefined.

|Counts or separately attainable ranges|Strict|Spacing doubt|Combined|
|---|---:|---:|---:|
|Rows with at least one disagreement / rows|74 / 749|80–539 / 539|154–613 / 1,288|
|Internal offsets|29,520|24,029|53,549|
|Common divisions|4,944|3,786–4,288|8,730–9,232|
|Neither|24,498|19,373–19,654|43,871–44,152|
|IT only|66|70–572|136–638|
|ZL only|12|17–298|29–310|
|D|78|87–870|165–948|
|D / offsets|0.264%|0.362–3.621%|0.308–1.770%|
|Maximum links L|0|0–33|0–33|
|Unpaired IT|66|68–571|134–637|
|Unpaired ZL|12|16–296|28–308|
|Unpaired total|78|84–837|162–915|
|4L−D|−78|−837 to −18|−915 to −96|
|Fraction covered, 2L/D|0|0–44%|0–28.95%|

Every potential adjacency on these rows is forced **given its resolution**. There are no competing optimal link sets within a completed reading. Across readings there are 33 potentially linkable pairs in the uncertain panel, 24 to the left and nine to the right from IT toward ZL. Each of these numbers can fall to zero. No individual link is forced across all resolutions. The net right-minus-left range is −24 to +9. The strict panel has zero in every direction.

The denominator cannot vanish in any full panel. For example the largest uncertain fraction is 2×33/150. The ratio using the smallest possible denominator of 87 with 33 links would be impossible. Likewise the combined upper fraction is 2×33/228. Resolutions giving zero links and 837 or 915 discordances respectively attain the lower ratios. For each statistic the algorithm uses whole attainable row assignments. The endpoints of different rows of the table need not coincide.

## Concentration and stability

* In strict TRAIN, 47/440 rows have disagreements (41 IT-only and seven ZL-only sites). Released VAL contributes 27/309 rows (25 IT-only and five ZL-only sites). These are original split labels on exposed material.
* Equal-sheet mean D/N is 0.249% strict, 0.349–4.284% uncertain and 0.306–1.897% combined. Mean coverage among sheets with positive D is 0% on 25 of 41 strict sheets, 0–36.58% on 25–42 of 42 uncertain sheets and 0–22.17% on 35–42 of 43 combined sheets. Undefined sheets are counted separately and can enter only when D becomes positive.
* Every single sheet and gathering omission leaves at least half unmatched in all three panels across all completions. Dropping gathering 20 leaves 44 strict exclusive offsets and zero links. Upper fractions then are 5/12 uncertain and 15/58 combined. Over all gathering deletions the largest possible uncertain and combined fractions are 52/115 and 22/73. Over single-sheet deletions they are 64/139 and 64/209. The CSV retains each split, length band (0–3 for 1–19, 20–39, 40–59 and ≥60 letters), joint role in IT/ZL order, sheet, gathering and deletion, including undefined cells.

## What this cannot establish

An exclusive division can represent an addition, omission or simply a different criterion for recording a space. Even a linked pair can arise by two separate decisions. One editor marking before a letter and the other marking after produces the same pattern as moving a space one place. Common conversion, convention or co-location errors can also create agreement. [Prior provenance and invented dependence control](length_stock/WX.md). Equal strings can conceal different signs or offsets. Eligibility excludes unequal streams and other quality failures. E2427’s conditioned editorial result stands. No conclusions on actual movements, physical spacing, language or significance.

## Custody and verification


Segment and character parsers agreed. V bounds, independent last-edge matching, edition reversal, forward and backward joint counts, exact fraction certificates, disjoint reconstructions and omission checks passed. An aggregate row's 'ever' counts distinct edges present in some optimum across resolutions. 'Universal' counts those present in all. 'Ambiguous' counts matched links beyond those forced within that resolution. Witness mixtures in the receipt use triples of D, L and row multiplicity with no addresses. Read-only verification from root is `python -I -B -S tools/cut_tables.py verify`. The attempt is spent.
