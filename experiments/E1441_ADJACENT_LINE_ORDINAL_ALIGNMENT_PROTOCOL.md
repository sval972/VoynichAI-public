_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1441 — Are spellings aligned at the same word index on adjacent lines?

Cycle 74 block 2. Test position-specific resemblance against
diffuse recurrence given both line inventories. E1115 scored
shared word types without positional alignment. E1440 tested
terminal-to-opening seams and remains closed. E1411 measured
single-substitution donors inside a line. This test concerns
matching interior indices across verified neighboring lines.

Use the exact E1165 TRAIN frames and independently audited
E1361 line links as in E1440. Verify all frame identities
against the geometry ledger and retain each verified link.
For a link with earlier and later word counts A and B,
compare the words at the same zero-based index i whenever
1 <= i < min(A,B)−1. No opening or terminal word is a target
or donor. The observed donor is the earlier word at i. The
conditional reference uniformly reassigns labeled earlier-line
words within cells of exact literal length and line half
(2*j < A for index j). Each later line stays fixed. This
preserves both word inventories and the earlier line's length
at every slot. Duplicate words count as separate occurrences.

Use normalized unit-cost Levenshtein distance as in E1440.
For each aligned position calculate exact expected minus
actual distance. Retain eligible positions and donor indices.
Only informative positions with two or more attainable
distances enter the primary average. The condition is invariant
under reassignment. Gate at >=100 informative positions across
fails, UNASSESSABLE_SUPPORT and summarize any passing witness.

Equal-group units per informative position, 2,000 paired
group resamples, seeds 1441000 and 1441001 and E1416 near-zero
rule. ALIGNMENT requires both means > .025 with positive
lower endpoints. DIVERGENCE mirrors the rule. SMALL_RESIDUAL
requires both intervals inside [−.025,.025]. Otherwise
UNRESOLVED. Ordinal alignment can reflect a regular layout,
role recurrence or spelling dependence. It is not a physical
column or a production direction. The reference preserves the
inventory and broad position, not fine within-line syntax.

Six exact derived TRAIN passes, E1165 frames and phase-specific
E1361 geometry. Reuse E1440 verification and the two distance
implementations. Independent cell enumeration and bootstrap.
Owned checks verify first/last exclusion, unequal line
lengths, exact donor length, half membership and arithmetic.
No protected data, image, raw, external, annotation data or
nested runner. 90 seconds per phase and 4 MiB per archive.
Preserve original failure and retire unused passes.
