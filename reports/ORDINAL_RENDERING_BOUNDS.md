# How much variation would a Roman number field require?

**A fixed rendering of the 53 distinct Roman fields in five historical sections plus eight fixed panel strings must miss at least ten selected spellings. With twelve prefixes the floor is six.** This uses the indicator as one chunk with a fixed expansion back to exact markup. Allowing all the attested word forms too leaves the diplomatic case open. No reading, number or panel correspondence was scored.

Only two published target facts enter. The [59 distinct pooled spellings](THREE_PIECE_STOCK_DECISION.md) have count rank 17 and require at least 40 nonempty outputs if every spelling uses at most three pieces. No inventory was reopened. The [earlier rendering analysis](THREE_PIECE_RENDERING.md) and [decimal transfer](STOCK_EXCEPTION_COROLLARIES.md) gave this question's template. [E474](E474_PANEL_AFFIX_VALUE_CAPACITY_REPORT.md) constrained fixed outer material on a different set. This calculation grants every number form at every prefix with arbitrary reuse.

## Two proofs

Let m be the number of available fixed prefix outputs, and let B strings suffice to spell every possible field in one or two pieces. A fixed concatenation-preserving rendering maps these into at most B strings, even with collisions, erasure or ambiguous inverses. Dropping empty outputs leaves at most three per nonempty item. Any missed type could be repaired by adding one whole string, hence at least max(0,40−m−B) misses. Global reversal preserves the bound by reversing pieces and their order. Arbitrary permutations of entire pieces also work. A changed order inside a piece must still have a fixed rendering, or be counted separately.

Separately take a rational count row v for each possible field, choose one v₀, and let r be the rank of all v−v₀. Fixed per-symbol output counts act by one linear map. Absorb the common image of v₀ and any constant decoration into each of the m prefix rows. The covered rank is at most m+r, hence at least max(0,17−m−r) misses since each missed row can add at most one dimension. This survives arbitrary rearrangements preserving counts, including per-occurrence reversal. A fixed decoration in a known place can be bundled for the three-piece proof only if it preserves the piece limit, possibly requiring separate final variants. Variable decorations cannot be absorbed as constants. Take the **maximum** of valid floors, never their sum. The rank test by itself needs no order constraint. For example, a single freely changing additional field can give independent columns even at a constant numeral. A resetting alternating-state renderer on one unary numeral family can give rank three including the prefix where the memoryless bound gives two.

## Field menus and constructions

For 1–30 block as a run of zero to three tens plus a remainder. Use additive or subtractive ones (4 and 9), or their union. The first flag allows an optional terminal j in place of final i. The second allows an optional fixed ordinal indicator attached to the end. Omit empty chunks. A simple union has 3 tens and 9 basic remainders, or 11 remainders in the union. The table counts actual unions including marker variants.

The field count gives a baseline using one string per field. Column C counts the simple Roman split or first historical greedy construction. B is the smallest exhibited shared count across constructions and H the smallest exhibited sum of nonterminal and terminal counts, possibly from a different construction. Neither is claimed minimal. Misses are for m=8 / m=12 under fixed rendering, with no state tail.

|Family or convention|Fields|r|C|B|H|Misses|
|---|---:|---:|---:|---:|---:|---:|
|add 0 0|30|3|12|9|14|23/19|
|add 0 1|60|4|22|16|25|16/12|
|add 1 0|54|4|20|14|22|18/14|
|add 1 1|108|5|38|20|30|12/8|
|sub 0 0|30|3|12|10|14|22/18|
|sub 0 1|60|4|22|15|20|17/13|
|sub 1 0|48|4|18|13|17|19/15|
|sub 1 1|96|5|34|20|29|12/8|
|either 0 0|36|3|14|11|16|21/17|
|either 0 1|72|4|26|17|24|15/11|
|either 1 0|60|4|22|14|21|18/14|
|either 1 1|120|5|42|20|30|12/8|
|Roman raw|53|6|53|25|26|7/3|
|Roman atom|53|6|53|22|23|10/6|
|Roman plain|30|4|12|12|16|20/16|
|Roman fold|28|3|10|10|14|22/18|
|Mixed raw|69|22|69|43|44|0/0|
|Mixed atom|69|22|69|43|44|0/0|
|Mixed plain|46|20|28|28|32|4/0|
|Mixed fold|44|19|26|26|30|6/2|

[Original enrollment](ZODIAC_DEGREE_NUMBER_EVIDENCE.md), [rights and checksums](../literature/notes/LAPIDARIO_SOURCE_RECEIPTS_2026-11-27.md). Reused only the pinned [Kasten, Nitti and Jonxis-Henkemans OSTA diplomatic edition](https://github.com/hispanicseminary/OSTA/blob/bee1d33ac47bcbfc9eae21ce4d76f4cd73b00e81/transcriptions/TEXT.LAP.txt) of Escorial h-I-15, CC BY-NC-SA 4.0. The existing file and licence hashes matched. Same five rubric blocks and lead-field parser, with line-end hyphenation joined and whitespace collapsed. Roman counts 14, 26, 28, 26, 24 of 30 each. Kept the Cancer and Virgo discrepancies exactly as transmitted. Of 150 fields, 118 are Roman and 32 others contribute 16 additional types. Periods occurred in all 118 Roman fields, ordinal markup in 32, j in 59, with none of those features on the remaining forms. No interior spaces here. No passages reproduced.

Raw retains punctuation and each markup character. Atom treats the ordinal indicator as one distinct unit. Plain removes periods and the ordinal markup. Fold additionally maps j to i. These are different model assumptions. An atomic marker can itself have a fixed multi-character spelling, so the atom construction also gives the stronger **10/6** for raw characterwise rendering when substituting back the exact marker sequence. The 7/3 row uses only character-level cuts from the first search. Removing punctuation or folding distinct letters lacks that automatic inverse guarantee. For the raw mixed menu even the smaller witnessed books here have 43 entries and r=22. The added variants erase the exclusion. Neither failure proves a fit. Rank alone gives 3/0 on raw Roman, 6/2 on folded Roman and no mixed exclusion. It adds protection under weaker order assumptions and some state models.

[First calculation](../tools/ordinal_rendering_bounds.py) tries whole forms, the tens split and deterministic acquisition of up to two new pieces per step by covered forms per added piece. It can degenerate to whole words on punctuated data. [Complementary cuts](../tools/ordinal_shared_cuts.py) start with every prefix and suffix, try two fixed deletion orders and one unpruned inventory, choose surviving paths by reciprocal incidence cost and also try a leading-punctuation/tens split. Exact joins and independent product enumeration verified every construction. Integer elimination was checked by prime-field ranks. All searches concern the permitted number menus alone. They never use a match with target text.

## What history before a digit can change

A word-reset deterministic q-state machine emits one fixed prefix string for each sign and reaches a state determined by that sign. A given chunk has at most q outputs, hence at most m+qB strings. With a terminal emission, append it to the final **nonempty input chunk** before discarding any blank outputs. Empty tens or remainders create no new independent slot. A chunk usable both internally and finally can now have two families of outputs, giving m+qH. This also covers separate internal versus final rules under that convention. A different machine per occurrence falls outside the bound.

For counts use one column per state-symbol transition. Subtract a fixed field's transition vector separately at each prefix end state. The reference vector can be absorbed by the corresponding prefix. Terminal-state differences are incoming minus outgoing differences, since the starting state cancels. A terminal tail adds no dimension. For the two-state I,V,X cases all 64 transition tables were checked using both possible starts. For each of additive, subtractive, union and historical fold, 62 tables give difference rank six and two give five. Thus the universal ceiling is six, even with very long outputs. This alone forces 3/0 misses at m=8/12. Allowing unused transitions or starts is conservative. Generally use at most q times the input alphabet size, **not** q times an arbitrary affine rank. For the four-symbol cases this gives one miss at m=8, q=2, even with a tail. Rank bounds using transitions assume consistent transition outputs. Separate role-specific machines do not automatically inherit them.

Combined floors below. Each cell is **no tail · tail**, each pair **8 / 12**. The zeroes mean unresolved. Include only meaningful changes. The historical atom bound is also available for exact raw marker expansion under a fixed transducer because its known symbol sequence has a fixed action from every entering state.

|Family|q=1|q=2|q=3|
|---|---|---|---|
|add 0 0|23/19 · 18/14|14/10 · 4/0|5/1 · 0/0|
|sub 0 0|22/18 · 18/14|12/8 · 4/0|2/0 · 0/0|
|either 0 0|21/17 · 16/12|10/6 · 3/0|0/0 · 0/0|
|either 0 1|15/11 · 8/4|1/0 · 1/0|0/0 · 0/0|
|either 1 0|18/14 · 11/7|4/0 · 1/0|0/0 · 0/0|
|either 1 1|12/8 · 4/0|0/0 · 0/0|0/0 · 0/0|
|Roman raw|7/3 · 6/2|0/0 · 0/0|0/0 · 0/0|
|Roman atom|10/6 · 9/5|0/0 · 0/0|0/0 · 0/0|
|Roman plain|20/16 · 16/12|8/4 · 1/0|0/0 · 0/0|
|Roman fold|22/18 · 18/14|12/8 · 4/0|2/0 · 0/0|
|Mixed raw|0/0 · 0/0|0/0 · 0/0|0/0 · 0/0|
|Mixed plain|4/0 · 0/0|0/0 · 0/0|0/0 · 0/0|
|Mixed fold|6/2 · 2/0|0/0 · 0/0|0/0 · 0/0|

For example, the union of canonical Roman forms with a two-state final tail has H=16. The piece proof alone gives zero at eight prefixes. The transition-rank argument still excludes three. A much richer format, a variable field inventory, uncertain spelling, freely transposed characters under the piece test or unbounded context can escape these restrictions. Preserve earlier decisions. No evidence here that any genuine label is a number.
