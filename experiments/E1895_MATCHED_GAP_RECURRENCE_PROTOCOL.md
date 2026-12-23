# E1895 - Matched recurrence with and without an unfamiliar intervening word

## Question

E1894 finds no excess of familiar relatives across unfamiliar
words at fixed page inventories. Its different panels have
different distances and endpoint geometry. E1895 tests whether
distant pairs with an uninterrupted run of familiar words match
more often than equally distant pairs interrupted by an unfamiliar
word. A model with one exchangeable vocabulary per page predicts
no matched contrast. A model with dependence confined to familiar
runs can predict a stronger relation in uninterrupted pairs.
The existing word inventory of each line offers a third explanation.
Check how much matched difference it already predicts.

## Scope and comparison

Use only one producer and one auditor pass of the E008 derived
TRAIN archive with SHA256
b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8.
The bounded history lookup yields UNKNOWN. Reconcile E008 and
E1786–87, E1893–94. E1894 supplied the same projection, but its
page and line expectations were calculated for unmatched panels.
Earlier scopes stay closed. No protected, historical, raw, image
or external access. No retry. Match geometry and eligible distant
counts to E1894 at closure.

Use both strict EVA transcriptions separately, exact outside-fold
literal familiarity, and nonconsecutive pairs on the same line.
Match panels within the same page and identical ordered endpoint
widths, endpoint roles and index distance. An intervening unfamiliar
word defines the interrupted panel. Use every matched stratum,
weighted by the smaller panel count, retaining all pairs within
each side's estimate. Give physical groups equal weight. Require
20 groups and 200 total matched-weight pairs in each witness.
Record unmatched support and do not change the matching on failure.

PAGE exchanges familiar words at fixed page, width and role.
It predicts exactly zero matched contrast because every stratum
has the same urn identities at its two endpoints in both panels.
Estimate the exact-randomization upper tail using 499 independent
conditional draws. LINE also fixes the inventory of each line.
Calculate its exact expected contrast using the same cell and
distinct cell probabilities from E1894. Compare the observed
contrast minus this expectation. The two nulls receive the actual
inventories and leave their origin unresolved.

## Decision and qualification

Compare uninterrupted minus interrupted for equal and one-edit
pairs separately. A gap contrast requires positive group range,
all deletions and point above .005, and PAGE upper tail at most
.01 in both witnesses. A passing event is covered by LINE if its
point, deletions and whole group range lie within .005 in both.
Use 2,000 draws and seeds 1895000 and 1895100 for permutations,
1895100 and 1895200 plus event offsets for group resampling.
A positive contrast concerns recorded familiarity and recurrence
at fixed page inventory. A causal reset does not follow. A missed
support or frozen criterion leaves the decision open.

Check exact stratum membership, match weights, both event types,
and the line reference. Run an invented summary with a known
contrast and separate full-size invented phases. Expect under
90 seconds per phase, hard 300 seconds, 512 MiB and 16 MiB.
Checkpoint after matching and after each witness's draws.
