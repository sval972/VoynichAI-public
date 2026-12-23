_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1655 — Position and local junctions for a fixed internal i/e block

## Scope and matched candidates

Use only pinned E008 strict derived TRAIN once per phase.
The checksum search is UNKNOWN. E008, E1621, E1651 and
E1653 document lineage. The decision packet was fixed at
ef41e7522d before E1654 protected access. No E1654 output,
other protected data, raw, image, outside source or earlier
Omit actual manuscript word one.

For each word with all i/e positions strictly inside both
endpoints, extract the complete substring from the first
through last i/e and the remaining outside text in order.
The original cut is the length of the prefix before the
substring. When the outside text has length T >=3,
each interior cut 1 through T-1 gives a distinct
candidate. The internal substring, all its gaps and
letters, the outside text, the first and last signs and
total length stay fixed. Preserve rejected and immobile
words. Neither rival chooses the contents or geometry.

## Normalized rivals

UNIFORM assigns equal mass to the legal cuts. POSITION
fits the absolute cut among T-1 options in the same
role, block length and outside length, using off-fold
counts and eight uniform pseudo-events. JUNCTION uses
the same fitting shape but gives each query cut weight
(A+8)/(E+8) for its ordered pair of flanking outside
signs. A counts observed flanks. E counts the total
expected flanks under uniform cuts in the fitting
words, so each word contributes one expected event.
Normalize the weights over exactly the legal cuts.
Missing cells return UNIFORM. No fit uses the query
physical fold or actual cut. All laws are positive.

## Frozen decision

Require 200 words in 20 groups in ALL and 80 in 15 in
NOVEL for which POSITION and JUNCTION probabilities
differ, in both views. NOVEL means the combined fixed
substring and outside text is absent off-fold. After
support score every eligible word in its cohort,
including identical forecasts. A winner must beat both
rivals by more than .02 bits with lower endpoint
above 1e-10 in both cohorts and views. Use 2,000 paired
group draws at 1655000+10*view+cohort.

Report the group-balanced observed and expected relative
cut and direction sign, taking the relative cut as s/T.
These are conditional placement checks with observed
inventory and endpoints supplied. They do not establish
what the substring represents, its physical boundary,
or the production of the entire word.

Check candidate endpoint and inventory conservation,
proper probabilities, fit-fold refusal, distinguishable
owned controls, actual gzip JSON Lines, support refusal
and complete audit retention. Expected under 30 s each.
Caps 180 s, 512 MiB, 16 MiB final and 4 MiB progress.
Two exact TRAIN passes. Preserve failures and retire
unused passes. No retry, threshold or scope expansion.
