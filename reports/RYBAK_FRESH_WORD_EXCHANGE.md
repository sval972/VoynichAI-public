_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Two fresh-word generators give different odds for visible word pairs

**The geared wheel can produce 503 distinct nonempty spellings. Even within that stock its probabilities contradict a property shared by every fixed, fresh third-order character model.** The contrast is exact but uncommon under the wheel. It does not identify what produced the manuscript.

The source-only replay uses Rybak’s pinned wheel and character generator at `7224d020ff6e91d9e2ceae30794838d37310b63a`. In the automatic spin, the ten prefix weights sum to 51. The probability of a triple is its prefix weight divided by 51, by the number of cores allowed for that prefix and by the number of suffixes allowed for that core. Exact probabilities below use the mathematical uniform-draw interpretation of the source samplers. We added probabilities across all parses of each rendered string. [Source receipts](../literature/notes/RYBAK_WHEEL_IMPLEMENTATIONS_2026-11-28.md) · Every triple and surface with its rational probability

There are 550 legal fresh triples and 504 rendered results including the all-empty combination. Of these results, 461 have one parse, 40 have two, and three have three. The all-empty triple has probability 1/544. The UI displays the empty symbol and the automatic line action can append it. Counting that marker as a distinct token would give 504. On the nonempty-token convention the stock falls **1,305 short** of E2359’s published 1,808 common types. A bijective alphabet mapping preserves the count. Exact copying cannot enlarge the stock. Editing a donor, changing the rendering or changing token boundaries can. [Original panel count](E2359_MECHANISM_DECISION.md) · [Author’s fresh wheel](https://github.com/karolrybak/voynichese/blob/7224d020ff6e91d9e2ceae30794838d37310b63a/analysis/volvelle-poc.html#L258-L279)

**Why exchange suffixes?** Vocabulary size excludes one fixed dictionary. It cannot establish whether the probabilities *among legal words* are equivalent to third-order character generation. In fresh mode the latter starts each word from three padding signs, samples the next literal character from the last three and stops on the end symbol or after 30 steps. A missing context stops immediately. An empty word consumes one generation attempt and is omitted from output. There is no retry to reach the requested number of visible words. On independent, nonempty draws shorter than 30, word probability factors into prefix probability and the probability of the suffix, including its stop, given the boundary context. For equal-length words A+x and B+y sharing the last three characters of A and B at the same offset, multiplication gives

`P(A+x) P(B+y) = P(A+y) P(B+x)`.

Conditioning on nonempty output divides both products by the same constant. The identity also respects zero-probability transitions. It concerns fresh draws with copying and repeat probabilities zero. [Author’s generation and omission rules](https://github.com/karolrybak/voynichese/blob/7224d020ff6e91d9e2ceae30794838d37310b63a/analysis/generate.ts#L44-L96)

**Observable sampling rule.** Draw two fresh words independently, with replacement. For equal-length nonempty outcomes choose the earliest interior cut leaving different prefixes, different nonempty tails and the same final three prefix characters. Require the four strings to be distinct. Swapping tails leaves the first qualifying cut unchanged since every earlier candidate keeps its prefixes and both tails still differ. The replay verifies the inverse for every event. Sort the two words and then the two possible pairings lexicographically. Each event contains two disjoint unordered pairs. For pairing products p and q its probability is 2(p+q), covering both draw orders and both pairings, including possible zero mass. This choice uses no probability ranking.

| Outcome at the chosen cut | Distinct events | Probability over two fresh spins |
|---|---:|---:|
| Equal products | 161 | 5342647/1598720256 |
| Both positive, unequal products | 4 | 13801/456777216 |
| Only one pairing has positive probability | 8 | 37/1784286 |

For example, the pair `kkeol, okeor` shares the context `keo` after character four. Exchanging final letters gives `kkeor, okeol`. All four are legal. The two products are **5/4660992** and **167/76129536** respectively. Across unequal-positive and one-sided events, informative mass is **1369/26869248**, about 0.005095% of all two-spin trials (about one per 19,627). Conditional on two nonempty words it is 46546/910198863. The unequal-positive subset alone accounts for about 0.003021%. These are pair probabilities under the specified wheel.

An independent artificial third-order model with nonuniform transitions, early termination, empty output and repeated possible pivots has exactly one admissible event. Both pairings have the same product, 216/15125, giving total mass 864/15125. The test uses no fitted manuscript transitions. E2146 exchanged suffixes while preserving pooled adjacent pairs. E2193 conditioned on each word’s adjacent-pair graph and had too few eligible alternatives. Neither compared these two source distributions at an identical three-character context. The present enumeration settles the implementation contrast. A manuscript test would need independent support under the same presentation, tokenization and fresh-draw conditions. No new native counts were taken. [Exact replay](../tools/rybak_fresh_wheel_exchange.py) · [E2146](E2146_EXACT_ADJACENCY_SPLICE_REPORT.md) · [E2193](E2193_WORD_PAIR_GRAPH_ORDER_REPORT.md)

## Final scope clarification, 29 November 2026

**Copying and editing cannot repair the literal alphabet deficit.** The union over the 503 fresh surfaces is `acdehiklmnoqrsty`. Independently taking the union over every selectable prefix, core and suffix gives the same 16 letters plus the empty-sector marker ∅. Manual steps select only these sectors, Add is disabled for a locked combination and rejects ∅, and legal spins or automatic line generation emit the concatenation with empty sectors removed. An all-empty spin can append ∅ as a stand-alone token. There is no free-text word input. [Pinned controls and handlers](https://github.com/karolrybak/voynichese/blob/7224d020ff6e91d9e2ceae30794838d37310b63a/analysis/volvelle-poc.html#L234-L284)

After four outputs, the line generator can copy from the most recent eight. For a donor longer than two, an edit replaces one character with `clean(pick(SUF).t || pick(CORE).t)`. Every suffix entry is a nonempty JavaScript string, including ∅, so the core fallback is unreachable. Cleaning ∅ deletes the chosen character. All other replacements contain only the 16 letters. A one-character ∅ donor can be copied but cannot be edited into a longer word. By induction this holds for edited descendants at any depth. A line break preserves history and Clear empties it. Word separators, buttons, colours and HTML layout contribute no lexical characters.

| E030 strict matched TRAIN witness | Character occurrences | Observed alphabet | Outside literal 16 | Minimum outside any renamed 16 | Minimum outside any renamed 17 |
|---|---:|---:|---:|---:|---:|
| IT | 29,516 | 20 | 290 | 215 | 64 |
| ZL | 29,522 | 23 | 299 | 219 | 74 |


Retire this literal UI comparison. Neither witness fits even under the generous 17-symbol convention. This excludes the specified demo with conventional word separators on these fixed representations. It gives no such bound for learned character models, alternative glyph units or historical authorship.
