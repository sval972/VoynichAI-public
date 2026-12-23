# E050 v1 - Certified whole-token exception bounds

Frozen 2026-09-22 before new native packing or order-retention outputs. H011b is considered only as an exact-sort mechanism plus arbitrary whole-token exceptions. No language label, character-edit model, acceptable error threshold or claim of optimality.

## Target and cohort

Use all four E049 source/panel configurations unchanged. Let E* be the minimum number of word occurrences that must be exempted (or altered arbitrarily) so all remaining words are nondecreasing under one total order on the same distinct units. Bound E* from below with independently checkable contradictions and from above with an explicit retained subset/order. The upper construction is prospectively added to the design brief to measure the bound's looseness; no outcome has been observed. This is a token-exception budget, not a transcription-error rate, letter edit count or semantic score. Word boundaries and unit distinctions remain fixed. No main holdout or new source acquisition.

## Lower certificate

All individually impossible E049 occurrences are mandatory exceptions. For each remaining word, use every ordered pair of distinct units occurring left-to-right, not just adjacency. Because these words have no separated repeated unit, each distinct pair has one direction. Two words with opposite demands for any unit pair cannot both remain unchanged.

For every unordered label pair (a,b), a<b lexicographically, create the lexicographically sorted occurrence-ID lists requiring a<b and b<a. Process unordered pairs by descending initial min(list lengths), then a,b lexicographic ties. At each step remove occurrence IDs already consumed by earlier certificates; pair the two remaining sorted lists in order up to their shorter length. Save each opposing occurrence pair and the particular unit pair with first unit positions. Consume both occurrence IDs permanently. No occurrence enters more than one certificate. Mandatory failures and packed pairs are disjoint.

L = mandatory count + packed-pair count is a rigorous lower bound on E*. Save every selected certificate, pair-processing order/counts, and all unused eligible IDs. A deterministic greedy packing may be loose and label-order dependent. Do not search alternative packing orders or claim maximum matching.

## Upper certificate

For a separately registered constructive upper bound, group individually feasible occurrences by exact unit tuple. Sort groups by decreasing occurrence count, then lexicographic unit tuple. Start with an empty graph on the full observed alphabet. Add all precedence edges of a group only if the augmented graph remains acyclic; otherwise reject the entire group. Save every accept/reject decision, group IDs, graph edge additions, and a cycle certificate on rejection. End with a deterministic lexicographic topological order. Verify every retained original word is sorted under it; all remaining words are exceptions. U = total tokens minus retained tokens is an upper bound on E*. Rejecting a group here does not mean it is individually impossible. This is one prospective heuristic, not a fitted optimum. Keep both bounds even if they are far apart.

## Reports and decision

For each configuration report N, mandatory count, eligible count, number of packed pairs, L, U, their percentages and interval width; topological order and all accepted/rejected word groups. Every folio retains its count of mandatory/pair-member/unused tokens and upper-retained/exempt tokens, but pair constraints crossing folios must not be converted into separate per-folio lower bounds. No bootstrap or inferential probability. Compare fixed representations descriptively only.

Before native execution, exhaustive small-alphabet documents must satisfy L<=exact optimum<=U. Include repeated tokens, sorted positives, known-noise documents, ABA negatives, conflicts across words, ties, relabeling, reversal and multi-character IDs. A separate verifier checks disjointness, all contradictions, arithmetic and the final upper-order feasibility from source units. Independently reconstruct the deterministic packing and accept/reject sequence, using separate reachability logic. Check prior seals. Preserve failures; stop interpretation if bounds or verification fail.

Local CPU, expected under one minute, target <30MB. Register any further optimization separately rather than broadening this study. Neither a large L nor a small U selects Hebrew, rejects arbitrary anagrams, licenses a new glyph merger or establishes manuscript copying. Close this bounded exact/exception-order branch after reporting; next evaluate what information an order-invariant repetition statistic retains under length conditioning.
