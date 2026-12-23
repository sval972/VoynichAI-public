# How much would a singleton proof tell us?

16 December 2026 · H002 · invented examples only. Separate from the methods under review. No manuscript results.

## What follows at the exact budget

Suppose a sample has n observed signs. Every valid book of at most n distinct **used** nonempty strings that spells the words without crossing boundaries has been proved to use only singletons. This premise is stronger than a lower bound of n. For example, the words A and AB require two entries yet admit A and AB as the entries.

Assume exactly n source units, all used, and one fixed nonempty emission per unit. The used strings must be singletons, and each observed sign must be emitted. A surjection between two sets of size n is bijective. Thus there is one source unit per position and equal observed signs imply equal units in the sample. With n supplied but unnamed source values every permutation still works, leaving n! labelings. No particular plaintext letter, language, word meaning or source boundary is identified.

* With exactly n available units, even one unused unit would leave too few. A larger inventory can carry arbitrary unused values. Extra used units could emit the same singleton, losing invertibility even without any expansion. An additional distinct used emission can instead be a compound.
* If empty emissions are permitted, remove them before applying the proof. The remaining text still needs n distinct productive units under the budget. Exactly n used units therefore leave no room for deletion. An extra silent unit permits unobservable insertions in the source.
* A context-dependent emission need not define a single substitution. For example, two units may trade their singleton outputs at even positions. Even words A, B and AA, which force a literal book of size two, can then contain two different source units behind AA.
* Arbitrary within-word segmentation already falls under the premise. It cannot overcome a proof of literal necessity. Changing the observation boundaries can. Separate words A and B force both literals, while a joined AB admits one compound. Variable source units, such as a letter and a whole syllable, need not be letters even when their labels correspond bijectively to written signs.

## One additional string with all literals retained

For any proposed extra string t of length L ≥ 2 count the maximum number q of disjoint exact occurrences, separately in each word and summed over all word occurrences. The optimal saving in source units relative to literal decoding is **(L−1)q**. Choose the earliest finishing occurrence, then the earliest finishing one starting after it, and so on. Replacing the first interval of any optimum with the earliest finishing one cannot spoil later choices. Induction proves optimality. Every placement leaves all other positions decodable singly. Overlaps cannot be counted twice. Thus taking the maximum over all distinct observed within-word substrings of length at least two is exact. Preserve all tied maxima. If no candidate can be used, the best saving is zero.

If the n singleton entries must each be **used**, let C(x) count x in the sample and d(x) in t. Limit q further by the minimum of floor((C(x)−1)/d(x)) over x in t. Any placement uses the same counts at a given q. Taking that many intervals from a maximum packing attains the limit. A zero limit rules out using t while retaining every literal in use. For ABAB alone, allowing unused literals saves three units with ABAB. Requiring both literals in use saves one, with either AB or BA. This illustrates the distinction without assuming a singleton proof on ABAB.

Replacing a singleton changes the problem. For AA, AAA, BB, BBB, two entries must include a pure A power and a pure B power to spell the pure words. Each exponent divides 2 and 3, forcing both literals. At budget three with both retained the best saving is two, tied across AA, AAA, BB and BBB. With replacements allowed, the three entries AA, AAA and B save three. A retained literal alphabet plus any compound is never uniquely decodable as a code over arbitrary source strings. The compound alone and its component literals spell the same output. This calculation optimizes possible compression only.

## Verification and decision

Run `python -I -B tools/fixed_string_savings.py`. Direct exhaustive cuts of 1,184 lists gave 31,486 full segmentations. The independent check matched **every positive candidate and saving** for both retention conventions. Requiring actual singleton use reduced the optimum on 476 lists. With literals available, 381 lists had tied positive optima. Repeats, overlaps, empty opportunities and forbidden cross-word joins were included. These constructed counts carry no sampling interpretation. No additional budget, model or measurement is proposed for the pending test. A future literal result would justify only the conditional reduction above.
