_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1638 — Word overlap by line distance with intact line inventories

## Input and comparison

Use the exact E008 strict derived TRAIN conversion and both
E1108 recorded boundary ledgers once per phase. Three new
bounded checksum lookups are UNKNOWN. The E008, E1108,
E1591 and E1610 records identify the sources and closed
scopes. Keep witnesses separate. Use the same admissible
ordinary links as E1610 with both strict endpoints, same
page/group/fold and consecutive numeric loci. Require two
such links a-to-b and b-to-c. No jump, marked edge or source
index ordering substitution. Omit actual manuscript word
one. Retain all strict identities and boundary dispositions.

For each triple compute 1,000 times the mean of word-equality
pair rates on a-b and b-c, minus the rate on a-c. A pair rate
counts exact equal words divided by all cross-line word pairs.
Giving every triple equal weight within its physical group,
compare observed contrast with the exact conditional mean.
The reference exchanges intact recorded tails among slots
within the same literal page, exact retained word count,
and whether the slot is the middle of any eligible triple.
Only slots in eligible triples can contribute or exchange.
Each whole line keeps its word inventory, spelling, internal
order, word lengths and recurrence. The page keeps the exact
stock and each slot the word count and declared topology.
Other location-specific traits can still vary with distance.

The page exchangeable model predicts a typical assignment
under the reference. A locally persistent repertoire can
give adjacent lines more overlap than the outer pair. An
opposite gradient is measured by the same statistic.
These are conditional statements about recorded line order.

## Support and frozen decisions

A triple counts as movable if at least one legal pair swap
from the observed assignment changes its triple score.
Check all same-cell swaps with a triple member, stopping at
the first demonstrative change for that triple. This is a
conservative support witness. Require 40 triples total, 25
movable triples in 10 groups, per view. On joint support score
all triples, including immobile. Otherwise score neither
view and record support and identity only.

Use the exact expectation over all legal assignments for
each pair in a triple by symmetry and linearity. Compare
balanced group residuals using 2,000 fixed group resamples
at seed 1638100 plus view index. Use 199 independent uniform
whole-line reassignments at seed 1638000 plus view index,
with assignment digests and exact signed rates. An excess
requires the lower group endpoint above one pair per 1,000
and no reference as large in either view. Reverse the tests
for a deficit. If both intervals lie in (-1,1) record a
small measured gradient at this scope. Otherwise unresolved.
The draws are conditional on recorded topology and do not
establish independent sampling, physical layout or meaning.

Check exchange invariants, independent overlap, expectation
against exhaustive invented permutations, exact tie handling,
actual gzip framing, support refusal and complete audit.
Expected under a minute per phase, hard caps 180 s, 512 MiB,
16 MiB final and 4 MiB progress. Preserve first failures and
retire unused passes. No retry, geometry expansion, source
