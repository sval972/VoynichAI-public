# Common-domain cylinder inclusion: finite proof and limits

Each supplied cylinder is an injective partial map from a fixed unit inventory into a common finite value domain. If the domain is smaller than the inventory, there are no full assignments. Otherwise every valid partial map has a completion by the remaining capacity inequality.

At each search node, conflicting target maps cannot match any completion. A compatible target map with every entry already bound matches every completion, proving that branch covered. With no compatible target, any injective completion is an uncovered witness. Other nodes choose an unbound unit occurring in a compatible target, reducing the remaining unit count at each step.

Every value appearing anywhere in the initial map or target maps is distinguished. All other values are absent from every tested equality. Permuting these other values while fixing distinguished values leaves source membership, target membership and injectivity unchanged. At a search node, only unused anonymous values are eligible. Their permutations fixing earlier assigned values act transitively on eligible values, so one representative checks that entire branch class. Separate units still consume separate values; the reservoir is never collapsed into a reusable alias.

Units absent from every currently compatible target do not need exploration. Coverage depends only on remaining constrained units. If none of the targets survive, a greedy complete assignment uses the exact remaining domain, producing a literal certificate that can be checked without the search implementation. Complete comparison of two unions follows from checking every cylinder's inclusion in the other union in both directions. Overlap requires no counting or subtraction.

The result relies on a common unrestricted domain for every unit and injective assignment. Per-unit admissibility, codeword decodability restrictions, grammar, probabilities or global conditions beyond injectivity would invalidate the anonymous exchangeability/completion step unless represented separately. Capped recursion or inclusion calls produce UNKNOWN_CENSORED, not equality. An uncovered witness proves a difference even if another unvisited branch might be covered.

## Plain-language explanation

The checker asks whether one group of rules is completely represented by another collection. It tests every distinct equality that could affect the answer. Values that never appear in those equalities can trade places without changing the answer, but each still takes up a separate slot. If something is missing, the checker returns one complete missing rule. This saves unnecessary enumeration under the stated assumptions; it does not decode any manuscript word.
