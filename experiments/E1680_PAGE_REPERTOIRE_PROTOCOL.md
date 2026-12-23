_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1680 — Does a spelling repertoire persist across lines at fixed word probabilities?

## Bounded candidate decision

1. Select lexical sharing versus line reset. E1672's frozen
   independent word draws substantially underpredict repeats.
   E1673 finds a smaller unresolved order residual after giving
   the actual page inventory. E1528 shares two spelling profiles
   across lines, E1545–55 constrain fixed fresh-word laws and
   reuse, and E1671 separates lexical membership from spelling
   choice. None compares exact whole-word repertoire sharing
   and line reset at the same marginal spelling probabilities
   and observed membership schedule. A page repertoire predicts
   cross-line gains. A line-reset mechanism predicts gains
   only from repetition within the same line.
2. Park adding more free hidden donors to the finite copying
   envelope after the E1679 two-donor result.
3. Park new physical reading under the empty current eligible
   screen. No protected outcomes select this package.

## Scope and matched complete laws

Use pinned E008 derived TRAIN once per phase. Bounded SHA
history UNKNOWN, reconciled through E008, E1588, E1620 and
E1670–73. Reconstruct E1670's strict 3,047/7,704 admitted words
and 816/1,850 novel words. No E1678 or other protected output,

Give every model the same literal length, endpoints, retained
line role and known-or-novel state at every query. The first
manuscript word stays omitted. Q is the original E1670 SPLICE
mixture, normalized inside the supplied lexical-membership
partition as in E1671. Fit all Q probabilities outside the
physical query fold. Predict complete interiors. A cell is
role, literal shape and membership within the same fold.

- IID draws every word from Q.
- LINE starts one word repertoire per recorded line and cell.
- PAGE shares one repertoire across lines of the same page
  and cell.

Both repertoire laws use the same Dirichlet predictive law
with concentration seven and base Q. At each slot, the word
probability is (7 Q(word) + its prior count)/(7 + total
prior count) within that repertoire. After one occurrence,
the assigned recurrence weight is one eighth, matching the
original active proposal budget. No strength fitting. Both
laws have identical one-word and one-line marginals. Only
the sharing of exact word preferences between lines changes.
No query labels beyond the supplied membership are used
in Q. The entire observed word sequence is charged.

## Frozen comparison

Require 80 positions with a previous same-cell opportunity
on a different line of the same page, across 15 groups in
both views. Preserve support and refusals. For supported views,
compare complete likelihood per admitted word, averaged
equally across physical groups. Use 2,000 paired group draws
at 1680000 plus view index. A winner must beat both rivals
by >.02 bits with positive lower endpoints in both views.
Report novel-word contributions descriptively.

Separately measure exact repetition of any earlier word in the
same page cell. Use lexicographic locus and recorded position
as bookkeeping order. Score the actual-history probabilities
for all words, with zero probability before the first word in
the page cell. Report a rate pass if expected and observed
are within five per 1,000 in both views. No generation from
unknown membership, historical order, language or meaning.

Qualify exact complete probabilities, identical single-line
marginals, independent count-product verification, repeat
prediction and full-size owned gzip and complete retention.
Expected under 60 seconds per phase. Hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. No retry, strength change,
new feature or source expansion.
