_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1682 — Do known near neighbors share a whole interior or a shorter fragment?

## Bounded candidate decision

1. Select a complete pair prediction at identical word marginals.
   E1672's independent interiors underproduce near neighbors.
   E1673 leaves a small unresolved order residual with page stock
   supplied. E1681 finds lexical sharing helps exact reuse, with
   the cross-page score threshold missed. E1463 assigns two given
   endings to given stems. None compares shared whole interiors
   and shared partial interiors as proper pair laws on unknown
   spellings. Whole-interior sharing puts extra mass on one-edit
   pairs when only an endpoint differs. A shorter-fragment law
   allows an additional internal difference.
2. Park another page-sharing strength or scale. E1681 does not
   justify tuning its unresolved cross-page result.
3. Park another physical panel under the current support screen.

## Exact scope and pair admission

Use pinned E008 derived TRAIN once per phase. Bounded SHA lookup
UNKNOWN, reconciled through E008, E1588, E1620, E1670–73 and
E1681. Preserve the original strict witnesses, physical folds and
admitted E1670 roster. Use only pairs at original adjacent
positions in the same retained line, both known in their off-fold
stock, with the same length and exactly one endpoint differing.
No first manuscript word, prior result payload, protected data,

Each word's marginal Q is the E1670 SPLICE mixture normalized
over its full known off-fold stock at its supplied role, length
and endpoints. For stable exact finite arithmetic, replace each
unnormalized positive rational probability p by
max(1,floor(p*2^96)) and normalize those integer weights.
For n types and integer total T, verify n/(T−n)<1e-12.
This bounds total variation from the exact finite original Q.
Use the same approximated Q in all rivals. All subsequent
pair probability and overlap arithmetic is exact rational.

## Matched pair laws

IID uses the product of the two Q marginals. The FULL and
PARTIAL laws spend one eighth probability on a coupling and
the rest on IID. Each coupling maintains the same two Q
marginals exactly.

For each class in the two words' finite distributions, assign
diagonal class mass min(p_class,q_class). Couple the leftover
class masses independently after normalization. Within a class,
draw the two interiors independently from their own conditional
Q. FULL defines a class as the complete literal interior.
PARTIAL drops the interior sign closest to the differing
endpoint, leaving a shorter fragment on the opposite side.
If no residual mass remains, use only the diagonal class law.
No prior claim of a stem, ending, physical sign or word role.

## Frozen decision

Require 50 pairs in 10 groups and at least 40 pairs with positive
whole-interior overlap in 10 groups in both views. Keep exact
admissions and all unsupported cells. Score complete pair
probabilities, treating pairs as potentially overlapping when
summarizing equal-group log scores. Use 2,000 group draws at
1682000 plus view index. A winner needs >.02 bits over both
rivals and positive lower endpoints in both views. Negative
group diagnostics use 1e-10. Report actual and predicted
identical-interior rates per 1,000, with a separate joint
ten-per-1,000 adequacy criterion. No complete line density,
historical copy process, language or meaning claim.

Qualify exact finite pair normalization and both marginals,
integer approximation bounds, admission and whole/partial
distinguishability, full-size owned gzip and complete audit.
Expected under 60 s per phase. Hard caps 180 s, 512 MiB, 16 MiB
final and 4 MiB progress. Preserve original failures and retire
unused passes. No retry, changed scope or strength.
