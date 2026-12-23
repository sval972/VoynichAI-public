# J–K · What survives an export without the page link?

The real archive has a page key. Suppose two lists kept no linkage apart from the same chosen request fields. **On these lists, exact aspect alone would force every height but leave 30 entries ambiguous as objects.** The same holds for both extents or all four rectangle fields. Among these 79 occurrences, none of the 56 distinct rectangles share an aspect ratio. Shared metadata is hypothetical. A saved width and height alone do not supply the original ratio.

|Hypothetical shared fields|Blocks|Singleton / ambiguous entries|Largest block|Possible object assignments|Possible height assignments|Most heights changed at once|
|---|---:|---|---:|---:|---:|---:|
|None|1|0 / 79|79|79!|79! / product of height factorials|79|
|Exact ratio|56|49 / 30|9|6,019,743,744,000|1|0|
|Both extents|56|49 / 30|9|6,019,743,744,000|1|0|
|Both offsets and extents|56|49 / 30|9|6,019,743,744,000|1|0|

Exact integers. Each block of n contributes n! identities, divided by the product of factorials of within-block height frequencies to count height lists. Multiply across blocks. With largest frequency m, at most min(n,2(n−m)) heights can change. At least 2m−n dominant entries must stay if that number is positive. Sharpness follows by exchanging the minority with distinct dominant entries when m>n/2. Otherwise, in an abstract circle of grouped heights, displacement by m misses every block of equal heights since both circular distances are at least m. Bounds add across blocks. These are anonymous counts only.

**Explicit associations needed.** If chosen, retain n−m links to leave an unambiguous common height, or n−1 for object identity, per block. Fewer leave two alternatives. Across the whole list the required numbers (height, object) are (69,78) with no metadata and (0,23) for each other partition. For arbitrary losses, if even one ambiguous pair exists it could be the final two unpreserved links, so 78 retained overall are necessary and sufficient for that quantity. Thus (78,78) with no fields and (0,78) otherwise.

|Check|Refused swaps|Pass, heights changed|Pass, equal heights|
|---|---:|---:|---:|
|None|0|2,970|111|
|Each other partition|3,011|0|70|

Of 3,081 pairs, subtract the sum of n choose two within blocks to count refusals. The undetectable equal-height count sums frequency choose two inside each block. The remainder pass despite differing heights. Direct comparison of every pair agreed, including cross multiplication for ratios. No real object was moved or rematched. Perfect metadata consistency still cannot establish object identity within repeated blocks, source authenticity, processing history or field integrity.

[Independent checks](../../tools/archive_links.py) exhaust object permutations and every retained subset on 62 invented binary lists plus eight multiple-block or multi-height cases. Run `python -I -B -S tools/archive_links.py check`, or `test` for inventions only.
