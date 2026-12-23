_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1657 — Mirror an internal block while holding local junction counts

## Exact scope and conditional event

Use only pinned E008 strict derived TRAIN once per phase.
The checksum history lookup is UNKNOWN. E008, E1621
and E1651 document identity and previous scope. Keep
original lines, folds, both witnesses and exact roles.
Omit actual word one. No E1654 or E1655 output, protected,

Retain words with i/e strictly internal. Extract the
complete substring from the first through last i/e and
the exact outside letters in order. Let T be outside
length and s the observed number before the substring.
The two candidate cuts are a=min(s,T-s) and T-a.
They preserve the substring, both word endpoints, every
letter and the nearest-edge distance. Equal cuts are
immobile. Preserve all exclusions and identities.

For each candidate record its ordered pair of flanking
outside letters. For different flank pairs group slots
by physical group, recorded word role, block and outside
length, nearest-edge distance, first and last block signs
and the unordered pair of candidate junctions. Before conditioning, the local law draws placements
independently given the supplied frame. Within each cell
condition on the exact number selecting each junction. Any positive fixed weighting of the immediate
junctions at that context cancels from the assignment
law. Conditional choices of the first canonical junction
are uniform over the corresponding count. Equal-junction
slots are individual fair comparisons. The law allows
arbitrary group- and shape-specific junction weights,
with no further outside or interior text dependence.

## Frozen decision and support

A different-junction cell is mobile when it has both
left/right orientations for its first canonical junction
and both observed junction choices. Every equal-junction
slot is mobile. Require 40 mobile slots in 10 physical
groups in both views. Score only these mobile slots.
Report all immobile cells and exact selection counts.
The statistic is observed later-cut fraction minus its
exact conditional expectation, equally weighting groups.
Use 2,000 group draws at 1657100 plus view index, and
199 exact conditional reference assignments at 1657000
plus view index with complete assignment hashes.

A late preference requires mean >.05, lower endpoint
above 1e-10 and zero assignments at least as large in
both views. An early preference reverses the inequalities.
Small requires both group ranges inside (-.05,.05).
Otherwise unresolved. Rejection constrains the declared
local-factor law, which does not include arbitrary word
content or page-specific effects. No writing direction,
physical boundary, language or meaning follows.

Check exact conditional expectations against exhaustive
assignments, mirror conservation, tied ranks, support
refusal, actual gzip JSON Lines and complete candidate
retention. Exercise the full-size artifact with 17,676
invented slots. Expected under 30 s each. Hard caps 180 s,
512 MiB, 16 MiB final and 4 MiB progress. Two exact TRAIN
passes. Preserve failures and retire unused passes. No
retry, weaker matching, threshold change or source expansion.
