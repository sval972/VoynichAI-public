_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can a compound fit within the literal budget?

17 December 2026 · Mathematical check on inventions only. No change to the reviewed test, no application to its observations.

**All 307 earlier unresolved tiny cases are decidable.** Of these, 279 require literal pieces and 28 permit a compound. The review example {ab, ba, c, d} has a compound witness using the four entire words. Four distinct initials require four pieces, so a compound need not reduce book size.

## Why minimal missing sets suffice

Take nonempty words with n observed signs, fixed word cuts and at most n distinct **used**, nonempty pieces. The question is existence of any segmentation of all words using at least one compound. No unique decoding required. In such a solution some literal is absent. Write T for all absent literals and N(S) for used pieces meeting S ⊆ T. Since n−|T| slots already hold literals, |N(T)| ≤ |T|. Choose a minimal nonempty S with |N(S)| ≤ |S|. Keep N(S) and allow all literals outside S. Splitting all other pieces into those literals still fits within n.

* For S={x}, exactly one piece contains x. This is precisely the one-bearing case in [the earlier proof](FIXED_STRING_PROOFS.md). An exhaustive alternative enumerates every substring of length ≥2 containing x in a shortest word containing x. The unique piece must occur there. Check all words with that piece and the other literals.
* For m=|S|>1, each N(S minus one sign) has at least m members by minimality, hence equals N(S), of size m. Every incident piece therefore contains **two distinct** S signs or more. Every word incident to S has that property too. For two signs their sets of containing words must coincide. This is only necessary. In {ab, ba, aba} the supports coincide, but ab and ba would use the two available compound slots and cannot spell aba. Neither one-bearing option works.
* Start with all signs and repeatedly drop any sign alone among survivors in some word. A first removal from such a multi-sign S is impossible. An empty remainder settles the multi-sign case. Peeling does **not** prove each dropped singleton necessary in every book. In {aa, ab} both peel. The book {aa, ab} uses neither singleton, even though a has no one-bearing solution. A smaller witness set {b} suffices for existence.

For each surviving subset passing the word test, trim every incident piece up to its first and after its last S sign. Removed flanks can be literal, interiors stay exact. Equal trimmed pieces can share a slot. An unused entry can be discarded. At least one compound remains necessary to cover S. For example {acb, bca, c} permits the whole words, preserving the middle c. No limit on piece length is imposed by the proof.

Enumerate every path in each word using outside literals and substrings with endpoints in S and at least two distinct S signs. A path needs the set of its distinct compounds. Starting empty, pick an uncovered word with fewest still affordable paths, then shortest, then lexical order. Branch by adding each entire path set within m slots. Any feasible extension includes one of them. Coverage only grows, the book grows strictly, and the failed-book cache is valid because current coverage depends only on the book. Exhaustion proves impossibility. For a positive reconstruct full segmentations and independently check concatenation and the used set. No result here optimizes K. For {abc, abcabc} one piece suffices although a two-piece witness is also possible.

## Checks and limits

Run `python -I -B tools/invented_minimal_incidence.py`. The [standalone check](../tools/invented_minimal_incidence.py) generates all nonempty subsets of unary words through length 6, up to four binary words through length 3 and up to three ternary words through length 2. Count trials separately even when alphabets overlap. Independently enumerate every nonempty substring book up to observed n and track reachable prefixes with and without compounds. All 51,570 books across 1,831 trials agreed with the decisions. Found 1,267 literal, 536 one-bearing, 28 multi-sign, zero unresolved. Subtracting the earlier sound 988 literal and 536 positive totals gives the split above without access to old individual decisions. No mismatch. About 0.19 CPU seconds locally. Also checked repeated words, powers, dependent count rows, the nonminimal witness, and eroding {a, ab, ba} by removing a, which changes literal-only to compound-possible. Joining separate a and b would likewise create a compound opportunity.

